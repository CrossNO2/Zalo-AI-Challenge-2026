"""Schema detection and profiling.

The profiler makes no business assumptions. It records what is in the file
(header, column types, status values, date coverage, duplicate rows) and lets
the audit layer decide which columns are authoritative.
"""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field

from .text import fold, money, nq, pdate

MONEY_HINTS = ("thanh tien", "tong tien", "tong cong", "tong thanh toan", "amount",
               "doanh thu", "tien ban", "tien hang", "gia tri hang", "khach tra",
               "tong phieu", "tien thu", "thu may cu", "giá thu")
MONEY_EXCLUDE = ("don gia", "gia 1", "gia ban", "gia le", "gia nhap", "gia von",
                 "sl", "so luong", "soluong", "chiet khau", "giam", "ck", "no",
                 "da tra", "phi", "ship", "thue", "vat", "tyle", "ti le", "%",
                 "dinh muc", "ton")
DATE_HINTS = ("ngay", "date", "thoi gian", "thoigian", "gio ban", "gioban")
ID_HINTS = ("ma don", "mahoadon", "ma hoa don", "ma bill", "so don", "bill",
            "order", "ma hd", "sohd", "so hd", "ma phieu", "so phieu", "ma hh",
            "ma hang", "sku", "barcode", "ma vach")
STATUS_HINTS = ("trang thai", "tinh trang", "tinhtrang", "xu ly", "xuly",
                "tien do", "tiendo", "status", "ghi chu", "note")
QTY_HINTS = ("so luong", "soluong", "sl", "slg", "so luong san pham", "sl ban", "sl nhap")
ITEM_HINTS = ("ten hang", "ten san pham", "hang hoa", "hàng hóa", "san pham",
              "mat hang", "hàng bán", "ten mat hang", "product", "item")
CUSTOMER_HINTS = ("khach", "customer", "nguoi mua", "doi tac", "đối tác")
STAFF_HINTS = ("nhan vien", "tho", "nguoi ban", "ma nv", "staff")

# Normalize every hint to the same folded alphabet as column names.
MONEY_HINTS = tuple(nq(x).replace(" ", "") for x in MONEY_HINTS)
MONEY_EXCLUDE = tuple(nq(x).replace(" ", "") for x in MONEY_EXCLUDE)
DATE_HINTS = tuple(nq(x).replace(" ", "") for x in DATE_HINTS)
ID_HINTS = tuple(nq(x).replace(" ", "") for x in ID_HINTS)
STATUS_HINTS = tuple(nq(x).replace(" ", "") for x in STATUS_HINTS)
QTY_HINTS = tuple(nq(x).replace(" ", "") for x in QTY_HINTS)
ITEM_HINTS = tuple(nq(x).replace(" ", "") for x in ITEM_HINTS)
CUSTOMER_HINTS = tuple(nq(x).replace(" ", "") for x in CUSTOMER_HINTS)
STAFF_HINTS = tuple(nq(x).replace(" ", "") for x in STAFF_HINTS)

# Vocabulary that almost only appears in column headers of these exports.
HEADER_WORDS = {
    "ngay", "ma", "ten", "so", "luong", "gia", "tien", "thanh", "tong", "trang",
    "thai", "khach", "hang", "san", "pham", "nhan", "vien", "ghi", "chu", "stt",
    "dvt", "don", "vi", "tinh", "giam", "chiet", "khau", "no", "da", "tra",
    "hinh", "thuc", "kenh", "ca", "thoi", "gio", "bill", "order", "amount",
    "sl", "sku", "barcode", "nhap", "xuat", "ton", "lo", "ncc", "nha", "cung",
    "cap", "phi", "ship", "thue", "vat", "diem", "hang", "hoa", "loai", "nhom",
    "thuong", "hieu", "bao", "hanh", "size", "mau", "chat", "lieu", "imei",
    "dieu", "kien", "ghi", "chu", "nguoi", "tao", "sua", "doi", "lai",
}
DATA_PREFIX = re.compile(r"^(ORD|PN|PAY|KH|SP|HD|INV|BILL)[-_]?\d", re.I)


