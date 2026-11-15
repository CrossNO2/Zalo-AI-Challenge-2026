"""Schema-only contract inference for unseen stores.

The rules are global. No ground-truth answer, question id or business-id
exception is used. Table selection is delegated to the structural archetype
classifier; this module only groups families and emits a build_dataset contract.
"""
from __future__ import annotations

import re

from .archetype import classify, find_role
from .dataset import (
    QTY_BASE_ALIASES,
    QTY_SOLD_ALIASES,
    QTY_SOLD_EXCLUDE,
    _split_camel_fold,
    load_tables,
)
from .text import fold, nq


def _family_rows(tables):
    return sum(t.data_rows for t in tables)


def _role_headers(tables, role):
    out = []
    for t in tables:
        a = classify(t)
        m = a.roles.get(role)
        if m and m.header not in out:
            out.append(m.header)
    return out


def _cluster(tables, kind):
    """Cluster tables of one kind by role-set signature and fuzzy header overlap."""
    groups = []
    for t in tables:
        a = classify(t)
        if a.kind != kind:
            continue
        placed = False
        for g in groups:
            ref = g["arch"]
            if set(ref.roles) != set(a.roles):
                continue
            shared = set(ref.roles) & set(a.roles)
            if not shared:
                continue
            ok = sum(1 for r in shared
                     if nq(ref.roles[r].header) == nq(a.roles[r].header))
            if ok / len(shared) >= 0.6:
                g["tables"].append(t)
                g["archs"].append(a)
                placed = True
                break
        if not placed:
            groups.append({"tables": [t], "archs": [a], "arch": a})
    for g in groups:
        g["rows"] = _family_rows(g["tables"])
        g["conf"] = sum(a.confidence for a in g["archs"]) / len(g["archs"])
    return groups


def _catalog_pair(tables):
    """Find a static code->name catalog usable for item-code joins."""
    code_aliases = ["ghi tắt", "mã hàng hóa", "mã h.hóa", "mã hàng bán", "mã sản phẩm bán",
                    "mã mặt hàng", "mã hàng", "ma hang", "mahanghoa", "mã sản phẩm",
                    "mã sp", "ma_sp", "mã sku", "sku", "id sp", "mã hh", "mã món", "mã vạch",
                    "mã định danh", "ma dinh danh"]
    name_aliases = [
        "tên sp", "ten sp", "tên hàng", "ten_hang", "ten hang", "tên sản phẩm", "ten san pham",
        "sản phẩm", "san pham", "tên mặt hàng", "ten mat hang", "tên hàng hóa", "ten hang hoa",
        "tên món", "ten mon", "món", "mon", "tên đầy đủ", "tên gọi", "ten goi", "product", "tên"
    ]
    for t in tables:
        kind = classify(t).kind
        if kind != "catalog":
            if t.data_rows > 500 or find_role(t, "date") is not None or find_role(t, "order_id") is not None:
                continue
        ci = ni = None
        for a in code_aliases:
            ac = nq(a).replace(" ", "")
            for c in t.columns:
                hc = nq(c.name).replace(" ", "")
                if "ean" in hc or "barcode" in hc or "lienquan" in hc or "doituong" in hc:
                    continue
                if hc == ac or (len(ac) >= 4 and ac in hc):
                    ci = c.index
                    break
            if ci is not None:
                break

        # 1. Exact match pass for name
        for a in name_aliases:
            ac = nq(a).replace(" ", "")
            for c in t.columns:
                if c.index == ci:
                    continue
                hc = nq(c.name).replace(" ", "")
                if any(bad in hc for bad in ("mota", "loai", "nhom", "thuoctinh", "donvi", "gia", "hinhanh")):
                    continue
                if hc == ac:
                    ni = c.index
                    break
            if ni is not None:
                break

        # 2. Substring match pass for name
        if ni is None:
            for a in name_aliases:
                ac = nq(a).replace(" ", "")
                for c in t.columns:
                    if c.index == ci:
                        continue
                    hc = nq(c.name).replace(" ", "")
                    if any(bad in hc for bad in ("mota", "loai", "nhom", "thuoctinh", "donvi", "gia", "hinhanh")):
                        continue
                    if len(ac) >= 5 and ac in hc:
                        ni = c.index
                        break
                if ni is not None:
                    break

        if ci is not None and ni is not None:
            return {
                "keys": [[t.file, t.sheet]],
                "code": [t.header[ci]],
                "name": [t.header[ni]],
            }
    return None


