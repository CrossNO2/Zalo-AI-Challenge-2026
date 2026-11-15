"""Declarative store contracts and a deterministic dataset builder.

A contract maps a store's files/columns to one normalized model:
  lines   -> one row per item line (or per ticket when grain="row")
  orders  -> one row per order, with revenue and status
No contract contains answers or question ids.
"""
from __future__ import annotations

import re
from collections import OrderedDict
from dataclasses import dataclass, field
from pathlib import Path

from .io import load_files
from .schema import profile_table, sheet_year
import datetime as _dt
from .text import fold, money, nq, pdate, EXCEL_EPOCH

_CANCEL_RE = re.compile(r"\b(?:huy|huy don|don huy|cancel|canceled|cancelled)\b")
_RETURN_SUBS = (
    "tra hang", "hoan hang", "hoan tra", "return", "hang tra ve",
    "khong giao duoc", "that bai", "that_bai", "khong thanh cong", "chua thanh cong",
    "khach tra hang", "mang tra", "doi tra",
)
_COMPLETED_SUBS = (
    "xong", "hoan thanh", "completed", "da giao", "dang giao", "dang van chuyen",
    "dang ship", "dang hoat dong", "da lay", "dang gui", "shipping", "ok",
    "dang xu ly", "dang giao dich", "da nhap hang", "received", "true",
)
_PAYMENT_NOTE_RE = re.compile(r"\b(tien mat|tien|chuyen khoan|ck|the|coc|no|da thanh toan|ghi so)\b")
_EXPLICIT_RETURN_NOTE_RE = re.compile(r"\b(tra hang|tra lai|hoan hang|hoan tra|doi tra|khach tra lai|bao hanh)\b")
_TOPPING_SPLIT_RE = re.compile(r"^(.+?)\s*\+\s*(?:(\d+)\s+)?(.+?)\s*\(([\d.,]+)\s*đ\)\s*$", re.IGNORECASE)
_VEHICLE_PLATE_RE = re.compile(r"^(.*?)\s+([0-9]{2}[A-Za-z0-9]{1,2}-[0-9]{3,}\.?[0-9]*)\s*$")
_STAFF_HONORIFIC_RE = re.compile(r"^(?:a|anh|c|chi|e|em|chu|bac|co)\b\.?\s*")


def status_kind(value) -> str:
    f = fold(value)
    if not f:
        return "unknown"
    if _CANCEL_RE.search(f) and "huy hieu" not in f:
        return "cancel"
    if any(k in f for k in _RETURN_SUBS):
        return "return"
    if re.search(r"\btra lai\b", f) and "kiem tra lai" not in f and "check lai" not in f:
        return "return"
    if re.search(r"\bkhach tra\b", f) and not re.search(r"\b(?:het|du|tien|no)\b", f):
        return "return"
    if re.search(r"\bbao hanh\b", f):
        return "warranty"
    if any(k in f for k in _COMPLETED_SUBS):
        return "completed"
    if "thanh cong" in f and "khong thanh cong" not in f and "chua thanh cong" not in f:
        return "completed"
    return "other"


def _resolve_note_status(note_val: str) -> str:
    """Infer order/ticket status from free-text note when raw status is empty/missing."""
    if not note_val:
        return "unknown"
    fnote = fold(note_val)
    if not fnote:
        return "unknown"
    is_pay_note = bool(_PAYMENT_NOTE_RE.search(fnote))
    if is_pay_note and not _EXPLICIT_RETURN_NOTE_RE.search(fnote):
        return "unknown"
    note_st = status_kind(note_val)
    if note_st in ("cancel", "return", "warranty"):
        return note_st
    if note_st == "completed" and not is_pay_note:
        return "completed"
    return "unknown"


def _clean_item_name(s: str) -> str:
    return re.sub(r"\s+", " ", str(s or "")).strip()


def _is_repeated_header(raw, header_sig: tuple[str, ...]) -> bool:
    n = len(header_sig)
    return n > 0 and len(raw) >= n and tuple(str(x).strip() for x in raw[:n]) == header_sig


def _split_topping_line(item_raw: str, m_val: float | None):
    """Split 'Món + [k ]Topping (Xđ)' -> (base_item, base_money, top_item, top_qty, top_money) or None."""
    m = _TOPPING_SPLIT_RE.match(item_raw)
    if not m or m_val is None:
        return None
    top_amt = money(m.group(4))
    if top_amt is None or top_amt < 0 or m_val < top_amt:
        return None
    base_item = _clean_item_name(m.group(1))
    top_qty = float(int(m.group(2))) if m.group(2) else 1.0
    top_raw = _clean_item_name(m.group(3))
    top_item = top_raw if fold(top_raw).startswith("topping ") else f"Topping {top_raw}"
    return base_item, float(m_val - top_amt), top_item, top_qty, float(top_amt)


def _split_vehicle_plate(vehicle_raw: str, plate_raw: str) -> tuple[str, str]:
    v = _clean_item_name(vehicle_raw)
    p = _clean_item_name(plate_raw)
    if v and not p:
        m = _VEHICLE_PLATE_RE.match(v)
        if m:
            return _clean_item_name(m.group(1)), m.group(2).strip()
    return v, p


def parse_qty(value):
    if value is None:
        return None
    s = str(value).strip().replace(",", ".")
    m = re.search(r"-?\d+(?:\.\d+)?", s)
    if not m:
        return None
    try:
        return float(m.group(0))
    except ValueError:
        return None


