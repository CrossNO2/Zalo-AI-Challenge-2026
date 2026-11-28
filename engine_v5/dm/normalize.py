"""Build a normalized SQLite store and a compact schema card for prompting.

Normalized schema (same for every business):
  orders(order_id, date, revenue, status, staff, customer)
  lines(order_id, date, item, qty_base, qty_sold, unit, revenue, status, staff)
  meta(key, value)
"""
from __future__ import annotations

import datetime as _dt
import json
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

from .config import OUT, PUBLIC_DATA, TRAIN_DATA
from .dataset import (
    _build_product_code_map,
    _clean_item_name,
    build_dataset,
    extract_unit_conversions_rows,
    load_tables,
)
from .infer import infer_contract
from .text import EXCEL_EPOCH

sys.stdout.reconfigure(encoding="utf-8")

DDL = """
CREATE TABLE orders(
  order_id TEXT, date TEXT, revenue REAL, status TEXT, staff TEXT, customer TEXT, hour INTEGER, shift TEXT,
  customer_id TEXT, customer_group TEXT, channel TEXT, payment_method TEXT,
  discount REAL, shipping_fee REAL, tax REAL, total_payable REAL, paid REAL, debt REAL,
  note TEXT, vehicle TEXT, plate TEXT
);
CREATE TABLE lines(
  order_id TEXT, date TEXT, item TEXT, qty_base REAL, qty_sold REAL,
  unit TEXT, revenue REAL, status TEXT, staff TEXT, note TEXT,
  unit_price REAL, discount REAL, cost_price REAL, imei TEXT
);
CREATE TABLE extras(kind TEXT, date TEXT, money REAL);
CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE item_categories(
  item_name TEXT, category TEXT, item_code TEXT, norm_item TEXT, norm_cat TEXT,
  unit TEXT, cost REAL, sell_price REAL, active_ingredient TEXT, is_rx INTEGER, size TEXT
);
CREATE TABLE customer_groups(customer TEXT, customer_group TEXT, customer_id TEXT, norm_cust TEXT, norm_group TEXT);
CREATE TABLE staff_codes(norm_code TEXT, staff_name TEXT);
CREATE TABLE unit_conversions(norm_item TEXT, norm_unit TEXT, factor_to_base REAL, base_unit TEXT);
CREATE TABLE price_changes(norm_item TEXT, change_date TEXT, old_price REAL, new_price REAL);
CREATE INDEX ix_orders_date ON orders(date);
CREATE INDEX ix_orders_status ON orders(status);
CREATE INDEX ix_orders_shift ON orders(shift);
CREATE INDEX ix_orders_cust_id ON orders(customer_id);
CREATE INDEX ix_orders_channel ON orders(channel);
CREATE INDEX ix_orders_pay ON orders(payment_method);
CREATE INDEX ix_lines_date ON lines(date);
CREATE INDEX ix_lines_item ON lines(item);
CREATE INDEX ix_lines_oid ON lines(order_id);
CREATE INDEX ix_item_cat ON item_categories(norm_item);
CREATE INDEX ix_item_code ON item_categories(item_code);
CREATE INDEX ix_cust_grp ON customer_groups(norm_cust);
CREATE INDEX ix_uc_item ON unit_conversions(norm_item);
"""


def _split_camel(s: str) -> str:
    import re
    from .text import fold
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", str(s))
    return re.sub(r"[\s_]+", " ", fold(s)).strip()


def _strip_cust_phone(s: str) -> str:
    import re
    cleaned = re.sub(
        r"\s*(?:[-–—(\[]\s*)?0\d[\d\s.\-]{6,12}\d\s*[\)\]]?\s*$",
        "",
        str(s or "").strip(),
    ).strip()
    return cleaned or str(s or "").strip()


_PROD_CATALOG_TBL_TOKENS = (
    "san pham", "sanpham", "hang hoa", "hanghoa",
    "danh muc", "danhmuc", "product", "menu", "ghi tat",
)
_NON_CATALOG_TBL_TOKENS = (
    "chi tiet nhap", "chitietnhap", "phieu nhap", "phieunhap",
    "nhap hang", "nhaphang", "chi tiet don", "chitietdon",
    "tra hang", "trahang", "the kho", "thekho", "lo hang", "lohang",
    "bao hanh", "baohanh", "thanh toan", "thanhtoan",
    "so no", "sono", "so quy", "soquy", "giao hang", "giaohang",
)
_TXN_HDR_TOKENS = (
    "ngay dat", "ngay lap", "ngay ban", "ngay hoa don",
    "ma don", "ma hoa don", "ma bill",
    "ma phieu nhap", "maphieunhap", "ngay nhap", "ngaynhap",
    "don gia nhap", "dongianhap", "ma lo", "malo",
)