def _staff_pair(tables):
    code_aliases = ["mã nhân viên", "ma nhan vien", "mã nv", "manv"]
    name_aliases = ["tên nhân viên", "ten nhan vien", "tên thợ", "ten tho", "họ tên", "ho ten", "tên gọi", "ten goi", "tên"]
    for t in tables:
        kind = classify(t).kind
        if kind != "catalog":
            if t.data_rows > 100 or find_role(t, "date") is not None or find_role(t, "order_id") is not None:
                continue
        ci = ni = None
        for c in t.columns:
            hc = nq(c.name).replace(" ", "")
            if ci is None and any(nq(a).replace(" ", "") in hc for a in code_aliases):
                ci = c.index
            if ni is None and not any(bad in hc for bad in ("khach", "nguoimua", "doituong")) and any(nq(a).replace(" ", "") in hc for a in name_aliases):
                ni = c.index
        if ci is not None and ni is not None and t.data_rows >= 2:
            return {"keys": [[t.file, t.sheet]], "code": [t.header[ci]], "name": [t.header[ni]]}
    return None


def _has_within_order_dups(main_tables, cols) -> bool:
    """Detect exact duplicate rows repeating within the same order (with bounded ffill of order_id)."""
    aliases = cols.get("order_id", [])
    if not aliases:
        return False
    norm_a = [nq(a).replace(" ", "") for a in aliases]
    for t in main_tables:
        oi = None
        for a in norm_a:
            for i, h in enumerate(t.header):
                if nq(h).replace(" ", "") == a:
                    oi = i
                    break
            if oi is not None:
                break
        if oi is None:
            for a in norm_a:
                for i, h in enumerate(t.header):
                    if a in nq(h).replace(" ", ""):
                        oi = i
                        break
                if oi is not None:
                    break
        if oi is None:
            continue
        hdr_sig = tuple(str(h).strip() for h in t.header)
        hdr_len = len(hdr_sig)
        cur_oid = ""
        seen = set()
        for raw in t.rows:
            if len(raw) >= hdr_len and tuple(str(x).strip() for x in raw[:hdr_len]) == hdr_sig:
                continue
            ov = str(raw[oi]).strip() if oi < len(raw) and raw[oi] is not None else ""
            if ov:
                cur_oid = ov
            if not cur_oid:
                continue
            key = (cur_oid, tuple(str(x).strip() for x in raw))
            if key in seen:
                return True
            seen.add(key)
    return False


def _split_qty_headers(tables):
    """Separate explicit base-unit qty columns (SL quy đổi/SL cơ bản/SL lẻ) from sold-unit qty columns."""
    base_hs, sold_hs = [], []
    for t in tables:
        for h in t.header:
            nh = _split_camel_fold(h)
            nhc = nh.replace(" ", "")
            if any(p == nh or p == nhc or p in nh for p in QTY_BASE_ALIASES):
                if h not in base_hs:
                    base_hs.append(h)
            elif any(p == nh or p == nhc for p in QTY_SOLD_ALIASES) and not any(
                bad in nh for bad in QTY_SOLD_EXCLUDE
            ):
                if h not in sold_hs:
                    sold_hs.append(h)
    return base_hs, sold_hs