@dataclass
class Column:
    index: int
    name: str
    key: str
    nonempty: int = 0
    distinct: int = 0
    money_ratio: float = 0.0
    date_ratio: float = 0.0
    numeric_ratio: float = 0.0
    sample: list = field(default_factory=list)
    role: str = "text"

    def as_dict(self):
        return {
            "index": self.index, "name": self.name, "key": self.key,
            "nonempty": self.nonempty, "distinct": self.distinct,
            "money_ratio": round(self.money_ratio, 3),
            "date_ratio": round(self.date_ratio, 3),
            "numeric_ratio": round(self.numeric_ratio, 3),
            "role": self.role, "sample": self.sample[:6],
        }


@dataclass
class Table:
    file: str
    sheet: str
    header_index: int
    header: list
    rows: list
    columns: list = field(default_factory=list)
    status_values: dict = field(default_factory=dict)
    summary_rows: int = 0
    exact_dup_rows: int = 0
    data_rows: int = 0

    @property
    def key(self):
        return f"{self.file}::{self.sheet}"

    def col(self, ix):
        return self.columns[ix] if 0 <= ix < len(self.columns) else None

    def by_role(self, role):
        return [c for c in self.columns if c.role == role]

    def as_dict(self, include_columns=True):
        d = {
            "file": self.file, "sheet": self.sheet, "header_index": self.header_index,
            "header": self.header, "data_rows": self.data_rows,
            "summary_rows": self.summary_rows, "exact_dup_rows": self.exact_dup_rows,
            "status_values": self.status_values,
        }
        if include_columns:
            d["columns"] = [c.as_dict() for c in self.columns]
        return d


def sheet_year(sheet: str):
    m = re.search(r"T\s*(\d{1,2})\s*[-_/]\s*(\d{4})", sheet or "", re.I)
    if m:
        return int(m.group(2))
    m = re.search(r"(\d{4})", sheet or "")
    return int(m.group(1)) if m else None


def _is_numberish(s: str):
    return bool(re.fullmatch(r"-?[\d.,]+%?", str(s).strip()))


def _label_score(cells: list[str]) -> float:
    """How much a row reads like column labels rather than data."""
    if not cells:
        return 0.0
    known = 0
    for c in cells:
        words = set(nq(c).split())
        if words & HEADER_WORDS:
            known += 1
    short = sum(1 for c in cells if len(c) <= 28)
    dataish = sum(1 for c in cells if DATA_PREFIX.match(c.strip()))
    dates = sum(1 for c in cells if pdate(c))
    numeric = sum(1 for c in cells if money(c) is not None)
    return (known / len(cells)) * 5 + (short / len(cells)) * 2 \
        - (dataish / len(cells)) * 4 - (dates / len(cells)) * 3 \
        - (numeric / len(cells)) * 2


def detect_header(rows: list, max_scan: int = 18) -> int:
    """Pick the most header-like row in the first rows.

    Report exports often carry 1-3 title rows (merged group labels, date range)
    before the real header. Scored on header vocabulary, cell brevity, width
    alignment with following data, and absence of data-row fingerprints.
    """
    if not rows:
        return 0
    widths = [sum(1 for c in r if str(c).strip()) for r in rows[:max_scan + 5]]
    typical_width = max(widths) if widths else 0
    candidates = []
    for i, row in enumerate(rows[:max_scan]):
        cells = [str(c).strip() for c in row]
        filled = [c for c in cells if c]
        if len(filled) < 3:
            continue
        if typical_width and len(filled) < 0.55 * typical_width:
            continue
        following = [r for r in rows[i + 1:i + 5] if any(str(c).strip() for c in r)]
        if not following:
            continue
        align = 0.0
        for r in following:
            hit = sum(1 for j in range(len(cells)) if j < len(r) and str(r[j]).strip())
            align += hit / max(1, len(filled))
        align /= len(following)
        uniq = len(set(nq(c) for c in filled)) / len(filled)
        score = _label_score(filled) + align * 1.5 + uniq * 0.5
        candidates.append((score, -i, i))
    if not candidates:
        return 0
    return max(candidates)[2]