def extract_catalogs_from_tables(tables):
    import re
    from .text import fold, money
    item_rows = []
    cust_rows = []
    seen_items = set()
    seen_custs = set()

    # Pass 0: Collect pharma metadata (active_ingredient, is_rx) keyed by folded item code
    drug_info = {}
    for t in tables:
        if not t.rows or len(t.rows) > 5000:
            continue
        hdr = [_split_camel(c) for c in t.header]
        act_col = rx_col = code_col = None
        for i, h in enumerate(hdr):
            if act_col is None and any(k in h for k in ("hoat chat", "hoatchat", "thanh phan chinh")):
                act_col = i
            elif rx_col is None and any(k in h for k in ("thuoc ke don", "ban theo don", "ke don", "kedon")):
                rx_col = i
            elif code_col is None and any(k in h for k in ("ma hang", "mahang", "ma sp", "masp", "ma sku", "ma hh")):
                code_col = i
        if code_col is not None and (act_col is not None or rx_col is not None):
            for r in t.rows:
                cd = str(r[code_col]).strip() if code_col < len(r) and r[code_col] is not None else ""
                if not cd:
                    continue
                act = str(r[act_col]).strip() if act_col is not None and act_col < len(r) and r[act_col] is not None else ""
                rx_raw = fold(str(r[rx_col])) if rx_col is not None and rx_col < len(r) and r[rx_col] is not None else ""
                rx_val = 1 if rx_raw in ("true", "1", "co", "yes", "ke don") else (0 if rx_raw in ("false", "0", "khong", "no", "khong ke don") else None)
                drug_info[fold(cd)] = (act, rx_val)

    by_code_idx = {}

    # Prioritize explicit product catalog tables over auxiliary sheets so canonical
    # catalog metadata (e.g. san_pham.DonViCoSo) is never shadowed by secondary tables.
    ordered_tables = sorted(
        tables,
        key=lambda t: 0 if any(k in _split_camel(t.file + " " + (t.sheet or "")) for k in _PROD_CATALOG_TBL_TOKENS) else 1,
    )

    for t in ordered_tables:
        rows = t.rows
        if not rows or len(rows) < 2:
            continue
        hdr = [_split_camel(c) for c in t.header]
        hdr_flat = " ".join(hdr)
        tbl_name = _split_camel(t.file + " " + (t.sheet or ""))
        has_txn_cols = any(k in h for h in hdr for k in _TXN_HDR_TOKENS)
        is_non_catalog_tbl = any(k in tbl_name for k in _NON_CATALOG_TBL_TOKENS)

        # 1. Product Catalog
        is_prod_named = any(k in tbl_name for k in _PROD_CATALOG_TBL_TOKENS)
        is_unit_conv = ("he so" in hdr_flat or "hesoquydoi" in hdr_flat or "ty le" in hdr_flat or "quy doi" in tbl_name)
        if not has_txn_cols and not is_non_catalog_tbl and (len(rows) <= 5000 or is_prod_named):
            cat_col = None
            item_col = None
            code_col = None
            unit_col = None
            cost_col = None
            price_col = None
            size_col = None

            for i, h in enumerate(hdr):
                if any(k in h for k in ["nhom hang", "nhom sp", "nhom san pham", "nhom mon", "danh muc", "danhmuc"]):
                    if not any(bad in h for bad in ["khach", "doi tuong", "nhan vien", "ncc", "nha cung cap"]):
                        cat_col = i
                        break
            if cat_col is None:
                for i, h in enumerate(hdr):
                    if any(k in h for k in ["loai san pham", "loai sp", "loai hang", "phan loai", "nganh hang"]):
                        if not any(bad in h for bad in ["khach", "doi tuong", "nhan vien", "ncc", "nha cung cap", "loai hang hoa"]):
                            cat_col = i
                            break
            if cat_col is None:
                for i, h in enumerate(hdr):
                    if h in ("nhom", "loai"):
                        cat_col = i
                        break
            if cat_col is None and is_prod_named:
                for i, h in enumerate(hdr):
                    if h in ("loai hang hoa", "loaihanghoa"):
                        vals_sample = {fold(str(r[i])) for r in rows[:200] if i < len(r) and r[i] is not None and str(r[i]).strip()}
                        if len(vals_sample) >= 2 and not vals_sample.issubset({"hang hoa", "dich vu", "combo"}):
                            cat_col = i
                            break

            for i, h in enumerate(hdr):
                if i == cat_col:
                    continue
                if any(k in h for k in ["ten hang", "ten sp", "ten san pham", "ten mon", "mat hang", "hang ban", "san pham", "mon"]):
                    if not any(bad in h for bad in ["nhom", "loai", "mota", "mo ta", "ma ", "gia", "don vi", "dvt", "ton"]):
                        item_col = i
                        break
            if item_col is None:
                for i, h in enumerate(hdr):
                    if i == cat_col:
                        continue
                    if h in ("hang", "ten", "ten goi", "tengoi", "hang hoa"):
                        item_col = i
                        break

            for i, h in enumerate(hdr):
                if i in (cat_col, item_col):
                    continue
                if any(k in h for k in ["ma hang", "mahang", "ma h hoa", "ma sp", "masp", "ma san pham", "masanpham", "ma hh", "ma mon", "ma sku", "sku", "ghi tat", "id sp"]):
                    if "lien quan" not in h:
                        code_col = i
                        break
            if code_col is None:
                for i, h in enumerate(hdr):
                    if i in (cat_col, item_col):
                        continue
                    if any(k in h for k in ["ma vach", "mavach", "barcode"]):
                        code_col = i
                        break

            for i, h in enumerate(hdr):
                if i in (cat_col, item_col, code_col):
                    continue
                if any(k in h for k in ["don vi co so", "donvicoso", "don vi co ban", "donvicoban", "don vi tinh", "donvitinh", "dvt", "don vi", "unit", "dv goc"]):
                    if not any(bad in h for bad in ["quy doi", "quydoi", "nhap"]):
                        unit_col = i
                        break

            for i, h in enumerate(hdr):
                if i in (cat_col, item_col, code_col, unit_col):
                    continue
                if any(k in h for k in ["gia von", "giavon", "cost"]):
                    cost_col = i
                    break

            for i, h in enumerate(hdr):
                if i in (cat_col, item_col, code_col, unit_col, cost_col):
                    continue
                if any(k in h for k in ["gia ban le", "giabanle", "gia ban", "giaban", "gia le", "giale", "gia hien tai", "gia niem yet"]) or h == "gia":
                    if not any(bad in h for bad in ["nhap", "von", "quy doi", "quydoi", "giam"]):
                        price_col = i
                        break

            for i, h in enumerate(hdr):
                if i in (cat_col, item_col, code_col, unit_col, cost_col, price_col):
                    continue
                if h in ("so / size", "so/size", "size", "kich co") or "kich co" in h:
                    size_col = i
                    break

            has_drug_match = code_col is not None and bool(drug_info)
            if (item_col is not None or code_col is not None) and not (cat_col is None and is_unit_conv):
                if cat_col is not None or is_prod_named or has_drug_match:
                    for r in rows:
                        c_val = str(r[cat_col]).strip() if cat_col is not None and cat_col < len(r) and r[cat_col] is not None else ""
                        if cat_col is not None and (c_val == "None" or c_val == t.header[cat_col]):
                            c_val = ""
                        i_val = str(r[item_col]).strip() if item_col is not None and item_col < len(r) and r[item_col] is not None else ""
                        if i_val == "None" or (item_col is not None and i_val == t.header[item_col]):
                            i_val = ""
                        i_val = _clean_item_name(i_val)
                        code_val = str(r[code_col]).strip() if code_col is not None and code_col < len(r) and r[code_col] is not None else ""
                        if code_val == "None":
                            code_val = ""
                        u_val = str(r[unit_col]).strip() if unit_col is not None and unit_col < len(r) and r[unit_col] is not None else ""
                        cost_val = money(r[cost_col]) if cost_col is not None and cost_col < len(r) else None
                        price_val = money(r[price_col]) if price_col is not None and price_col < len(r) else None
                        size_val = str(r[size_col]).strip() if size_col is not None and size_col < len(r) and r[size_col] is not None else ""
                        if size_val == "None" or (size_col is not None and size_val == t.header[size_col]):
                            size_val = ""
                        act_val, rx_val = drug_info.get(fold(code_val), ("", None)) if code_val else ("", None)

                        if not (c_val or u_val or cost_val is not None or price_val is not None or act_val or rx_val is not None or size_val):
                            continue
                        ni = re.sub(r"\s+", " ", fold(i_val.strip())) if i_val else ""
                        nc = re.sub(r"\s+", " ", fold(c_val.strip())) if c_val else ""
                        ncd = re.sub(r"\s+", " ", fold(code_val.strip())) if code_val else ""
                        if ncd and ncd in by_code_idx:
                            idx = by_code_idx[ncd]
                            old = item_rows[idx]
                            item_rows[idx] = (
                                old[0] or i_val,
                                old[1] or c_val,
                                old[2] or code_val,
                                old[3] or ni,
                                old[4] or nc,
                                old[5] or u_val,
                                old[6] if old[6] is not None else cost_val,
                                old[7] if old[7] is not None else price_val,
                                old[8] or act_val,
                                old[9] if old[9] is not None else rx_val,
                                old[10] or size_val,
                            )
                            continue
                        if ni and (ni, nc) not in seen_items:
                            seen_items.add((ni, nc))
                            if ncd:
                                by_code_idx[ncd] = len(item_rows)
                            item_rows.append((i_val, c_val, code_val, ni, nc, u_val, cost_val, price_val, act_val, rx_val, size_val))
                        elif not ni and ncd and (ncd, nc) not in seen_items:
                            seen_items.add((ncd, nc))
                            by_code_idx[ncd] = len(item_rows)
                            item_rows.append(("", c_val, code_val, ncd, nc, u_val, cost_val, price_val, act_val, rx_val, size_val))

        # 2. Customer Catalog
        is_cust_named = any(k in tbl_name for k in ["khach", "customer"])
        if is_cust_named or any("khach" in h for h in hdr):
            cust_grp_col = None
            cust_name_col = None
            cust_id_col = None

            for i, h in enumerate(hdr):
                if any(k in h for k in ["nhom khach hang", "nhomkhachhang", "nhom khach", "nhom kh", "loai khach hang", "loaikhachhang", "loai khach", "loai kh", "kieu khach", "hang the", "phan hang", "hang khach"]):
                    if not any(bad in h for bad in ["nhan vien", "hang hoa", "loai hinh"]):
                        cust_grp_col = i
                        break
            if cust_grp_col is None and is_cust_named:
                for i, h in enumerate(hdr):
                    if h in ("nhom", "loai", "phan loai", "hang"):
                        cust_grp_col = i
                        break

            for i, h in enumerate(hdr):
                if i == cust_grp_col:
                    continue
                if any(k in h for k in ["ten khach hang", "tenkhachhang", "ho ten khach", "ten khach", "khach hang mua", "ten kh", "customer name", "khach le/si"]):
                    if not any(bad in h for bad in ["nhom", "loai", "ma "]):
                        cust_name_col = i
                        break
            if cust_name_col is None:
                for i, h in enumerate(hdr):
                    if i != cust_grp_col and h in ("ten", "ten goi", "tengoi", "khach", "khach hang", "customer"):
                        cust_name_col = i
                        break

            for i, h in enumerate(hdr):
                if i in (cust_grp_col, cust_name_col):
                    continue
                if any(k in h for k in ["ma khach hang", "makhachhang", "ma kh mua", "ma khach mua", "ma khach", "makhach", "ma kh", "customer id", "id khach", "ma nguoi mua", "ma the"]):
                    if not any(bad in h for bad in ["nhom", "loai"]):
                        cust_id_col = i
                        break

            if cust_grp_col is not None and (cust_name_col is not None or cust_id_col is not None):
                for r in rows:
                    g_val = str(r[cust_grp_col]).strip() if cust_grp_col < len(r) and r[cust_grp_col] is not None else ""
                    cn_val = str(r[cust_name_col]).strip() if cust_name_col is not None and cust_name_col < len(r) and r[cust_name_col] is not None else ""
                    cid_val = str(r[cust_id_col]).strip() if cust_id_col is not None and cust_id_col < len(r) and r[cust_id_col] is not None else ""
                    if g_val and g_val != "None" and g_val != t.header[cust_grp_col]:
                        if cn_val and not cid_val and re.fullmatch(r"(?:tong|tong cong|cong)\s*:?", fold(cn_val)):
                            continue
                        ng = re.sub(r"\s+", " ", fold(g_val.strip()))
                        ncid = fold(cid_val) if cid_val else ""
                        if cn_val:
                            clean_n = _strip_cust_phone(cn_val)
                            n_clean = re.sub(r"\s+", " ", fold(clean_n))
                            dedup_k = (n_clean, ncid, ng)
                            if n_clean and dedup_k not in seen_custs:
                                seen_custs.add(dedup_k)
                                cust_rows.append((clean_n, g_val, cid_val, n_clean, ng))
                        elif ncid:
                            if (ncid, ncid, ng) not in seen_custs:
                                seen_custs.add((ncid, ncid, ng))
                                cust_rows.append(("", g_val, cid_val, ncid, ng))

    return item_rows, cust_rows