def infer_contract(store: str, tables=None, store_dir=None):
    """Return (contract, meta) or (None, reason)."""
    if tables is None:
        tables = load_tables(store_dir)

    headers = _cluster(tables, "order_header")
    details = _cluster(tables, "order_detail")
    tickets = _cluster(tables, "ticket_log")

    main_group = None
    item_group = None
    grain = None
    def _table_penalty(g):
        name = fold(g["tables"][0].file + " " + g["tables"][0].sheet)
        if re.search(r"\b(khach_hang|khach hang|khach|nhan_vien|nhan vien|san_pham|san pham|bang_gia|bang gia|danh_muc|danh muc|ton_kho|ton kho|nhap_hang|nhap hang|nhaphang|khuyen_mai|khuyen mai|khuyenmai|chi_phi|chi phi|chiphi|bao_cao_ca|bao cao ca|baocaoca|so_no|so no|sono|bao_hanh|bao hanh|baohanh|thu_may_cu|thu may cu|thumaycu|giao_hang|giao hang|giaohang)\b", name):
            return 10.0
        return 0.0

    if headers:
        main_group = max(headers, key=lambda g: (g["conf"] * 0.5 + g["rows"] / 1e6 - _table_penalty(g)))
        if details:
            item_group = max(details, key=lambda g: (g["rows"] - _table_penalty(g) * 1e6))
        grain = "order"
    elif details:
        main_group = max(details, key=lambda g: (g["conf"] * 0.5 + g["rows"] / 1e6 - _table_penalty(g)))
        grain = "line"
    elif tickets:
        main_group = max(tickets, key=lambda g: (g["conf"] * 0.5 + g["rows"] / 1e6 - _table_penalty(g)))
        grain = "row"
    else:
        return None, "NO_SALES_ARCHETYPE"

    if main_group["conf"] < 0.55:
        return None, f"LOW_CONFIDENCE_{main_group['arch'].kind}"

    main_tables = main_group["tables"]
    ref = main_group["arch"]
    cols = {}
    for role in ("order_id", "date", "money", "status", "item", "qty", "staff",
                 "customer", "unit", "note", "time", "shift"):
        hs = _role_headers(main_tables, role)
        if hs:
            cols[role] = hs
    if grain == "order" and "money" not in cols:
        return None, "NO_MONEY_COLUMN"

    contract = {
        "main": [{"keys": [[t.file, t.sheet] for t in main_tables]}],
        "grain": grain,
        "dedup": False,
        "cols": cols,
        "summary_any": ["Tổng ngày", "Cộng ngày", "Tổng cộng"],
    }
    if "order_id" in cols and _has_within_order_dups(main_tables, cols):
        contract["dedup"] = True

    if grain == "order" and item_group:
        icols = {}
        for role in ("order_id", "item", "qty", "money", "unit"):
            hs = _role_headers(item_group["tables"], role)
            if hs:
                icols[role] = hs
        qty_base_hs, qty_sold_hs = _split_qty_headers(item_group["tables"])
        if "order_id" in icols and "item" in icols:
            contract["item_source"] = {
                "keys": [[t.file, t.sheet] for t in item_group["tables"]],
                "order_id": icols["order_id"],
                "item_code": icols["item"],
                "qty": qty_base_hs or qty_sold_hs or icols.get("qty", []),
                "qty_sold": qty_sold_hs or icols.get("qty", []),
                "money": icols.get("money", []),
                "unit": icols.get("unit", []),
            }

    catalog = _catalog_pair(tables)
    staff_catalog = _staff_pair(tables)
    if catalog or staff_catalog:
        contract["catalogs"] = {}
        if catalog:
            contract["catalogs"]["products"] = catalog
        if staff_catalog:
            contract["catalogs"]["staff"] = staff_catalog

    extras = {}
    for t in tables:
        txt = nq(t.file + " " + t.sheet + " " + " ".join(t.header)).replace(" ", "")
        tname = nq(t.file + " " + t.sheet).replace(" ", "")
        if "thumaycu" in txt or ("maycu" in txt and "thu" in txt):
            tmc_col = next((h for h in t.header if "thumaycu" in nq(h).replace(" ", "")), None)
            m = find_role(t, "money")
            m_header = tmc_col if tmc_col else (m.header if m else None)
            d = find_role(t, "date")
            if m_header and d:
                extras["tradein"] = {"keys": [[t.file, t.sheet]],
                                     "date": [d.header], "money": [m_header]}
        if "baohanh" in tname and t.data_rows > 0:
            d = find_role(t, "date")
            if d:
                extras["warranty"] = {"keys": [[t.file, t.sheet]], "date": [d.header]}
    if extras:
        contract["extras"] = extras

    meta = {
        "store": store, "kind": ref.kind, "grain": grain,
        "file": main_tables[0].file, "sheet": main_tables[0].sheet,
        "rows": _family_rows(main_tables), "family": len(main_tables),
        "confidence": round(main_group["conf"], 3),
        "roles": {k: v for k, v in cols.items()},
        "item_family": len(item_group["tables"]) if item_group else 0,
        "item_confidence": round(item_group["conf"], 3) if item_group else 0,
    }
    return contract, meta