def _role_for(name: str, stats: dict) -> str:
    k = nq(name).replace(" ", "")
    if any(h in k for h in DATE_HINTS) and stats["date_ratio"] >= 0.4:
        return "date"
    if any(h in k for h in STATUS_HINTS):
        return "status"
    if any(h in k for h in ID_HINTS):
        return "id"
    if any(h in k for h in QTY_HINTS) and stats["numeric_ratio"] >= 0.5:
        return "qty"
    if any(h in k for h in CUSTOMER_HINTS):
        return "customer"
    if any(h in k for h in STAFF_HINTS):
        return "staff"
    if any(h in k for h in ITEM_HINTS):
        return "item"
    moneyish = any(h in k for h in MONEY_HINTS) or "tien" in k
    excluded = any(h in k for h in MONEY_EXCLUDE)
    if moneyish and not excluded and stats["money_ratio"] >= 0.5:
        return "money"
    if stats["money_ratio"] >= 0.8 and stats["numeric_ratio"] >= 0.8 and "ngay" not in k:
        return "money"
    if stats["numeric_ratio"] >= 0.8:
        return "number"
    return "text"


def profile_table(file: str, sheet: str, rows: list, header_index: int | None = None) -> Table | None:
    if not rows or len(rows) < 2:
        return None
    hi = detect_header(rows) if header_index is None else header_index
    header = [str(c).strip() for c in rows[hi]]
    width = len(header)
    data = []
    for r in rows[hi + 1:]:
        if not any(str(c).strip() for c in r):
            continue
        data.append([(str(r[i]).strip() if i < len(r) else "") for i in range(width)])
    if not data:
        return None

    year = sheet_year(sheet)
    cols = []
    for i, name in enumerate(header):
        vals = [r[i] for r in data if r[i] != ""]
        if not vals:
            cols.append(Column(i, name, nq(name)))
            continue
        money_ok = sum(1 for v in vals if money(v) is not None)
        date_ok = sum(1 for v in vals if pdate(v, default_year=year))
        num_ok = sum(1 for v in vals if re.fullmatch(r"-?\d+(?:[.,]\d+)?", v))
        stats = {
            "money_ratio": money_ok / len(vals),
            "date_ratio": date_ok / len(vals),
            "numeric_ratio": (money_ok + num_ok) / max(1, len(vals)),
        }
        col = Column(i, name, nq(name), nonempty=len(vals),
                     distinct=len(set(vals)), sample=list(dict.fromkeys(vals))[:5], **stats)
        col.role = _role_for(name, stats)
        cols.append(col)

    status_values = {}
    for c in cols:
        if c.role == "status" or any(k in c.key for k in ("trangthai", "tinhtrang", "xuly", "tiendo")):
            status_values[c.name] = [v for v, _ in Counter(r[c.index] for r in data if r[c.index]).most_common(20)]

    summary = 0
    id_cols = [c.index for c in cols if c.role == "id"]
    for r in data:
        f = fold(" ".join(r))[:80]
        if re.match(r"^(tong|cong|tong cong|tong ngay|cong ngay)\b", f):
            summary += 1
        elif id_cols and any(re.match(r"^(tong|cong)\b", fold(r[i])) for i in id_cols if r[i]):
            summary += 1

    dup = 0
    seen = set()
    for r in data:
        t = tuple(r)
        if t in seen:
            dup += 1
        else:
            seen.add(t)

    return Table(file=file, sheet=sheet, header_index=hi, header=header, rows=data,
                 columns=cols, status_values=status_values, summary_rows=summary,
                 exact_dup_rows=dup, data_rows=len(data))


def profile_store(store_dir, store_id):
    from .io import load_files
    tables = []
    errors = []
    for file, sheet, rows, err in load_files(store_dir):
        if err:
            errors.append({"file": file, "error": err})
            continue
        t = profile_table(file, sheet, rows)
        if t:
            tables.append(t)
    return {"store": store_id, "tables": tables, "errors": errors}