def extract_unit_conversions(tables, store_dir=None):
    """Extract (norm_item, norm_unit, factor_to_base, base_unit) rows, resolving chained units and README rules."""
    return extract_unit_conversions_rows(tables, store_dir=store_dir)


def extract_price_changes(tables):
    """Extract (norm_item, change_date_iso, old_price, new_price) from BangGia / LichSuGia."""
    import re
    from .text import fold, money, pdate
    code_to_name = _build_product_code_map(tables)
    out = []
    for t in tables:
        if not t.rows or len(t.rows) > 5000:
            continue
        tbl_name = _split_camel(t.file + " " + (t.sheet or ""))
        if not any(k in tbl_name for k in ("bang gia", "banggia", "lich su gia", "lichsugia", "gia ban")):
            continue
        hdr = [_split_camel(c) for c in t.header]
        item_c = code_c = date_c = old_c = new_c = None
        for i, h in enumerate(hdr):
            if code_c is None and any(k in h for k in ("ma san pham", "masanpham", "ma sp", "masp", "ma hang", "mahang", "ma h hoa", "ma hh", "mahh")):
                code_c = i
            elif item_c is None and not re.search(r"\bma\b|^ma(?:sp|hh|hang|sanpham)", h) and any(k in h for k in ("dien giai", "diengiai", "san pham", "sanpham", "ten hang", "tenhang", "ten sp", "tensp", "ten goi", "tengoi", "mat hang", "mathang", "item")):
                item_c = i
            elif date_c is None and any(k in h for k in ("ngay ap dung", "ngayapdung", "tu ngay", "tungay", "ngay")):
                date_c = i
            elif old_c is None and any(k in h for k in ("gia cu", "giacu", "gia truoc", "giatruoc")):
                old_c = i
            elif new_c is None and not any(bad in h for bad in ("nhap", "von", "cu", "truoc")) and any(k in h for k in ("gia moi", "giamoi", "gia ban le", "giabanle", "gia ban", "giaban")):
                new_c = i
        if (item_c is not None or code_c is not None) and date_c is not None and new_c is not None:
            raw_entries = []
            for seq_idx, r in enumerate(t.rows):
                it_val = str(r[item_c]).strip() if item_c is not None and item_c < len(r) and r[item_c] is not None else ""
                cd_val = str(r[code_c]).strip() if code_c is not None and code_c < len(r) and r[code_c] is not None else ""
                if not it_val and cd_val:
                    it_val = code_to_name.get(fold(cd_val), cd_val)
                d_val = pdate(r[date_c]) if date_c < len(r) else None
                np_val = money(r[new_c]) if new_c < len(r) else None
                op_val = money(r[old_c]) if old_c is not None and old_c < len(r) else None
                if it_val and d_val and np_val is not None:
                    raw_entries.append((fold(it_val), d_val.isoformat(), seq_idx, op_val, np_val))
            if old_c is not None:
                for ni, d_iso, _, op_val, np_val in raw_entries:
                    out.append((ni, d_iso, op_val, np_val))
            else:
                # Tables without an explicit old_price column (e.g., lich_su_gia) store
                # chronological price snapshots: row 0 is baseline (old=None), k>=1 gets prev price.
                by_item = defaultdict(list)
                for entry in raw_entries:
                    by_item[entry[0]].append(entry)
                for ni, grp in by_item.items():
                    grp.sort(key=lambda x: (x[1], x[2]))
                    prev_p = None
                    for _, d_iso, _, _, np_val in grp:
                        out.append((ni, d_iso, prev_p, np_val))
                        prev_p = np_val
    return out