def parse_datetime_cell(v, default_year: int | None = None):
    if v is None:
        return None, None, ""
    if isinstance(v, _dt.datetime):
        d = v.date()
        h = v.hour
        sh = "sang" if 6 <= h <= 13 else ("chieu" if 14 <= h <= 21 else "khac")
        return d, h, sh
    if isinstance(v, _dt.date):
        return v, None, ""

    s = str(v).strip()
    if not s:
        return None, None, ""

    h = None
    sh = ""

    # Check Excel serial
    if re.fullmatch(r"\d{4,6}(?:\.\d+)?", s):
        try:
            serial = float(s)
            if 36526 <= serial <= 73051:
                d = EXCEL_EPOCH + _dt.timedelta(days=int(serial))
                frac = serial - int(serial)
                if frac > 1e-6:
                    total_secs = int(round(frac * 86400))
                    h = (total_secs // 3600) % 24
                    sh = "sang" if 6 <= h <= 13 else ("chieu" if 14 <= h <= 21 else "khac")
                return d, h, sh
        except ValueError:
            pass

    # Check string with time pattern
    tm = re.search(r"\b(\d{1,2}):(\d{2})(?::(\d{2}))?\b", s)
    if tm:
        cand_h = int(tm.group(1))
        if 0 <= cand_h <= 23:
            h = cand_h
            sh = "sang" if 6 <= h <= 13 else ("chieu" if 14 <= h <= 21 else "khac")

    # Clean out time for date parsing
    s_clean = re.sub(r"\b\d{1,2}:\d{2}(?::\d{2})?\b", "", s).strip()
    s_clean = re.sub(r"\s+", " ", s_clean).strip()
    d = pdate(s_clean, default_year=default_year) if s_clean else None
    if not d:
        d = pdate(s, default_year=default_year)

    return d, h, sh


@dataclass
class Line:
    order_id: str
    date: object
    money: float | None
    status: str
    item: str
    qty: float | None
    staff: str
    customer: str
    unit: str
    note: str = ""
    qty_sold: float | None = None
    row: tuple = ()
    raw: list = field(default_factory=list)
    hour: int | None = None
    shift: str = ""
    unit_price: float | None = None
    discount: float | None = None
    cost_price: float | None = None
    imei: str = ""
    customer_id: str = ""
    customer_group: str = ""
    channel: str = ""
    payment_method: str = ""
    order_discount: float | None = None
    shipping_fee: float | None = None
    tax: float | None = None
    total_payable: float | None = None
    paid: float | None = None
    debt: float | None = None


@dataclass
class Order:
    id: str
    date: object
    status: str
    revenue: float
    staff: str = ""
    customer: str = ""
    lines: list = field(default_factory=list)
    hour: int | None = None
    shift: str = ""
    customer_id: str = ""
    customer_group: str = ""
    channel: str = ""
    payment_method: str = ""
    discount: float | None = None
    shipping_fee: float | None = None
    tax: float | None = None
    total_payable: float | None = None
    paid: float | None = None
    debt: float | None = None
    note: str = ""
    vehicle: str = ""
    plate: str = ""


@dataclass
class Dataset:
    store: str
    orders: OrderedDict
    lines: list
    extra: dict = field(default_factory=dict)
    warnings: list = field(default_factory=list)
    item_categories: dict = field(default_factory=dict)
    item_codes: dict = field(default_factory=dict)
    customer_groups: dict = field(default_factory=dict)
    staff_codes: dict = field(default_factory=dict)
    unit_conversions: dict = field(default_factory=dict)
    price_changes: list = field(default_factory=list)
    store_schema_flags: dict = field(default_factory=dict)
    item_meta: dict = field(default_factory=dict)
    db_path: str = ""

    def order_list(self, include_cancelled=False, include_returned=False):
        out = []
        for o in self.orders.values():
            if not include_cancelled and o.status == "cancel":
                continue
            if not include_returned and o.status == "return":
                continue
            out.append(o)
        return out

    def item_lines(self, include_cancelled=False, include_returned=False):
        key = ("_item_lines", include_cancelled, include_returned)
        if hasattr(self, key[0] + f"_{key[1]}_{key[2]}"):
            return getattr(self, key[0] + f"_{key[1]}_{key[2]}")
        out = []
        for ln in self.lines:
            o = self.orders.get(ln.order_id)
            if o is not None:
                if not include_cancelled and o.status == "cancel":
                    continue
                if not include_returned and o.status == "return":
                    continue
            out.append(ln)
        setattr(self, key[0] + f"_{key[1]}_{key[2]}", out)
        return out


def _col_index(table, aliases):
    """Resolve a column by exact normalized header or a substring alias."""
    if not aliases:
        return None
    if isinstance(aliases, str):
        aliases = [aliases]
    norm = [nq(a).replace(" ", "") for a in aliases]
    # Prefer the first alias, then fall back to later aliases.
    for a in norm:
        for i, h in enumerate(table.header):
            if nq(h).replace(" ", "") == a:
                return i
    for a in norm:
        for i, h in enumerate(table.header):
            if a in nq(h).replace(" ", ""):
                return i
    return None


def _split_camel_fold(s: str) -> str:
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", str(s))
    return re.sub(r"[\s_]+", " ", fold(s)).strip()


QTY_BASE_ALIASES = (
    "sl quy doi", "so luong quy doi", "slquydoi",
    "sl co ban", "so luong co ban", "slco ban",
    "sl (dv co ban)", "sl dv co ban", "so luong dv co ban",
    "sl co so", "so luong co so",
    "sl le", "so luong le", "quy ra dv le",
)
QTY_SOLD_ALIASES = ("so luong ban", "sl ban", "so luong", "soluong", "sluong", "slg", "s.l", "sl")
QTY_SOLD_EXCLUDE = ("quy doi", "quydoi", "co ban", "co so", "le", "ton", "nhap", "giao", "tra", "ky")

_UNIT_PRICE_ALIASES = (
    "gia don vi", "don gia", "gia 1 dv", "gia ban le", "gia ban",
    "gia san pham", "gia le", "gia niem yet", "dg", "gia", "price",
)
_UNIT_PRICE_EXCLUDE = ("nhap", "von", "giam", "tri gia")
_LINE_DISCOUNT_ALIASES = ("chiet khau", "giam (d)", "giam d", "giam gia", "khuyen mai", "ck")
_LINE_DISCOUNT_EXCLUDE = ("hd", "hoa don", "ty le", "ten km", "ten khuyen mai", "ma km", "ma giam", "ma khuyen mai", "chuong trinh")


def _opt_col(table, aliases, exclude=(), skip_indices=()):
    """Resolve an optional enrichment column with camelCase splitting and exclusions."""
    hdrs = [_split_camel_fold(h) for h in table.header]
    excl = tuple(_split_camel_fold(e) for e in exclude)
    skip = set(skip_indices)
    norm_a = [_split_camel_fold(a) for a in aliases]
    for a in norm_a:
        ac = a.replace(" ", "")
        for i, h in enumerate(hdrs):
            if i in skip or not h:
                continue
            if any(e in h for e in excl):
                continue
            if h == a or h.replace(" ", "") == ac:
                return i
    for a in norm_a:
        if len(a) < 4:
            continue
        for i, h in enumerate(hdrs):
            if i in skip or not h:
                continue
            if any(e in h for e in excl):
                continue
            if re.search(rf"\b{re.escape(a)}\b", h):
                return i
    return None


NON_ITEM_ADJUSTMENT_RE = re.compile(
    r"^(voucher|phi ship|phi giao hang|phi van chuyen|dung \d+ diem|doi diem|giam gia|chiet khau)\b"
)


def _is_order_adjustment(item_raw: str) -> bool:
    f = fold(item_raw)
    return bool(f and NON_ITEM_ADJUSTMENT_RE.match(f))


def _is_summary_item(item_raw: str, oid_raw: str, qty) -> bool:
    """Monthly/daily totals in the item column, but never real products."""
    if not item_raw:
        return False
    raw_lower = str(item_raw).strip().lower()
    if raw_lower.startswith(("tổng", "cộng", "tc ")):
        return True
    f = fold(item_raw)
    if not f:
        return False
    if re.match(r"^(tong|cong|tc)(\s+(ngay|thang|nam|cong|ket|thu|chi|tien|doanh thu|don|bill|so)\b|\s*\d|\s*:|\s*$)", f):
        return True
    if not oid_raw and qty is None and re.match(r"^(tong|cong)\b", f):
        return True
    return False


def _summary_row(row, summary_any):
    for x in row:
        fx = fold(str(x))
        if fx.startswith("ghi chu:"):
            return True
    if not summary_any:
        return False
    f = fold(" ".join(str(x) for x in row))
    return any(fold(x) in f[:40] for x in summary_any)


def _match_files(store_dir: Path, patterns):
    out = []
    for p in sorted(store_dir.iterdir()):
        if not p.is_file():
            continue
        for pat in patterns:
            if re.search(pat, p.name):
                out.append(p)
                break
    return out


def load_tables(store_dir: Path):
    """Profile every table in a store once, so contracts can reuse the cache."""
    tables = []
    for file, sheet, rows, err in load_files(store_dir):
        if err:
            continue
        forced = 0 if file.lower().endswith((".sqlite", ".db")) else None
        t = profile_table(file, sheet, rows, header_index=forced)
        if t:
            tables.append(t)
    return tables


def _tables_for(spec, tables):
    """Filter an already-profiled table list for one contract source."""
    keys = spec.get("keys")
    if keys:
        want = {(f, s) for f, s in keys}
        return [t for t in tables if (t.file, t.sheet) in want]
    want_file = spec.get("file")
    want_sheet = spec.get("sheet")
    want_table = spec.get("table")
    exclude = spec.get("exclude_sheets", [])
    out = []
    for t in tables:
        if want_file and not re.search(want_file, t.file):
            continue
        if want_sheet and t.sheet != want_sheet:
            continue
        if want_table and t.sheet != want_table and t.file.endswith((".sqlite", ".db")):
            continue
        if any(re.search(pat, t.sheet or "") for pat in exclude):
            continue
        out.append(t)
    return out


def _build_product_maps(tables) -> tuple[dict[str, str], dict[str, str], dict[str, str]]:
    """Build (code->name, code->base_unit, name->base_unit) maps from tables."""
    code_to_name: dict[str, str] = {}
    code_to_unit: dict[str, str] = {}
    name_to_unit: dict[str, str] = {}
    _BAD_NAME = ("nhom", "loai", "mo ta", "hinh anh", "ghi chu", "don vi")
    for t in tables:
        hdr = [_split_camel_fold(c) for c in t.header]
        code_cols = [
            i for i, h in enumerate(hdr)
            if "lien quan" not in h
            and any(k in h for k in ("ma hang", "mahang", "ma h hoa", "ma sp", "masp", "ma san pham", "ma hh", "sku", "ma vach", "mavach", "barcode"))
        ]
        code_set = set(code_cols)
        name_col = unit_col = None
        for i, h in enumerate(hdr):
            if i in code_set or any(bad in h for bad in _BAD_NAME) or re.search(r"\bma\b", h):
                continue
            if any(k in h for k in ("ten hang", "ten sp", "ten san pham", "ten mon")) or h in ("ten goi", "tengoi", "mon"):
                name_col = i
                break
        if name_col is None:
            for i, h in enumerate(hdr):
                if i in code_set or any(bad in h for bad in _BAD_NAME) or re.search(r"\bma\b", h):
                    continue
                if any(k in h for k in ("mat hang", "san pham", "chi tiet hang")) or h in ("item", "product"):
                    name_col = i
                    break
        tname = _split_camel_fold(f"{t.file} {t.sheet}")
        is_catalog = len(t.rows) <= 5000 and any(
            k in tname for k in ("san pham", "sanpham", "hang hoa", "hanghoa", "danh muc", "danhmuc", "vat tu", "vattu", "item", "menu", "product")
        )
        for i, h in enumerate(hdr):
            if i in code_set or i == name_col:
                continue
            if any(p in h for p in ("gia", "tien", "von", "cost", "price", "quy doi", "lon", "nhap")):
                continue
            if h in ("dvt", "don vi", "don vi tinh", "don vi co so", "don vi co ban", "dv co ban") or (is_catalog and "don vi" in h):
                if is_catalog or "co so" in h or "co ban" in h:
                    unit_col = i
                    break
        if code_cols and name_col is not None:
            for r in t.rows:
                n = _clean_item_name(r[name_col]) if name_col < len(r) and r[name_col] is not None else ""
                if not n or n == "None":
                    continue
                fn = fold(n)
                u = fold(str(r[unit_col]).strip()) if unit_col is not None and unit_col < len(r) and r[unit_col] is not None else ""
                if u:
                    name_to_unit.setdefault(fn, u)
                for cc in code_cols:
                    c = str(r[cc]).strip() if cc < len(r) and r[cc] is not None else ""
                    if c:
                        fc = fold(c)
                        code_to_name.setdefault(fc, fn)
                        if u:
                            code_to_unit.setdefault(fc, u)
    return code_to_name, code_to_unit, name_to_unit


def _build_product_code_map(tables):
    """Map folded product codes (SP0001) to folded product names."""
    return _build_product_maps(tables)[0]


def _parse_readme_unit_conversions(store_dir: Path | None) -> list[tuple[str, str, float, str]]:
    """Parse unit conversion rules from README.md ('Quy đổi đơn vị' bullets and 'Hàng theo bó')."""
    if store_dir is None:
        return []
    rm_path = Path(store_dir) / "README.md"
    if not rm_path.exists():
        return []
    txt = rm_path.read_text(encoding="utf-8", errors="ignore")
    out = []
    # 1. 'Hàng theo bó': item1, item2 bán theo bó, 1 bó = 10 cây
    for m in re.finditer(
        r"hàng theo bó[^:]*:\s*(.+?)\s+bán theo\s+([^,\n]+),\s*(\d+(?:[.,]\d+)?)\s+([^=;\n]+?)\s*=\s*(\d+(?:[.,]\d+)?)\s+([^.;\n]+)",
        txt,
        flags=re.IGNORECASE,
    ):
        items_str, _, lhs_s, lu_s, rhs_s, bu_s = m.groups()
        lhs = float(lhs_s.replace(",", "."))
        rhs = float(rhs_s.replace(",", "."))
        lu, bu = fold(lu_s), fold(bu_s)
        if lhs > 0 and rhs > 0 and lu and bu:
            fac = rhs / lhs
            for it in items_str.split(","):
                ni = fold(_clean_item_name(it))
                if ni:
                    out.append((ni, lu, fac, bu))
                    out.append((ni, bu, 1.0, bu))

    # 2. Bulleted '- <item>: <N> <large> = <M> <base>'
    in_uc = False
    for ln in txt.splitlines():
        low = fold(ln)
        if "quy doi don vi" in low:
            in_uc = True
            continue
        if in_uc:
            if ln.startswith("##") or (ln.startswith("- **") and "=" not in ln):
                in_uc = False
                continue
            m = re.match(r"^\s*-\s*(.+?)\s*:\s*(\d+(?:[.,]\d+)?)\s+(.+?)\s*=\s*(\d+(?:[.,]\d+)?)\s+(.+?)\s*$", ln)
            if m:
                it_s, lhs_s, lu_s, rhs_s, bu_s = m.groups()
                lhs = float(lhs_s.replace(",", "."))
                rhs = float(rhs_s.replace(",", "."))
                ni, lu, bu = fold(_clean_item_name(it_s)), fold(lu_s), fold(bu_s)
                if ni and lu and bu and lhs > 0 and rhs > 0:
                    out.append((ni, lu, rhs / lhs, bu))
                    out.append((ni, bu, 1.0, bu))
    return out


def extract_unit_conversions_rows(tables, store_dir: Path | None = None) -> list[tuple[str, str, float, str]]:
    """Extract (norm_item, norm_unit, factor_to_base, base_unit) from catalog tables & README.md."""
    code_to_name, code_to_unit, name_to_unit = _build_product_maps(tables)
    raw_entries = []  # (norm_item, norm_unit, raw_ratio_str, base_unit)
    direct_entries = []  # (norm_item, norm_unit, factor, base_unit)

    for t in tables or []:
        if not t.rows or len(t.rows) > 5000:
            continue
        tbl_name = fold(t.file + " " + (t.sheet or ""))
        hdr = [_split_camel_fold(c) for c in t.header]
        hdr_flat = " ".join(hdr)
        is_uc_tbl = (
            any(k in tbl_name for k in ("quy doi", "quydoi", "don vi", "donvi"))
            or "quy doi" in hdr_flat
            or "hesoquydoi" in hdr_flat
            or "ty le" in hdr_flat
            or "dv lon" in hdr_flat
            or "dv nhap" in hdr_flat
            or ("he so" in hdr_flat and ("dv" in hdr_flat or "don vi" in hdr_flat))
        )
        if not is_uc_tbl:
            continue

        def _is_price(h: str) -> bool:
            return any(p in h for p in ("gia", "tien", "von", "cost", "price"))

        item_c = code_c = unit_c = ratio_c = base_c = conv_text_c = None
        for i, h in enumerate(hdr):
            if item_c is None and not re.search(r"\bma\b", h) and (any(k in h for k in ("ten san pham", "ten hang", "ten mon", "san pham", "mat hang", "hang hoa")) or h in ("hang", "mon")):
                item_c = i
            elif code_c is None and "lien quan" not in h and any(k in h for k in ("ma sp", "masp", "ma hang", "mahang", "ma h hoa", "ma hh", "ma vach", "mavach", "barcode", "sku")):
                code_c = i
            elif conv_text_c is None and not _is_price(h) and h in ("quy doi", "quy doi don vi"):
                conv_text_c = i
            elif ratio_c is None and not _is_price(h) and any(k in h for k in ("ti le", "ty le", "bang", "he so", "hesoquydoi")):
                ratio_c = i
            elif base_c is None and not _is_price(h) and any(k in h for k in ("co ban", "co so", "dv goc", "don vi goc", "dv nho", "don vi nho")):
                base_c = i

        for i, h in enumerate(hdr):
            if i in (item_c, code_c, conv_text_c, ratio_c, base_c) or _is_price(h):
                continue
            if any(k in h for k in ("dv nhap", "dv lon", "don vi lon", "don vi quy doi", "quy cach", "loai dv")):
                unit_c = i
                break
        if unit_c is None and conv_text_c is None:
            for i, h in enumerate(hdr):
                if i in (item_c, code_c, conv_text_c, ratio_c, base_c) or _is_price(h):
                    continue
                if any(k in h for k in ("don vi", "donvitinh", "dvt")) and not any(b in h for b in ("co ban", "co so", "goc", "nho")):
                    unit_c = i
                    break
        if base_c is None and conv_text_c is not None:
            for i, h in enumerate(hdr):
                if i not in (item_c, code_c, conv_text_c, ratio_c, unit_c) and not _is_price(h) and h in ("dvt", "don vi", "don vi tinh"):
                    base_c = i
                    break

        if item_c is None and code_c is None:
            continue

        for r in t.rows:
            it_val = _clean_item_name(r[item_c]) if item_c is not None and item_c < len(r) and r[item_c] is not None else ""
            cd_val = str(r[code_c]).strip() if code_c is not None and code_c < len(r) and r[code_c] is not None else ""
            if not it_val and cd_val:
                it_val = code_to_name.get(fold(cd_val), cd_val)
            if not it_val:
                continue
            ni = fold(it_val)
            b_val = fold(str(r[base_c]).strip()) if base_c is not None and base_c < len(r) and r[base_c] is not None else ""
            if not b_val:
                b_val = (code_to_unit.get(fold(cd_val), "") if cd_val else "") or name_to_unit.get(ni, "")

            if unit_c is not None and ratio_c is not None:
                u_val = str(r[unit_c]).strip() if unit_c < len(r) and r[unit_c] is not None else ""
                rat_val = str(r[ratio_c]).strip() if ratio_c < len(r) and r[ratio_c] is not None else ""
                if u_val and rat_val:
                    raw_entries.append((ni, fold(u_val), fold(rat_val), b_val))

            if conv_text_c is not None and conv_text_c < len(r) and r[conv_text_c] is not None:
                txt_val = str(r[conv_text_c]).strip()
                if "=" in txt_val:
                    for m in re.finditer(r"(\d+(?:[.,]\d+)?)\s*([^=,\n;]+?)\s*=\s*(\d+(?:[.,]\d+)?)\s*([^=,\n;]+)", txt_val):
                        lhs = float(m.group(1).replace(",", "."))
                        lu = fold(m.group(2))
                        rhs = float(m.group(3).replace(",", "."))
                        ru = fold(m.group(4)) or b_val
                        if lhs > 0 and rhs > 0 and lu and ru:
                            direct_entries.append((ni, lu, rhs / lhs, ru))
                            direct_entries.append((ni, ru, 1.0, ru))

    by_item = {}
    for ni, nu, rr, bu in raw_entries:
        by_item.setdefault(ni, []).append((nu, rr, bu))

    out = []
    seen = set()
    for ni, ents in by_item.items():
        factors = {}
        base_u = next((bu for _, _, bu in ents if bu), "")
        if base_u:
            factors[base_u] = 1.0
        for _ in range(3):
            for nu, rr, bu in ents:
                m_num = re.fullmatch(r"(\d+(?:[.,]\d+)?)", rr.replace(",", "."))
                if m_num:
                    factors[nu] = float(m_num.group(1))
                    continue
                m_ch = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*([a-z0-9]+)", rr.replace(",", "."))
                if m_ch:
                    qty_f = float(m_ch.group(1))
                    ref_u = m_ch.group(2)
                    if ref_u in factors:
                        factors[nu] = qty_f * factors[ref_u]
        for nu, fac in factors.items():
            if (ni, nu) not in seen and fac > 0:
                seen.add((ni, nu))
                out.append((ni, nu, fac, base_u))

    for ni, nu, fac, bu in direct_entries + _parse_readme_unit_conversions(store_dir):
        if (ni, nu) not in seen and fac > 0:
            seen.add((ni, nu))
            out.append((ni, nu, fac, bu))
    return out


def _load_staff_catalog(tables, initial_names: dict) -> dict:
    """Build canonical staff mapping (codes, full names, unique given-names from DanhSachTho/NhanVien)."""
    staff_names = dict(initial_names)
    for t in tables:
        tname = _split_camel_fold(f"{t.file} {t.sheet}")
        is_staff_tbl = any(k in tname for k in ("nhan vien", "nhanvien", "staff")) or bool(re.search(r"\btho\b", tname))
        if not is_staff_tbl:
            continue
        ci = _opt_col(t, ["ma nhan vien", "manhanvien", "ma nv", "manv", "staff id"])
        ni = _opt_col(t, ["ten nhan vien", "ho ten", "ten tho", "ten goi", "tengoi", "ten", "staff name"], exclude=("ma ",))
        if ci is not None and ni is not None:
            for r in t.rows:
                code = str(r[ci]).strip() if ci < len(r) and r[ci] is not None else ""
                val = _clean_item_name(r[ni]) if ni < len(r) and r[ni] is not None else ""
                if code and val and code != str(t.header[ci]).strip():
                    staff_names[code] = val
                    staff_names[fold(code)] = val
        elif ni is not None:
            full_names = []
            for r in t.rows:
                val = _clean_item_name(r[ni]) if ni < len(r) and r[ni] is not None else ""
                if val and val != str(t.header[ni]).strip():
                    full_names.append(val)
            from collections import Counter
            given_counts = Counter(fold(n).split()[-1] for n in full_names if fold(n))
            for fn in full_names:
                ff = fold(fn)
                staff_names.setdefault(fn, fn)
                staff_names.setdefault(ff, fn)
                last_tok = ff.split()[-1] if ff else ""
                if last_tok and given_counts[last_tok] == 1:
                    staff_names.setdefault(last_tok, fn)
    return staff_names


def _resolve_staff(raw_staff: str, staff_names: dict) -> str:
    s = _clean_item_name(raw_staff)
    if not s or not staff_names:
        return s
    hit = staff_names.get(s) or staff_names.get(fold(s))
    if hit:
        return hit
    stripped = _STAFF_HONORIFIC_RE.sub("", fold(s)).strip()
    if stripped and stripped in staff_names:
        canon = staff_names[stripped]
        staff_names[fold(s)] = canon
        return canon
    return s


def _collect_explicit_cancel_slices(main_tables, cols, summary_any) -> set[tuple[str, str, str]]:
    """Return {(file, sheet, YYYY-MM)} slices that have at least one explicit cancel row."""
    explicit_slices = set()
    for t in main_tables:
        idx = {k: _col_index(t, v) for k, v in cols.items()}
        hdr_sig = tuple(str(h).strip() for h in t.header)
        year = sheet_year(t.sheet)
        last_d = None
        has_status_col = idx.get("status") is not None
        for raw in t.rows:
            if _is_repeated_header(raw, hdr_sig) or _summary_row(raw, summary_any):
                continue
            dc = idx.get("date")
            dcell = raw[dc] if dc is not None and dc < len(raw) else ""
            if dcell is not None and str(dcell).strip():
                d, _, _ = parse_datetime_cell(dcell, default_year=year)
                if d:
                    last_d = d
            else:
                d = last_d
            ym = f"{d.year:04d}-{d.month:02d}" if d else ""
            sc = idx.get("status")
            raw_st = str(raw[sc]).strip() if sc is not None and sc < len(raw) and raw[sc] is not None else ""
            st = status_kind(raw_st)
            if st == "unknown" and (not has_status_col or not raw_st):
                nc = idx.get("note")
                nval = str(raw[nc]).strip() if nc is not None and nc < len(raw) and raw[nc] is not None else ""
                if _resolve_note_status(nval) == "cancel":
                    st = "cancel"
            if st == "cancel":
                explicit_slices.add((t.file, t.sheet, ym))
    return explicit_slices


def build_dataset(store_dir: Path, store: str, contract=None, tables=None, unit_conversions=None) -> Dataset:
    if contract is None:
        raise ValueError(f"contract is required for {store}")
    tables = tables if tables is not None else load_tables(store_dir)
    warnings = []
    main_tables = []
    for spec in contract["main"]:
        main_tables.extend(_tables_for(spec, tables))
    if not main_tables:
        raise RuntimeError(f"{store}: no main table matched")

    c = contract["cols"]
    grain = contract.get("grain", "line")
    dedup = contract.get("dedup", False)
    summary_any = contract.get("summary_any", [])
    prefix_sheet = contract.get("order_prefix_sheet", False)

    # catalogs
    products = {}
    staff_names = {}
    for name, spec in (contract.get("catalogs") or {}).items():
        for t in _tables_for(spec, tables):
            ci = _col_index(t, spec["code"])
            ni = _col_index(t, spec["name"])
            if ci is None or ni is None:
                continue
            for r in t.rows:
                code = str(r[ci]).strip() if ci < len(r) else ""
                val = str(r[ni]).strip() if ni < len(r) else ""
                if code and val:
                    target = products if name == "products" else staff_names
                    target[code] = val
                    target[fold(code)] = val

    if not staff_names:
        staff_names = _load_staff_catalog(tables, staff_names)

    uc_rows = unit_conversions if unit_conversions is not None else extract_unit_conversions_rows(tables, store_dir=store_dir)
    uc_map = {(ni, nu): (float(fac), bu or "") for ni, nu, fac, bu in uc_rows if ni and nu and fac}
    explicit_cancel_slices = _collect_explicit_cancel_slices(main_tables, c, summary_any)

    lines: list[Line] = []
    orders: OrderedDict[str, Order] = OrderedDict()
    order_status_override = {}
    order_adj: dict[str, dict[str, float]] = {}
    row_counter = 0

    for t in main_tables:
        idx = {k: _col_index(t, v) for k, v in c.items()}
        if idx.get("item") is None:
            idx["item"] = _opt_col(t, ["lam gi", "cong viec", "hang muc"], exclude=())
        hdr_sig = tuple(str(h).strip() for h in t.header)
        oid_skip = {idx[k] for k in ("order_id", "date", "money", "status", "item", "qty", "staff", "unit", "time", "shift") if idx.get(k) is not None}
        ext_idx = {
            "customer_id": _opt_col(t, ["ma khach hang", "ma kh mua", "ma kh", "ma khach", "ma nguoi mua", "customer id", "makhachhang", "ma the", "so kh"], exclude=("nhom", "loai", "diem")),
            "customer_group": _opt_col(t, ["nhom khach hang", "nhom khach", "nhom kh", "loai khach hang", "loai khach", "loai kh", "loaikhachhang"], exclude=("loai hinh",)),
            "channel": _opt_col(t, ["kenh ban hang", "kenh ban", "kenh dat", "ban qua", "nguon don", "loai ban", "kenh", "nguon"], exclude=("thanh toan",)),
            "payment_method": _opt_col(t, ["phuong thuc tt", "phuong thuc thanh toan", "hinh thuc thanh toan", "thanh toan bang", "tra bang", "pttt", "httt", "phuong thuc"], exclude=("da tra", "khach tra", "tien")),
            "shipping_fee": _opt_col(t, ["phi van chuyen", "phi ship", "phi giao hang"], exclude=()),
            "tax": _opt_col(t, ["thue gtgt", "thue", "vat"], exclude=("ma so thue", "ty le")),
            "total_payable": _opt_col(t, ["tong thanh toan", "tong don", "tong phieu", "tong sau giam gia", "phai thu", "tong tien", "tong bill"], exclude=("hang", "nhap")),
            "paid": _opt_col(t, ["khach da tra", "da tra", "da thu", "khach tra", "thanh toan"], exclude=("hinh thuc", "phuong thuc", "pttt", "httt", "ngay", "han", "tong")),
            "debt": _opt_col(t, ["con phai thu", "con no", "du no", "cong no", "chua tra", "con lai", "no"], exclude=("han no", "ky han", "no.")),
            "unit_price": _opt_col(t, _UNIT_PRICE_ALIASES, exclude=_UNIT_PRICE_EXCLUDE),
            "cost_price": _opt_col(t, ["gia von luc ban", "gia von"], exclude=("hien tai",)),
            "imei": _opt_col(t, ["imei", "serial", "so seri"], exclude=()),
            "vehicle": _opt_col(t, ["dong xe", "ten xe", "phuong tien", "xe"], exclude=("bien so", "tien", "phi", "chi")),
            "plate": _opt_col(t, ["bien so xe", "bien so"], exclude=()),
            "qty_base": _opt_col(t, QTY_BASE_ALIASES, exclude=()),
            "qty_sold_raw": _opt_col(t, QTY_SOLD_ALIASES, exclude=QTY_SOLD_EXCLUDE),
        }
        if grain == "order":
            ext_idx["order_discount"] = _opt_col(t, ["chiet khau", "giam gia hd", "chiet khau hd", "tien giam", "giam gia", "bot"], exclude=("ty le",))
            ext_idx["line_discount"] = None
        else:
            od_i = _opt_col(t, ["giam gia hd", "chiet khau hd", "bot"], exclude=("ty le",))
            ld_i = _opt_col(t, _LINE_DISCOUNT_ALIASES, exclude=_LINE_DISCOUNT_EXCLUDE, skip_indices=oid_skip)
            if od_i is None:
                od_i = _opt_col(t, ["tien giam"], exclude=("hd",), skip_indices=oid_skip | ({ld_i} if ld_i is not None else set()))
            if ld_i is None:
                ld_i = _opt_col(t, ["tien giam"], exclude=("hd",), skip_indices=oid_skip | ({od_i} if od_i is not None else set()))
            ext_idx["order_discount"] = od_i
            ext_idx["line_discount"] = ld_i

        year = sheet_year(t.sheet)
        last_id = None
        last_date = None
        last_hour = None
        last_shift = ""
        last_status = None
        last_staff = ""
        last_customer = ""
        last_cust_id = ""
        last_cust_grp = ""
        last_channel = ""
        last_pm = ""
        seen = set()
        current_lines = []
        current_vehicles = []

        def _first_str(attr):
            for ln_ in current_lines:
                v = getattr(ln_, attr, "")
                if v:
                    return v
            return ""

        def _first_num(attr):
            for ln_ in current_lines:
                v = getattr(ln_, attr, None)
                if v is not None:
                    return v
            return None

        def flush():
            nonlocal current_lines, current_vehicles
            if not current_lines:
                current_vehicles = []
                return
            oid = current_lines[0].order_id
            o = orders.get(oid)
            v_str = next((v for v, _ in current_vehicles if v), "")
            p_str = next((p for _, p in current_vehicles if p), "")
            if o is None:
                first = current_lines[0]
                o = Order(
                    id=oid, date=first.date,
                    status=order_status_override.get(oid, first.status),
                    revenue=0.0, staff=first.staff, customer=first.customer,
                    hour=first.hour, shift=first.shift,
                    customer_id=_first_str("customer_id"),
                    customer_group=_first_str("customer_group"),
                    channel=_first_str("channel"),
                    payment_method=_first_str("payment_method"),
                    discount=_first_num("order_discount"),
                    shipping_fee=_first_num("shipping_fee"),
                    tax=_first_num("tax"),
                    total_payable=_first_num("total_payable"),
                    paid=_first_num("paid"),
                    debt=_first_num("debt"),
                    note=_first_str("note"),
                    vehicle=v_str,
                    plate=p_str,
                )
                orders[oid] = o
            o.lines.extend(current_lines)
            if o.date is None:
                o.date = current_lines[0].date
            if o.hour is None and current_lines[0].hour is not None:
                o.hour = current_lines[0].hour
                o.shift = current_lines[0].shift
            if not o.note:
                o.note = _first_str("note")
            if not o.vehicle and v_str:
                o.vehicle = v_str
            if not o.plate and p_str:
                o.plate = p_str
            if o.status == "unknown":
                o.status = current_lines[0].status
            current_lines = []
            current_vehicles = []

        for raw in t.rows:
            if _is_repeated_header(raw, hdr_sig):
                continue
            row_counter += 1
            if _summary_row(raw, summary_any):
                continue
            def cell(key):
                i = idx.get(key)
                return (raw[i] if i is not None and i < len(raw) else "") if i is not None else ""
            def ecell(key):
                i = ext_idx.get(key)
                return (raw[i] if i is not None and i < len(raw) else "") if i is not None else ""

            oid = str(cell("order_id")).strip()
            date_raw = str(cell("date")).strip()
            item_raw = str(cell("item")).strip()
            status_raw = str(cell("status")).strip()

            # A totals-only spacer row (no order, no date, no item) is not a sale.
            if (grain != "row" and not oid and not date_raw and not item_raw
                    and not status_raw and money(cell("money")) is not None):
                continue
            if grain != "row" and re.match(r"^(tong|cong)\b", fold(oid)):
                continue
            qty_val = parse_qty(cell("qty"))
            if _is_summary_item(item_raw, oid, qty_val):
                continue

            if _is_order_adjustment(item_raw):
                adj_oid = oid or (last_id or "")
                if adj_oid:
                    if prefix_sheet:
                        adj_oid = f"{t.sheet}::{adj_oid}"
                    if dedup:
                        key = (adj_oid, tuple(str(x) for x in raw))
                        if key in seen:
                            continue
                        seen.add(key)
                    m_adj = money(cell("money")) or 0.0
                    adj_rec = order_adj.setdefault(adj_oid, {"disc": 0.0, "ship": 0.0, "voucher": 0.0, "points": 0.0})
                    fit_adj = fold(item_raw)
                    if re.match(r"^(phi ship|phi giao hang|phi van chuyen)\b", fit_adj):
                        adj_rec["ship"] += m_adj
                    elif re.search(r"\bvoucher\b|\bma giam gia\b", fit_adj):
                        adj_rec["voucher"] += abs(m_adj)
                        adj_rec["disc"] += abs(m_adj)
                    elif re.search(r"\bdung\s+\d+\s*diem\b|\bdiem\b", fit_adj):
                        adj_rec["points"] += abs(m_adj)
                        adj_rec["disc"] += abs(m_adj)
                    else:
                        adj_rec["disc"] += abs(m_adj)
                continue

            if grain != "row":
                raw_oid = oid
                generated = False
                if not oid:
                    if last_id:
                        oid = last_id
                    else:
                        oid = f"__row{row_counter}"
                        generated = True
                elif oid != last_id:
                    flush()
                    # status may only be written on the first row of a new order
                    last_status = None
                    last_staff = ""
                    last_customer = ""
                    last_cust_id = ""
                    last_cust_grp = ""
                    last_channel = ""
                    last_pm = ""
                    last_hour = None
                    last_shift = ""
                if not generated:
                    last_id = oid
                elif current_lines:
                    flush()
                    last_status = None
                    last_staff = ""
                    last_customer = ""
                    last_cust_id = ""
                    last_cust_grp = ""
                    last_channel = ""
                    last_pm = ""
                    last_hour = None
                    last_shift = ""
                if prefix_sheet:
                    oid = f"{t.sheet}::{oid}"

            if grain == "row":
                oid = f"__row{row_counter}"
                if current_lines:
                    flush()
                last_status = None
                last_staff = ""
                last_customer = ""
                last_cust_id = ""
                last_cust_grp = ""
                last_channel = ""
                last_pm = ""
                last_hour = None
                last_shift = ""

            date_cell = cell("date")
            if date_cell is not None and str(date_cell).strip():
                d, h, sh = parse_datetime_cell(date_cell, default_year=year)
            else:
                d, h, sh = last_date, last_hour, last_shift
            if h is None:
                time_cell = cell("time")
                if time_cell is not None and str(time_cell).strip():
                    td, th, tsh = parse_datetime_cell(time_cell, default_year=year)
                    if th is not None:
                        h, sh = th, tsh
                    if d is None and td is not None:
                        d = td
            if not sh:
                shift_cell = cell("shift")
                if shift_cell is not None and str(shift_cell).strip():
                    fsh = fold(shift_cell)
                    if "sang" in fsh:
                        sh = "sang"
                    elif "chieu" in fsh or "toi" in fsh:
                        sh = "chieu"
            if d:
                last_date = d
            if h is not None:
                last_hour = h
                last_shift = sh
            elif sh:
                last_shift = sh
            raw_st_val = str(cell("status")).strip()
            note_val = str(cell("note")).strip()
            st = status_kind(raw_st_val)
            if "khong giao duoc" in fold(raw_st_val):
                ym = f"{d.year:04d}-{d.month:02d}" if d else ""
                st = "return" if (t.file, t.sheet, ym) in explicit_cancel_slices else "cancel"
            if st == "unknown" and (idx.get("status") is None or not raw_st_val):
                note_st = _resolve_note_status(note_val)
                if note_st != "unknown":
                    st = note_st
            if st == "unknown" and last_status and not generated:
                st = last_status
            elif st != "unknown":
                last_status = st
            if st == "unknown":
                st = "completed"
            staff = _resolve_staff(str(cell("staff")).strip() or last_staff, staff_names)
            if staff:
                last_staff = staff
            customer = str(cell("customer")).strip() or last_customer
            if customer:
                last_customer = customer

            cust_id = str(ecell("customer_id")).strip() or last_cust_id
            if cust_id:
                last_cust_id = cust_id
            cust_grp = str(ecell("customer_group")).strip() or last_cust_grp
            if cust_grp:
                last_cust_grp = cust_grp
            channel = str(ecell("channel")).strip() or last_channel
            if channel:
                last_channel = channel
            pm = str(ecell("payment_method")).strip() or last_pm
            if pm:
                last_pm = pm

            m = money(cell("money"))
            qs_val = parse_qty(ecell("qty_sold_raw")) if ext_idx["qty_sold_raw"] is not None else parse_qty(cell("qty"))
            qb_explicit = parse_qty(ecell("qty_base")) if ext_idx["qty_base"] is not None else None
            raw_item = _clean_item_name(cell("item"))
            unit = str(cell("unit")).strip()
            note = note_val

            up = money(ecell("unit_price")) if ext_idx["unit_price"] is not None else None
            ldisc = money(ecell("line_discount")) if ext_idx["line_discount"] is not None else None
            cp = money(ecell("cost_price")) if ext_idx["cost_price"] is not None else None
            imei_val = str(ecell("imei")).strip()
            odisc = money(ecell("order_discount")) if ext_idx["order_discount"] is not None else None
            ship_f = money(ecell("shipping_fee")) if ext_idx["shipping_fee"] is not None else None
            tax_v = money(ecell("tax")) if ext_idx["tax"] is not None else None
            tot_p = money(ecell("total_payable")) if ext_idx["total_payable"] is not None else None
            paid_v = money(ecell("paid")) if ext_idx["paid"] is not None else None
            debt_v = money(ecell("debt")) if ext_idx["debt"] is not None else None
            veh_v, plt_v = _split_vehicle_plate(ecell("vehicle"), ecell("plate"))

            if dedup:
                key = (oid, tuple(str(x) for x in raw))
                if key in seen:
                    continue
                seen.add(key)

            def _resolve_qb(it_name: str, u_name: str, q_s: float | None, explicit_b: float | None) -> float | None:
                if explicit_b is not None:
                    return explicit_b
                if q_s is not None and u_name and uc_map:
                    hit = uc_map.get((fold(it_name), fold(u_name)))
                    if hit:
                        return q_s * hit[0]
                return q_s

            def _resolve_item(nm: str) -> str:
                if nm and products:
                    nm = products.get(nm) or products.get(fold(nm), nm)
                return _clean_item_name(nm)

            split_top = _split_topping_line(raw_item, m)
            if split_top is not None:
                base_it, base_m, top_it, top_q, top_m = split_top
                base_it = _resolve_item(base_it)
                top_it = _resolve_item(top_it)
                base_qb = _resolve_qb(base_it, unit, qs_val, qb_explicit)
                ln_base = Line(
                    order_id=oid, date=d, money=base_m, status=st, item=base_it, qty=base_qb,
                    staff=staff, customer=customer, unit=unit, note=note,
                    qty_sold=qs_val, row=tuple(raw), raw=raw, hour=h, shift=sh,
                    unit_price=up, discount=ldisc, cost_price=cp, imei=imei_val,
                    customer_id=cust_id, customer_group=cust_grp, channel=channel,
                    payment_method=pm, order_discount=odisc, shipping_fee=ship_f,
                    tax=tax_v, total_payable=tot_p, paid=paid_v, debt=debt_v,
                )
                top_up = (top_m / top_q) if top_q else top_m
                ln_top = Line(
                    order_id=oid, date=d, money=top_m, status=st, item=top_it, qty=top_q,
                    staff=staff, customer=customer, unit="phần", note=note,
                    qty_sold=top_q, row=tuple(raw), raw=raw, hour=h, shift=sh,
                    unit_price=top_up, discount=None, cost_price=None, imei="",
                    customer_id=cust_id, customer_group=cust_grp, channel=channel,
                    payment_method=pm, order_discount=odisc, shipping_fee=ship_f,
                    tax=tax_v, total_payable=tot_p, paid=paid_v, debt=debt_v,
                )
                lines.extend((ln_base, ln_top))
                current_lines.extend((ln_base, ln_top))
            else:
                item = _resolve_item(raw_item)
                qb_val = _resolve_qb(item, unit, qs_val, qb_explicit)
                ln = Line(
                    order_id=oid, date=d, money=m, status=st, item=item, qty=qb_val,
                    staff=staff, customer=customer, unit=unit, note=note,
                    qty_sold=qs_val, row=tuple(raw), raw=raw, hour=h, shift=sh,
                    unit_price=up, discount=ldisc, cost_price=cp, imei=imei_val,
                    customer_id=cust_id, customer_group=cust_grp, channel=channel,
                    payment_method=pm, order_discount=odisc, shipping_fee=ship_f,
                    tax=tax_v, total_payable=tot_p, paid=paid_v, debt=debt_v,
                )
                lines.append(ln)
                current_lines.append(ln)
            current_vehicles.append((veh_v, plt_v))
        flush()

    # finalize order revenues
    for o in orders.values():
        if grain == "order":
            o.revenue = sum((ln.money or 0.0) for ln in o.lines[:1]) if o.lines else 0.0
        else:
            o.revenue = sum((ln.money or 0.0) for ln in o.lines)

    # item lines from a separate detail fact table (order-grained stores)
    item_spec = contract.get("item_source")
    if item_spec:
        detail_lines: list[Line] = []
        for o in orders.values():
            o.lines = []
        seen_item = set()
        for t in _tables_for(item_spec, tables):
            oi = _col_index(t, item_spec["order_id"])
            ci = _col_index(t, item_spec.get("item_code", []))
            qi = _col_index(t, item_spec.get("qty", []))
            si = _col_index(t, item_spec.get("qty_sold", []))
            mi = _col_index(t, item_spec.get("money", []))
            ui = _col_index(t, item_spec.get("unit", []))
            up_i = _opt_col(t, _UNIT_PRICE_ALIASES, exclude=_UNIT_PRICE_EXCLUDE)
            ld_i = _opt_col(t, _LINE_DISCOUNT_ALIASES, exclude=_LINE_DISCOUNT_EXCLUDE)
            cp_i = _opt_col(t, ["gia von luc ban", "gia von"], exclude=("hien tai",))
            im_i = _opt_col(t, ["imei", "serial", "so seri"], exclude=())
            if oi is None:
                continue
            has_explicit_base_q = (qi is not None and si is not None and qi != si)
            for raw in t.rows:
                oid = str(raw[oi]).strip() if oi < len(raw) else ""
                code = str(raw[ci]).strip() if ci is not None and ci < len(raw) else ""
                item = _clean_item_name(products.get(code) or products.get(fold(code), code))
                qty_raw_b = parse_qty(raw[qi]) if qi is not None and qi < len(raw) else None
                qs_val = parse_qty(raw[si]) if si is not None and si < len(raw) else qty_raw_b
                if _is_summary_item(item, oid, qty_raw_b):
                    continue
                o = orders.get(oid)
                if o is None:
                    continue
                dedup_key = (oid, tuple(str(x).strip() for x in raw))
                if dedup_key in seen_item:
                    continue
                seen_item.add(dedup_key)
                unit = str(raw[ui]).strip() if ui is not None and ui < len(raw) else ""
                if has_explicit_base_q and qty_raw_b is not None:
                    qty_val = qty_raw_b
                elif qs_val is not None and unit and uc_map and (fold(item), fold(unit)) in uc_map:
                    qty_val = qs_val * uc_map[(fold(item), fold(unit))][0]
                else:
                    qty_val = qty_raw_b if qty_raw_b is not None else qs_val
                m_val = money(raw[mi]) if mi is not None and mi < len(raw) else None
                up_val = money(raw[up_i]) if up_i is not None and up_i < len(raw) else None
                ld_val = money(raw[ld_i]) if ld_i is not None and ld_i < len(raw) else None
                cp_val = money(raw[cp_i]) if cp_i is not None and cp_i < len(raw) else None
                im_val = str(raw[im_i]).strip() if im_i is not None and im_i < len(raw) else ""
                ln = Line(order_id=oid, date=o.date, money=m_val,
                          status=o.status, item=item,
                          qty=qty_val,
                          qty_sold=qs_val,
                          staff=o.staff, customer=o.customer, unit=unit, raw=raw,
                          hour=getattr(o, "hour", None), shift=getattr(o, "shift", ""),
                          unit_price=up_val, discount=ld_val, cost_price=cp_val, imei=im_val,
                          customer_id=o.customer_id, customer_group=o.customer_group,
                          channel=o.channel, payment_method=o.payment_method)
                detail_lines.append(ln)
                o.lines.append(ln)
        if detail_lines:
            lines = detail_lines
            for o in orders.values():
                if o.lines and any(ln.money is not None for ln in o.lines):
                    o.revenue = sum((ln.money or 0.0) for ln in o.lines)

    extra = {}
    for name, spec in (contract.get("extras") or {}).items():
        recs = []
        for t in _tables_for(spec, tables):
            di = _col_index(t, spec.get("date", []))
            mi = _col_index(t, spec.get("money", []))
            year = sheet_year(t.sheet)
            last_d = None
            for raw in t.rows:
                if _summary_row(raw, summary_any):
                    continue
                d_str = raw[di].strip() if di is not None and di < len(raw) else ""
                d = pdate(d_str, default_year=year) if d_str else last_d
                if d is None:
                    continue
                last_d = d
                m_val = money(raw[mi]) if mi is not None and mi < len(raw) else None
                if name == "tradein" and (m_val is None or m_val <= 0):
                    continue
                recs.append({"date": d, "money": m_val, "raw": raw})
        extra[name] = recs

    # Fix 2: order-grain stores with item detail:
    # If detail lines provide item-level money (e.g. chi_tiet_don), prefer the sum of detail lines.
    if grain == "order":
        has_phai_thu = any("phai thu" in fold(m) for m in c.get("money", []))
        for o in orders.values():
            if has_phai_thu or (o.revenue or 0) == 0:
                detail_lines = [ln for ln in o.lines if ln.item]
                detail_pos = sum((ln.money or 0.0) for ln in detail_lines if (ln.money or 0) > 0)
                if detail_pos > 0:
                    o.revenue = detail_pos
            elif (o.revenue or 0) == 0 and o.lines:
                pos = sum((ln.money or 0.0) for ln in o.lines if (ln.money or 0) > 0)
                if pos > 0:
                    o.revenue = pos

    for adj_oid, adj in order_adj.items():
        o = orders.get(adj_oid)
        if o is None:
            continue
        if adj["disc"] != 0:
            o.discount = (o.discount or 0.0) + adj["disc"]
        if adj["ship"] != 0:
            o.shipping_fee = (o.shipping_fee or 0.0) + adj["ship"]
        if o.total_payable is None:
            o.total_payable = max(0.0, float(o.revenue or 0.0) + float(o.shipping_fee or 0.0) - float(o.discount or 0.0))

    for o in orders.values():
        if o.total_payable is None and ((o.discount or 0.0) != 0.0 or (o.shipping_fee or 0.0) != 0.0):
            o.total_payable = max(0.0, float(o.revenue or 0.0) + float(o.shipping_fee or 0.0) - float(o.discount or 0.0))

    # Whole-order cancel/return propagation (Rulebook §1 Line 10 & §8 Line 143):
    # If any line in an order is cancelled, returned, or has negative quantity,
    # the entire order is marked cancel/return and excluded from valid sales.
    for o in orders.values():
        if o.status == "cancel" or any(ln.status == "cancel" for ln in o.lines):
            o.status = "cancel"
        elif (o.status == "return"
              or any(ln.status == "return" for ln in o.lines)
              or any((ln.qty is not None and ln.qty < 0) or (ln.qty_sold is not None and ln.qty_sold < 0)
                     for ln in o.lines)):
            o.status = "return"
        if o.status in ("cancel", "return"):
            for ln in o.lines:
                ln.status = o.status

    for adj_oid, adj in order_adj.items():
        o = orders.get(adj_oid)
        if o is None or not o.date or o.status in ("cancel", "return"):
            continue
        if adj.get("voucher", 0.0) > 0:
            extra.setdefault("voucher", []).append({"date": o.date, "money": adj["voucher"]})
        if adj.get("points", 0.0) > 0:
            extra.setdefault("points", []).append({"date": o.date, "money": adj["points"]})

    staff_codes = {fold(k): v for k, v in staff_names.items() if k and v}
    return Dataset(store=store, orders=orders, lines=lines, extra=extra,
                   warnings=warnings, staff_codes=staff_codes,
                   unit_conversions=uc_map)