def extract_schema_flags(tables, store_dir: Path | None = None, n_cust: int = 999, n_cg: int = 999) -> dict:
    """Detect presence of auxiliary domains across all store tables, xlsx headers, and README.md."""
    import html
    import re
    import zipfile

    tokens = set()
    tables_and_files = set()
    rm_split = ""
    if store_dir is not None:
        sd = Path(store_dir)
        rm_path = sd / "README.md"
        if rm_path.exists():
            rm = rm_path.read_text(encoding="utf-8", errors="ignore")
            rm_split = _split_camel(rm)
            for b in re.findall(r"\*\*([^*]+)\*\*", rm) + re.findall(r"`([^`]+)`", rm):
                tokens.add(_split_camel(b))
        # Supplement with fast xlsx workbook sheet names & row-1 headers (catches 0-data-row sheets)
        if sd.exists():
            for f in sorted(sd.iterdir()):
                if f.is_file() and f.suffix.lower() == ".xlsx":
                    tables_and_files.add(_split_camel(f.stem))
                    try:
                        with zipfile.ZipFile(f) as zf:
                            names = set(zf.namelist())
                            if "xl/workbook.xml" in names:
                                wb_xml = zf.read("xl/workbook.xml").decode("utf-8", errors="ignore")
                                for sn in re.findall(r'name="([^"]+)"', wb_xml):
                                    tables_and_files.add(_split_camel(html.unescape(sn)))
                    except Exception:
                        pass

    for t in tables or []:
        tables_and_files.add(_split_camel(t.file))
        if t.sheet:
            tables_and_files.add(_split_camel(t.sheet))
        cols_meta = getattr(t, "columns", None) or []
        for ci, x in enumerate(t.header):
            if getattr(t, "data_rows", 0) > 0 and ci < len(cols_meta) and getattr(cols_meta[ci], "nonempty", 1) == 0:
                continue
            fc = _split_camel(str(x))
            if fc:
                tokens.add(fc)

    all_tok_str = " | ".join(sorted(tokens))
    all_tf_str = " | ".join(sorted(tables_and_files))
    all_str = f"{all_tok_str} | {all_tf_str} | {rm_split}"
    all_str_clean = re.sub(r"\bhe so quy doi\b", "", all_str)
    has_import_tbl = bool(re.search(r"\b(nhap hang|phieu nhap|don nhap hang|chi tiet nhap|danh sach nhap hang|danh sach chi tiet nhap hang)\b", all_tf_str + " | " + rm_split))
    has_debt_bal = bool(re.search(r"\b(cong no|con no|so tien thu|khach da tra|du no|con phai thu|phai thu|so no|so du no)\b", all_str_clean))
    has_debt_any = has_debt_bal or bool(re.search(r"\b(han no|sohan no|so quy|phieu thu)\b", all_str_clean))

    flags = {
        "has_address": any("dia chi" in k or "address" in k or k in ("duong", "phuong", "addr") for k in tokens),
        "has_customer": (n_cust > 5) or any(k in tokens for k in ("ma khach", "ma kh", "ma khach hang", "khach hang", "ten khach", "ten khach hang", "so kh", "customer id", "khach le/si")) or any("khach hang" in t for t in tables_and_files),
        "has_cust_group": (n_cg > 0) or any(k in tokens for k in ("nhom khach", "nhom kh", "nhom khach hang", "loai khach", "loai khach hang", "kieu khach", "hang the", "phan hang")),
        "has_payment_method": bool(re.search(r"\b(hinh thuc thanh toan|phuong thuc thanh toan|phuong thuc tt|httt|pttt|loai thanh toan|kenh thanh toan|pt thanh toan|tra bang|cach hoan tien)\b", all_str)) or ("phuong thuc" in tokens),
        "has_channel": bool(re.search(r"\b(kenh ban|kenh ban hang|ban qua|nguon don|hinh thuc ban|loai ban)\b", all_tok_str + " | " + rm_split)),
        "has_cancel_reason": bool(re.search(r"\b(ly do|nguyen nhan)\b", all_tok_str)),
        "has_expiry": bool(re.search(r"\b(han su dung|han dung|hsd|ngay het han|lo hang|don hang lo|don nhap hang chi tiet)\b", all_str)) or ("lo, han dung" in rm_split),
        "has_import_price": bool(re.search(r"\b(gia nhap|don gia nhap|tong gia tri nhap|can tra ncc)\b", all_str)) or (has_import_tbl and bool(tokens & {"don gia", "thanh tien", "gia nhap", "can tra ncc"})),
        "has_cost": bool(re.search(r"\b(gia von|gia von luc ban|gia von hang|gia nhap|don gia nhap)\b", all_str)),
        "has_inventory": bool(re.search(r"\b(ton kho|ton cuoi|ton thuc|ton cuoi ky|the kho|bao cao ton kho|don hang lo|lo hang|don nhap hang chi tiet)\b", all_str)),
        "has_debt_balance": has_debt_bal,
        "has_import": has_import_tbl or bool(re.search(r"\b(nha cung cap|ncc|don gia nhap|gia nhap)\b", all_str)),
        "has_debt": has_debt_any,
        "has_delivery": bool(re.search(r"\b(giao hang|van chuyen|phi van chuyen|phi ship)\b", all_str)),
        "has_warranty": bool(re.search(r"\bbao hanh\b", all_str)),
    }
    return flags


def dump_aux_tables(tables, con, skip_keys=None):
    """Persist store auxiliary raw tables into SQLite as raw_<slug> so Text-to-SQL sees all domains."""
    import re
    from .text import fold
    skip_keys = skip_keys or set()
    used_names = {"orders", "lines", "extras", "meta", "item_categories", "customer_groups", "staff_codes", "unit_conversions", "price_changes"}
    date_col_re = re.compile(
        r"^(?:ngay|date|tu_ngay|den_ngay|han_su_dung|hansudung|han_dung|hsd|han_thanh_toan|han_tra|thoi_gian)(?:_|$)"
    )
    serial_re = re.compile(r"^\d{5}(?:\.0+)?$")

    def _norm_cell(val, is_date_col: bool) -> str:
        if val is None:
            return ""
        if isinstance(val, _dt.datetime):
            return val.date().isoformat()
        if isinstance(val, _dt.date):
            return val.isoformat()
        s = str(val)
        if is_date_col and serial_re.fullmatch(s.strip()):
            serial = int(float(s.strip()))
            if 35000 <= serial <= 65000:
                return (EXCEL_EPOCH + _dt.timedelta(days=serial)).isoformat()
        return s

    for t in tables:
        if (t.file, t.sheet) in skip_keys:
            continue
        if not t.header or not t.rows or len(t.rows) > 250000:
            continue
        base_slug = re.sub(r"[^a-z0-9]+", "_", fold(f"{t.file}_{t.sheet}")).strip("_")
        tbl_name = f"raw_{base_slug}"[:52]
        if tbl_name in used_names:
            idx = 2
            while f"{tbl_name}_{idx}" in used_names:
                idx += 1
            tbl_name = f"{tbl_name}_{idx}"
        used_names.add(tbl_name)

        col_names = []
        seen_cols = set()
        for ci, h in enumerate(t.header):
            cname = re.sub(r"[^a-z0-9]+", "_", fold(str(h))).strip("_") or f"col_{ci}"
            if cname[0].isdigit():
                cname = "c_" + cname
            orig = cname
            k = 2
            while cname in seen_cols:
                cname = f"{orig}_{k}"
                k += 1
            seen_cols.add(cname)
            col_names.append(cname)

        if not col_names:
            continue
        cols_ddl = ", ".join(f'"{c}" TEXT' for c in col_names)
        con.execute(f'CREATE TABLE "{tbl_name}" ({cols_ddl})')
        placeholders = ",".join("?" for _ in col_names)
        n_c = len(col_names)
        is_date_mask = [
            bool(date_col_re.search(c)) and not (c.endswith("_ngay") and c not in ("tu_ngay", "den_ngay"))
            for c in col_names
        ]
        batch = []
        for r in t.rows:
            row_vals = [_norm_cell(r[i], is_date_mask[i]) if i < len(r) else "" for i in range(n_c)]
            batch.append(tuple(row_vals))
        con.executemany(f'INSERT INTO "{tbl_name}" VALUES ({placeholders})', batch)
        if len(t.rows) >= 500:
            idx_cols = [c for c in col_names if c in (
                "ma_hoa_don", "ma_don", "ma_don_hang", "so_don", "ma_bill",
                "ma_hang_hoa", "ma_sku", "ma_lo", "ma_phieu_nhap", "ma_khach_hang",
            ) or c.startswith("ngay")]
            for ic in idx_cols[:4]:
                con.execute(f'CREATE INDEX IF NOT EXISTS "ix_{tbl_name}_{ic}" ON "{tbl_name}"("{ic}")')


def build_one(store_dir: Path, store: str, out_dir: Path, contract=None):
    import re
    from .text import fold
    tables = load_tables(store_dir)
    if contract is None:
        contract, meta = infer_contract(store, tables=tables)
        if contract is None:
            return None, meta
    uc_rows = extract_unit_conversions(tables, store_dir=store_dir)
    ds = build_dataset(store_dir, store, contract=contract, tables=tables, unit_conversions=uc_rows)
    item_rows, cust_rows = extract_catalogs_from_tables(tables)

    cid_to_group = {}
    name_to_groups = defaultdict(set)
    for _, grp, cid, ncn, _ in cust_rows:
        if not grp:
            continue
        if cid:
            cid_to_group.setdefault(fold(cid), grp)
        if ncn:
            name_to_groups[ncn].add(grp)

    for o in ds.orders.values():
        if not o.customer_group:
            fc = fold(o.customer)
            if fc not in ("", "khach le", "kl", "le"):
                grp = cid_to_group.get(fold(o.customer_id)) if o.customer_id else None
                if not grp:
                    fc_clean = re.sub(r"\s+", " ", fold(_strip_cust_phone(o.customer)))
                    grps = name_to_groups.get(fc) or name_to_groups.get(fc_clean)
                    if grps and len(grps) == 1:
                        grp = next(iter(grps))
                if grp:
                    o.customer_group = grp
                    for ln in o.lines:
                        if not ln.customer_group:
                            ln.customer_group = grp

    out_path = out_dir / f"{store}.sqlite"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists():
        out_path.unlink()
    con = sqlite3.connect(out_path)
    con.executescript(DDL)
    orders = []
    for o in ds.orders.values():
        orders.append((
            o.id, o.date.isoformat() if o.date else None, float(o.revenue),
            o.status, o.staff, o.customer, getattr(o, "hour", None), getattr(o, "shift", "") or "",
            getattr(o, "customer_id", "") or "", getattr(o, "customer_group", "") or "",
            getattr(o, "channel", "") or "", getattr(o, "payment_method", "") or "",
            getattr(o, "discount", None), getattr(o, "shipping_fee", None),
            getattr(o, "tax", None), getattr(o, "total_payable", None),
            getattr(o, "paid", None), getattr(o, "debt", None),
            getattr(o, "note", "") or "", getattr(o, "vehicle", "") or "", getattr(o, "plate", "") or "",
        ))
    lines = []
    for ln in ds.lines:
        lines.append((
            ln.order_id, ln.date.isoformat() if ln.date else None, ln.item,
            ln.qty, ln.qty_sold, ln.unit, ln.money, ln.status, ln.staff,
            getattr(ln, "note", "") or "",
            getattr(ln, "unit_price", None), getattr(ln, "discount", None),
            getattr(ln, "cost_price", None), getattr(ln, "imei", "") or "",
        ))
    con.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", orders)
    con.executemany("INSERT INTO lines VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", lines)
    extra_rows = []
    for kind, recs in sorted((ds.extra or {}).items()):
        for rec in recs or []:
            d = rec.get("date")
            extra_rows.append((kind, d.isoformat() if hasattr(d, "isoformat") else d,
                               float(rec.get("money") or 0.0)))
    con.executemany("INSERT INTO extras VALUES (?,?,?)", extra_rows)
    con.executemany("INSERT INTO item_categories VALUES (?,?,?,?,?,?,?,?,?,?,?)", item_rows)
    con.executemany("INSERT INTO customer_groups VALUES (?,?,?,?,?)", cust_rows)
    staff_rows = [(k, v) for k, v in (getattr(ds, "staff_codes", None) or {}).items()]
    con.executemany("INSERT INTO staff_codes VALUES (?,?)", staff_rows)
    con.executemany("INSERT INTO unit_conversions VALUES (?,?,?,?)", uc_rows)
    pc_rows = extract_price_changes(tables)
    con.executemany("INSERT INTO price_changes VALUES (?,?,?,?)", pc_rows)
    n_cust_distinct = len({o[5].strip().lower() for o in orders if o[5] and o[5].strip()})
    n_cg_distinct = len(set(r[4] for r in cust_rows if r[4] and r[4] not in ("khach le", "le")))
    schema_flags = extract_schema_flags(tables, store_dir=store_dir, n_cust=n_cust_distinct, n_cg=n_cg_distinct)

    skip_keys = set()
    for spec in contract.get("main", []):
        for f_k, s_k in spec.get("keys", []):
            skip_keys.add((f_k, s_k))
    if contract.get("item_source"):
        for f_k, s_k in contract["item_source"].get("keys", []):
            skip_keys.add((f_k, s_k))
    dump_aux_tables(tables, con, skip_keys=skip_keys)

    con.executemany("INSERT INTO meta VALUES (?,?)", [
        ("store", store), ("orders", str(len(orders))), ("lines", str(len(lines))),
        ("categories", str(len({r[4] for r in item_rows if r[4]}))),
        ("customer_groups", str(len({r[4] for r in cust_rows if r[4]}))),
        ("schema_flags", json.dumps(schema_flags, ensure_ascii=False)),
    ])
    con.commit()

    dates = [o[1] for o in orders if o[1]]
    statuses = sorted({o[3] for o in orders if o[3]})
    items = [r[0] for r in con.execute(
        "SELECT item, COUNT(*) c FROM lines WHERE item<>'' GROUP BY item ORDER BY c DESC LIMIT 40")]
    staff = [r[0] for r in con.execute(
        "SELECT staff, COUNT(*) c FROM orders WHERE staff<>'' GROUP BY staff ORDER BY c DESC LIMIT 20")]
    card = {
        "business_id": store,
        "date_min": min(dates) if dates else None,
        "date_max": max(dates) if dates else None,
        "n_orders": len(orders),
        "n_lines": len(lines),
        "statuses": statuses,
        "top_items": items,
        "staff": staff,
    }
    con.close()
    (out_dir / f"{store}.schema.json").write_text(
        json.dumps(card, ensure_ascii=False, indent=1), encoding="utf-8")
    return card, "OK"


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=["public", "train", "all"], default="all")
    ap.add_argument("--stores", default="")
    args = ap.parse_args()
    only = {s for s in args.stores.split(",") if s}
    root = OUT / "normalized"

    for split, base in (("public", PUBLIC_DATA), ("train", TRAIN_DATA)):
        if args.split != "all" and args.split != split:
            continue
        out_dir = root / split
        out_dir.mkdir(parents=True, exist_ok=True)
        for sid in sorted(x.name for x in base.iterdir() if x.is_dir()):
            if only and sid not in only:
                continue
            contract = None
            try:
                card, meta = build_one(base / sid, sid, out_dir, contract=contract)
            except Exception as exc:
                card, meta = None, f"{type(exc).__name__}: {exc}"
            if card is None:
                print(f"{split:6s} {sid:9s} SKIP {meta}", flush=True)
            else:
                print(f"{split:6s} {sid:9s} orders={card['n_orders']:6d} "
                      f"lines={card['n_lines']:7d} {card['date_min']}..{card['date_max']}", flush=True)
    print("done")


if __name__ == "__main__":
    main()
