"""Deterministic Vietnamese text, money and date parsing.

No ML. Every parser is allowed to return None; callers must treat None as
"unknown", never as zero.
"""
from __future__ import annotations

import datetime as _dt
import re
import unicodedata

EXCEL_EPOCH = _dt.date(1899, 12, 30)

_ABBR = [
    (r"\bdc\b", "duoc"), (r"\bdthu\b", "doanh thu"), (r"\bbnhiu\b", "bao nhieu"),
    (r"\bbnhieu\b", "bao nhieu"), (r"\bbn\b", "bao nhieu"), (r"\bhqua\b", "hom qua"),
    (r"\bhnay\b", "hom nay"), (r"\bbnay\b", "hom nay"), (r"\btrc\b", "truoc"),
    (r"\bko\b", "khong"), (r"\bbans\b", "ban"),
    (r"\btotal\b(?=\s+(?:bao\s*nhi|bn|bnhiu|may|maays|doanh|dthu|revenue|don|order|orders|so\s+don|so\s+luong|tien|cong)\b)", "tong"),
    (r"\brevenue\b", "doanh thu"), (r"\bnhiu\b", "nhieu"), (r"\bnhìu\b", "nhieu"),
    (r"\bnhieeuf\b", "nhieu"), (r"\bmaays\b", "may"),
    (r"\bwa\b", "qua"), (r"\bwan\b", "quan"), (r"\bqan\b", "quan"),
    (r"\bnawm\b", "nam"), (r"\bquys\b", "quy"), (r"\bthangs\b", "thang"),
    (r"\bth\s+(?=truoc|nay|roi|lien)", "thang "),
    (r"\btrowr\b", "tro"), (r"\bleen\b", "len"), (r"\btawng\b", "tang"),
    (r"\bgiamr\b", "giam"), (r"\bbij\b", "bi"), (r"\bhangf\b", "hang"),
    (r"\bcuar\b", "cua"), (r"\bmooix\b", "moi"), (r"\bquaan\b", "quan"),
    (r"\btoonf\b", "ton"), (r"\bddown\b", "don"), (r"\bsoos\b", "so"),
    (r"\bcoongj\b", "cong"), (r"\btoongr\b", "tong"), (r"\bchieems\b", "chiem"),
    (r"\bnhaats\b", "nhat"), (r"\bdduwowcj\b", "duoc"), (r"\blaf\b", "la"),
    (r"\btooi\b", "toi"), (r"\bheets\b", "het"), (r"\btinhs\b", "tinh"),
    (r"\bnhoms\b", "nhom"), (r"\btieenf\b", "tien"), (r"\btieeng\b", "tien"), (r"\btieng\b", "tien"), (r"\bnowj\b", "no"),
    (r"\bchiuj\b", "chiu"), (r"\bddieenj\b", "dien"), (r"\bthoaij\b", "thoai"),
    (r"\bdh\b", "don hang"), (r"\btrawm\b", "tram"), (r"\bphaanf\b", "phan"),
    (r"\bkhachs\b", "khach"), (r"\bthuoocj\b", "thuoc"), (r"\bhown\b", "hon"),
    (r"\bcungf\b", "cung"), (r"\bnhieeu\b", "nhieu"), (r"\bsangs\b", "sang"),
    (r"\bnayf\b", "nay"), (r"\bvs\b", "voi"), (r"\btuan trc\b", "tuan truoc"),
    (r"\bmays\b", "may"), (r"\bmi\s+(?=don\b|bill\b|ly\b|phieu\b|khach\b|nguoi\b|lan\b)", "may "),
    (r"\bso doi\b", "so voi"), (r"\btir\b", "ti"), (r"\bhuyr\b", "huy"),
    (r"\bhoom\b", "hom"), (r"\bgaanf\b", "gan"), (r"\bngayf\b", "ngay"),
    (r"\bcuwar\b", "cua"), (r"\bnhaf\b", "nha"), (r"\bmawtj\b", "mat"),
    (r"\bnượt\b|\bnuot\b", "luot"), (r"\bhue hong\b", "hoa hong"),
    (r"\bxo voi\b", "so voi"), (r"\bhsd\b", "han su dung"),
    (r"\bbih\b", "binh"), (r"\btrar\b", "tra"), (r"\bbowts\b", "bot"),
    (r"\bnhug\b", "nhung"), (r"\btih\b", "tinh"), (r"\bngui\b", "nguoi"),
    (r"\bnhut\b", "nhat"), (r"\bmik\b", "minh"), (r"\bkon\b", "con"),
    (r"\bjum\b", "gium"), (r"\bbit\b", "biet"), (r"\bten\b(?=\s+ha\b)", "tien"),
    (r"\bdong\b(?=\s+tien\s+hang)", "don"), (r"\bcaonhat\b", "cao nhat"),
    (r"\bnhaapj\b", "nhap"), (r"\blaaij\b", "lai"), (r"\bees\b", "e"),
    (r"\bxuaats\b", "xuat"), (r"\bddos\b", "do"), (r"\bits\b", "it"),
    (r"\bhok\b", "khong"), (r"\bvaayj\b", "vay"), (r"\bnaof\b", "nao"),
    (r"\bgias\b", "gia"), (r"\bmoois\b", "moi"), (r"\bmoix\b", "moi"),
    (r"\bnhaan\b", "nhan"), (r"\bnhan dien\b", "nhan vien"),
    (r"\bxau khi\b", "sau khi"), (r"\bbang duot\b", "ban duoc"),
    (r"\broa\b", "ra"), (r"\bnhta\b", "nhat"), (r"\bchec\b", "check"),
    (r"\bvau cho\b", "voucher"), (r"\bdoanhthu\b", "doanh thu"),
    (r"\bhagn\b", "hang"), (r"\blaix\b", "lai"), (r"\bduco\b", "duoc"),
    (r"\bnheiu\b", "nhieu"), (r"\bbna\b", "ban"), (r"\blenn\b", "len"),
    (r"\brua\b", "vay"), (r"\bxua\b(?=\s+(?:xe|dien|may|binh|lop|ruot))", "sua"),
    (r"\b(tho|xe|dong xe|dong may|mat hang|san pham|sp|mon|ngay|thang|quy|nam|hang|kenh|bua|lan|loai|nhom|khach|hang hoa)\s+mo\b", r"\1 nao"),
    (r"\b(hang|mat hang|san pham|sp|mon|cai|thu)\s+chi\b", r"\1 gi"),
    (r"\bla\s+chi\b", "la gi"),
]


_PRE_TEENCODE = [
    (r"\bkó\b", "có"), (r"\bkòn\b", "còn"), (r"\bkủa\b", "của"),
    (r"\btíh\b", "tính"), (r"\bnhứt\b", "nhất"), (r"\bmí\b", "mấy"),
    (r"\bngừi\b", "người"), (r"\bjùm\b", "giùm"), (r"\bbít\b", "biết"),
    (r"\bđơng\b", "đơn"), (r"\btền\b", "tiền"), (r"\btiềng\b", "tiền"), (r"\bnhìu\b", "nhiều"),
    (r"\bbáng\s+đượt\b", "bán được"), (r"\bcháo\s+ngao\b", "cháo nghêu"),
    (r"\bdào\b(?=\s+(?:nữa|làm|sáng|chiều|tối))", "vào"),
    (r"\bđag\b", "đang"), (r"\bnhưg\b", "nhưng"), (r"\bcko\b", "cho"),
    (r"\bzậy\b", "vậy"), (r"\bbìn quân\b", "bình quân"),
    (r"\bgiãm\b|\bdảm\b", "giảm"), (r"\bgồi\b|\bgòi\b", "rồi"),
    (r"\bxửa\b|\bxữa\b", "sửa"), (r"\brứa\b", "vậy"),
    (r"\bchéc\b", "check"), (r"\bvâu\s+chơ\b", "voucher"),
    (r"\btháng\s+mười\s+hai\b", "tháng 12"), (r"\btháng\s+mười\s+một\b", "tháng 11"),
    (r"\btháng\s+mười\b", "tháng 10"), (r"\btháng\s+chín\b", "tháng 9"),
    (r"\btháng\s+tám\b", "tháng 8"), (r"\btháng\s+bảy\b", "tháng 7"),
    (r"\btháng\s+sáu\b", "tháng 6"),
    (r"\btháng\s+năm\b(?!\s*(?:nay|ngoái|trước|rồi|sau))", "tháng 5"),
    (r"\btháng\s+(?:tư|bốn)\b", "tháng 4"), (r"\btháng\s+ba\b", "tháng 3"),
    (r"\btháng\s+hai\b", "tháng 2"), (r"\btháng\s+một\b", "tháng 1"),
]


def fold(s) -> str:
    """Lowercase, strip Vietnamese diacritics, punctuation -> spaces."""
    s = str(s or "").lower().replace("\u0111", "d").replace("\u0110", "d")
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^\w\s/%.,:+-]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def nq(s) -> str:
    """Normalized question text (teencode + folded + common abbreviations expanded)."""
    pre = str(s or "").lower()
    for pat, rep in _PRE_TEENCODE:
        pre = re.sub(pat, rep, pre)
    f = fold(pre)
    for pat, rep in _ABBR:
        f = re.sub(pat, rep, f)
    return re.sub(r"\s+", " ", f).strip()


def _clean_num(s: str) -> str:
    return s.strip().replace(" ", "").replace("\u00a0", "")


def money(v):
    """Parse a Vietnamese money cell to float VND. Returns None if ambiguous."""
    if v is None:
        return None
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        try:
            f = float(v)
        except (TypeError, ValueError):
            return None
        if f != f:
            return None
        return f
    s = str(v).strip().lower()
    if not s:
        return None
    s = re.sub(r"(?:vnd|vnđ|đồng|dong|đ|d)$", "", s)
    s = re.sub(r"\s*(?:triệu|trieu|củ|cu)\s*$", "tr", s)
    s = re.sub(r"\s*(?:nghìn|nghin|ngàn|ngan)\s*$", "k", s)
    s = _clean_num(s)
    s = s.replace("(", "-").replace(")", "")
    if not s or s in {"-", ".", ","}:
        return None
    neg = s.startswith("-")
    s = s.lstrip("+-")

    # 1tr460 / 61tr980 / 3tr / 3,1tr / 1,05tr
    m = re.fullmatch(r"(\d+(?:[.,]\d+)?)tr(\d{1,3})?", s)
    if m:
        head, tail = m.group(1), m.group(2)
        if "," in head:
            whole, frac = head.split(",", 1)
            val = float(whole) * 1_000_000 + float("0." + frac) * 1_000_000
        elif "." in head and len(head.split(".")[-1]) <= 2:
            whole, frac = head.split(".", 1)
            val = float(whole) * 1_000_000 + float("0." + frac) * 1_000_000
        else:
            val = float(head) * 1_000_000
        if tail:
            val += int(tail.ljust(3, "0")) * 1_000
        return -val if neg else val

    # 50000k / 25k / 1.5k
    m = re.fullmatch(r"(\d+(?:[.,]\d+)?)k", s)
    if m:
        val = float(m.group(1).replace(",", ".")) * 1_000
        return -val if neg else val

    # Separators: decide decimal vs thousands from the group structure.
    if "." in s and "," in s:
        last = max(s.rfind("."), s.rfind(","))
        whole = s[:last].replace(".", "").replace(",", "")
        frac = s[last + 1:]
        if whole.isdigit() and frac.isdigit():
            val = float(whole + "." + frac)
            return -val if neg else val
    if "." in s or "," in s:
        sep = "." if "." in s else ","
        parts = s.split(sep)
        if all(p.isdigit() for p in parts):
            if len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3):
                if all(len(p) == 3 for p in parts[1:]):
                    val = float("".join(parts))
                    return -val if neg else val
            if len(parts) == 2:
                val = float(parts[0] + "." + parts[1])
                return -val if neg else val
    if re.fullmatch(r"\d+", s):
        val = float(s)
        return -val if neg else val
    return None


def _date(y, m, d):
    try:
        return _dt.date(int(y), int(m), int(d))
    except (TypeError, ValueError):
        return None


def pdate(v, default_year: int | None = None):
    """Parse a date cell. Excel serials use the 1899-12-30 epoch."""
    if v is None:
        return None
    if isinstance(v, _dt.datetime):
        return v.date()
    if isinstance(v, _dt.date):
        return v
    s = str(v).strip()
    if not s:
        return None

    # ISO datetime / date
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})(?:[ T].*)?$", s)
    if m:
        return _date(m.group(1), m.group(2), m.group(3))

    # Excel serial, possibly with a time fraction
    if re.fullmatch(r"\d{4,6}(\.\d+)?", s):
        serial = float(s)
        # Plausible Excel serial range: 2000-01-01 .. 2100-01-01
        if 36526 <= serial <= 73051:
            return EXCEL_EPOCH + _dt.timedelta(days=int(serial))

    # dd/mm/yyyy or d/m/yy or d-m-yyyy
    m = re.fullmatch(r"(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{2,4})", s)
    if m:
        d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if y < 100:
            y += 2000
        return _date(y, mo, d)

    # yyyy/mm/dd
    m = re.fullmatch(r"(\d{4})[/\-.](\d{1,2})[/\-.](\d{1,2})", s)
    if m:
        return _date(m.group(1), m.group(2), m.group(3))

    # "1 thg 3 2025", "01 tháng 03 năm 2025"
    f = fold(s)
    m = re.fullmatch(r"(\d{1,2})\s*(?:thg|thang)\s*(\d{1,2})(?:\s*nam)?\s*(\d{4})", f)
    if m:
        return _date(m.group(3), m.group(2), m.group(1))

    # day/month without a year: "1/3", "01-03"
    m = re.fullmatch(r"(\d{1,2})[/\-](\d{1,2})", s)
    if m and default_year:
        return _date(default_year, m.group(2), m.group(1))
    return None


def month_bounds(y: int, m: int):
    start = _dt.date(y, m, 1)
    end = _dt.date(y + (m == 12), (m % 12) + 1, 1) - _dt.timedelta(days=1)
    return start, end


def quarter_bounds(y: int, q: int):
    start = _dt.date(y, 3 * (q - 1) + 1, 1)
    end = month_bounds(y, 3 * q)[1]
    return start, end


def clip_period(start, end, asof):
    if start is None or end is None:
        return None
    if start > asof:
        return None
    return start, min(end, asof)


TET_RANGES = {
    2024: (_dt.date(2024, 2, 2), _dt.date(2024, 2, 19)),
    2025: (_dt.date(2025, 1, 22), _dt.date(2025, 2, 7)),
    2026: (_dt.date(2026, 2, 10), _dt.date(2026, 2, 26)),
    2027: (_dt.date(2027, 1, 30), _dt.date(2027, 2, 15)),
}

TRUOC_TET_RANGES = {
    2024: (_dt.date(2024, 1, 15), _dt.date(2024, 2, 1)),
    2025: (_dt.date(2025, 1, 5), _dt.date(2025, 1, 21)),
    2026: (_dt.date(2026, 1, 24), _dt.date(2026, 2, 9)),
    2027: (_dt.date(2027, 1, 13), _dt.date(2027, 1, 29)),
}


def load_calendar_tet_ranges(cal_path) -> int:
    """Augment TET_RANGES and TRUOC_TET_RANGES from calendar.csv for unseen years."""
    import csv
    from pathlib import Path
    p = Path(cal_path)
    if not p.exists():
        return 0
    tet_starts, tet_ends = {}, {}
    pre_starts, pre_ends = {}, {}
    try:
        with open(p, "r", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                d_str = (row.get("date") or "").strip()
                lm = (row.get("lunar_month") or "").strip()
                ld = (row.get("lunar_day") or "").strip()
                ly = (row.get("lunar_year") or "").strip()
                if not (d_str and lm.isdigit() and ld.isdigit() and ly.isdigit()):
                    continue
                d_val = _dt.date.fromisoformat(d_str)
                m_i, day_i, y_i = int(lm), int(ld), int(ly)
                if m_i == 12 and day_i == 23:
                    tet_starts[y_i + 1] = d_val
                elif m_i == 1 and day_i == 10:
                    tet_ends[y_i] = d_val
                elif m_i == 12 and day_i == 5:
                    pre_starts[y_i + 1] = d_val
                elif m_i == 12 and day_i == 22:
                    pre_ends[y_i + 1] = d_val
    except Exception:
        return 0
    added = 0
    for y in sorted(set(tet_starts) & set(tet_ends)):
        if y not in TET_RANGES and tet_starts[y] <= tet_ends[y]:
            TET_RANGES[y] = (tet_starts[y], tet_ends[y])
            added += 1
    for y in sorted(set(pre_starts) & set(pre_ends)):
        if y not in TRUOC_TET_RANGES and pre_starts[y] <= pre_ends[y]:
            TRUOC_TET_RANGES[y] = (pre_starts[y], pre_ends[y])
    return added


def _resolve_tet_year(f: str, asof: _dt.date) -> int:
    m = re.search(r"tet\s*(?:nguyen dan|nam|am lich|lich am)?\s*(202\d)\b", f)
    if m:
        return int(m.group(1))
    m2 = re.search(r"\b(202\d)\b", f)
    if m2:
        return int(m2.group(1))
    # Default to most recent Tet whose start is on or before asof
    for y in sorted(TET_RANGES.keys(), reverse=True):
        if TET_RANGES[y][0] <= asof:
            return y
    return asof.year


def prev_period_bounds(start: _dt.date, end: _dt.date, label: str, fq: str = ""):
    """Compute the immediately preceding or prior-year equivalent period."""
    if label == "TET":
        tet_y = next((yr for yr, (s, _) in TET_RANGES.items() if s.year == start.year), start.year)
        if re.search(r"\btruoc tet\b", fq):
            if tet_y in TRUOC_TET_RANGES:
                return TRUOC_TET_RANGES[tet_y][0], TRUOC_TET_RANGES[tet_y][1], "TRUOC_TET"
            span = (end - start).days + 1
            return start - _dt.timedelta(days=span), start - _dt.timedelta(days=1), "TRUOC_TET"
        if (tet_y - 1) in TET_RANGES:
            return TET_RANGES[tet_y - 1][0], TET_RANGES[tet_y - 1][1], "TET"
        return None
    if re.search(r"cung ky nam truoc|cung thang nam truoc|cung quy nam truoc|nam ngoai|cung ky nam roi|cung thang nam roi|cung quy nam roi|\bnam roi\b", fq):
        try:
            return start.replace(year=start.year - 1), end.replace(year=end.year - 1), label
        except ValueError:
            return start.replace(year=start.year - 1, day=28), end.replace(year=end.year - 1, day=28), label
    if label in ("MONTH", "THIS_MONTH"):
        first = start.replace(day=1)
        prev_end = first - _dt.timedelta(days=1)
        prev_start = prev_end.replace(day=1)
        if label == "THIS_MONTH" or re.search(r"cung ky thang truoc|cung ky thang roi|thang nay|tu dau thang", fq):
            span = (end - first).days
            return prev_start, min(prev_start + _dt.timedelta(days=span), prev_end), "MONTH"
        return prev_start, prev_end, "MONTH"
    if label in ("QUARTER", "THIS_QUARTER"):
        q_start = _dt.date(start.year, 3 * ((start.month - 1) // 3) + 1, 1)
        prev_end = q_start - _dt.timedelta(days=1)
        prev_start = _dt.date(prev_end.year, 3 * ((prev_end.month - 1) // 3) + 1, 1)
        return prev_start, prev_end, "QUARTER"
    if label == "YEAR":
        return _dt.date(start.year - 1, 1, 1), _dt.date(start.year - 1, 12, 31), "YEAR"
    if label in ("DAY", "YESTERDAY", "TODAY"):
        d = start - _dt.timedelta(days=1)
        return d, d, "DAY"
    if label in ("THIS_WEEK", "LAST_WEEK"):
        return start - _dt.timedelta(days=7), start - _dt.timedelta(days=1), label
    return None


def _parse_period_core(f: str, asof: _dt.date):
    # 1. Explicit date range: "tu 1/1/2026 den het hom nay" or "tu 01/03/2026 den 15/03/2026"
    m = re.search(
        r"\btu\s+(?:ngay\s+)?(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?\s+(?:den|toi)\s+(?:het\s+)?(?:ngay\s+)?"
        r"(?:(hom nay|bua nay)|(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?)",
        f,
    )
    if m:
        d1_d, d1_m, d1_y = int(m.group(1)), int(m.group(2)), m.group(3)
        if m.group(4):
            y1 = int(d1_y) if d1_y else asof.year
            if y1 < 100:
                y1 += 2000
            s = _date(y1, d1_m, d1_d)
            if s:
                lbl = "YTD" if (d1_d == 1 and d1_m == 1) else "RANGE"
                return s, asof, lbl
        else:
            d2_d, d2_m, d2_y = int(m.group(5)), int(m.group(6)), m.group(7)
            y2 = int(d2_y) if d2_y else asof.year
            if y2 < 100:
                y2 += 2000
            y1 = int(d1_y) if d1_y else y2
            if y1 < 100:
                y1 += 2000
            s, e = _date(y1, d1_m, d1_d), _date(y2, d2_m, d2_d)
            c = clip_period(s, e, asof)
            if c:
                return c[0], c[1], "RANGE"

    # 1b. Explicit month range: "(tu )thang 9/2025 den het th11/2025" or "(tu )09/2025 den 11/2025"
    m_mr = re.search(
        r"(?:\btu\s+)?(?:thang|th|\bt)\s*(\d{1,2})\s*[/\-]\s*(\d{2,4})\s+(?:den|toi)\s+(?:het\s+)?(?:thang|th|\bt)?\s*(\d{1,2})\s*[/\-]\s*(\d{2,4})"
        r"|\btu\s+(\d{1,2})\s*[/\-]\s*(\d{2,4})\s+(?:den|toi)\s+(?:het\s+)?(\d{1,2})\s*[/\-]\s*(\d{2,4})",
        f,
    )
    if m_mr:
        g = m_mr.groups()
        m1, y1s, m2, y2s = (g[0], g[1], g[2], g[3]) if g[0] else (g[4], g[5], g[6], g[7])
        mi1, y1 = int(m1), int(y1s)
        mi2, y2 = int(m2), int(y2s)
        if y1 < 100:
            y1 += 2000
        if y2 < 100:
            y2 += 2000
        if 1 <= mi1 <= 12 and 1 <= mi2 <= 12 and 2020 <= y1 <= 2035 and 2020 <= y2 <= 2035:
            s = month_bounds(y1, mi1)[0]
            e = month_bounds(y2, mi2)[1]
            c = clip_period(s, e, asof)
            if c:
                return c[0], c[1], "RANGE"

    # 2. Explicit "N ngay gan nhat"
    m = re.search(r"(\d+)\s*ngay\s*(?:gan nhat|gan day|truoc|qua khu|qua)", f)
    if m:
        n = max(1, int(m.group(1)))
        return asof - _dt.timedelta(days=n - 1), asof, f"LAST_{n}D"

    # 3. Explicit day-month-year
    m = re.search(r"(?<![\d/])(\d{1,2})/(\d{1,2})/(\d{4})(?![\d/])", f)
    if m:
        d = _date(m.group(3), m.group(2), m.group(1))
        return (d, d, "DAY") if d else None

    # 4. Quarter: "quy 2/2025", "quy 2 nam 2025", "quy 2/25", or shorthand "q1/2026", "q2-2025"
    m = re.search(r"quy\s*([1-4])\s*(?:/|nam)?\s*(\d{2,4})", f)
    if not m:
        m = re.search(r"(?<![a-z0-9])q\s*([1-4])\s*(?:/|-|nam)\s*(\d{2,4})\b", f)
    if m:
        q, y = int(m.group(1)), int(m.group(2))
        if y < 100:
            y += 2000
        c = clip_period(*quarter_bounds(y, q), asof)
        return (c[0], c[1], "QUARTER") if c else None

    # 5. Month with explicit year: "thang 11/2025", "th11/2025", "T4/2026", "5-2026"
    m = re.search(r"(?:thang|th|\bt)\s*(\d{1,2})\s*(?:/|-|nam)\s*(\d{4})", f)
    if not m:
        m = re.search(r"(?<![\d/])(\d{1,2})/(\d{4})(?![\d/])", f)
    if not m:
        m = re.search(r"(?<![\d-])(\d{1,2})-(\d{4})(?![\d-])", f)
    if m:
        mo, y = int(m.group(1)), int(m.group(2))
        if not 1 <= mo <= 12:
            return None
        s, e = month_bounds(y, mo)
        c = clip_period(s, e, asof)
        return (c[0], c[1], "MONTH") if c else None

    # 6. Year only: "nam 2025"
    m = re.search(r"\bnam\s*(\d{4})\b", f)
    if m:
        y = int(m.group(1))
        c = clip_period(_dt.date(y, 1, 1), _dt.date(y, 12, 31), asof)
        return (c[0], c[1], "YEAR") if c else None

    # 7. Month with a 2-digit year, e.g. "8/25", "th 1/26", "T3/26"
    m = re.search(r"(?:thang|th|\bt)?\s*(\d{1,2})\s*/\s*(\d{2})(?![\d/])", f)
    if m and 1 <= int(m.group(1)) <= 12 and 23 <= int(m.group(2)) <= 39:
        mo, y = int(m.group(1)), 2000 + int(m.group(2))
        s, e = month_bounds(y, mo)
        c = clip_period(s, e, asof)
        return (c[0], c[1], "MONTH") if c else None

    # 8. Month without year: "thang 3"
    m = re.search(r"(?:thang|th)\s*(\d{1,2})(?![\d/])", f)
    if m:
        mo = int(m.group(1))
        if not 1 <= mo <= 12:
            return None
        y = asof.year
        s, e = month_bounds(y, mo)
        if s > asof:
            y -= 1
            s, e = month_bounds(y, mo)
        c = clip_period(s, e, asof)
        return (c[0], c[1], "MONTH") if c else None

    # 8b. Lunar New Year ("dip Tet", "Tet Y", "truoc Tet") from calendar.csv
    if re.search(r"\btruoc tet\b", f):
        y = _resolve_tet_year(f, asof)
        if y in TRUOC_TET_RANGES:
            s, e = TRUOC_TET_RANGES[y]
            c = clip_period(s, e, asof)
            return (c[0], c[1], "TRUOC_TET") if c else None
    if re.search(r"\b(dip tet|mua tet|tet nguyen dan|tet nam|tet 202\d|\btet\b)\b", f) and not re.search(r"tet duong", f):
        y = _resolve_tet_year(f, asof)
        if y in TET_RANGES:
            s, e = TET_RANGES[y]
            c = clip_period(s, e, asof)
            return (c[0], c[1], "TET") if c else None

    # 9. Relative multi-day periods (MUST win over bare "hom nay" in "tu dau thang nay den hom nay")
    if re.search(r"tu dau nam|dau nam|\bnam nay\b|\bnam ni\b|dau nam toi chu|dau nam toi nay|tu dau nam toi chu|tu dau nam toi nay", f):
        return _dt.date(asof.year, 1, 1), asof, "YTD"
    if re.search(
        r"tu dau thang|dau thang nay|thang nay|thang hien tai|thang ni|dau thang toi chu|dau thang toi nay|tu dau thang toi chu|tu dau thang toi nay"
        r"|\btu\s*(?:ngay\s*)?(?:mung|mong)\s*1\b(?!\s*(?:thang|th|\bt\s*\d|/|-))"
        r"|\btu\s+ngay\s+1\b(?!\s*(?:thang|th|\bt\s*\d|/|-))",
        f,
    ):
        return asof.replace(day=1), asof, "THIS_MONTH"
    if re.search(r"tu dau quy|dau quy nay|quy nay|quy hien tai", f):
        q = (asof.month - 1) // 3 + 1
        c = clip_period(*quarter_bounds(asof.year, q), asof)
        return (c[0], c[1], "THIS_QUARTER") if c else None
    if re.search(r"tu dau tuan|dau tuan nay|tuan nay|tuan hien tai|tuan ni|dau tuan toi chu|dau tuan toi nay|tu dau tuan toi chu|tu dau tuan toi nay", f):
        start = asof - _dt.timedelta(days=asof.weekday())
        return start, asof, "THIS_WEEK"
    if re.search(r"tuan truoc|tuan roi|tuan vua roi|tuan qua|tuan vua qua", f):
        this_mon = asof - _dt.timedelta(days=asof.weekday())
        return this_mon - _dt.timedelta(days=7), this_mon - _dt.timedelta(days=1), "LAST_WEEK"
    if re.search(r"(?<!cung ky )(?:thang truoc|thang roi|thang vua roi|thang lien truoc|thang ngoai)", f):
        prev_end = asof.replace(day=1) - _dt.timedelta(days=1)
        return prev_end.replace(day=1), prev_end, "MONTH"
    if re.search(r"(?<!cung ky )(?:quy truoc|quy roi|quy vua roi|quy lien truoc|quy ngoai)", f):
        q = (asof.month - 1) // 3 + 1
        if q == 1:
            s, e = quarter_bounds(asof.year - 1, 4)
        else:
            s, e = quarter_bounds(asof.year, q - 1)
        return s, e, "QUARTER"
    if re.search(r"(?<!cung ky )(?:nam ngoai|nam truoc|nam roi)", f):
        y = asof.year - 1
        return _dt.date(y, 1, 1), _dt.date(y, 12, 31), "YEAR"

    # 10. Single-day relative
    if re.search(r"\bhom nay\b|\bbua nay\b|\bhnay\b|\brieng hom nay\b|\bhom ni\b|\bbua ni\b|\bngay ni\b|\bngay nay\b", f):
        return asof, asof, "TODAY"
    if re.search(r"\bhom qua\b|\bbua qua\b|\bhqua\b|\bngay hom qua\b|\bhoom qua\b", f):
        d = asof - _dt.timedelta(days=1)
        return d, d, "YESTERDAY"

    return None


def parse_period(question: str, asof: _dt.date):
    """Return (start, end, label) for the primary period named in a question."""
    f = nq(question)
    # When a question compares two periods with "so voi", parse the primary period first
    if "so voi" in f:
        if f.startswith("so voi"):
            parts = re.split(r"[,;]|\bthi\b", f, maxsplit=1)
            if len(parts) == 2:
                p = _parse_period_core(parts[1], asof)
                if p is not None:
                    return p
        else:
            main_clause = f.split("so voi", 1)[0]
            p = _parse_period_core(main_clause, asof)
            if p is not None:
                return p
    return _parse_period_core(f, asof)


_EXPLICIT_PER_RE = re.compile(
    r"(?:thang|th|t)\s*\d|quy\s*\d|(?<![a-z0-9])q\s*[1-4]\s*(?:/|-|nam)\s*\d{2,4}\b|nam\s*\d{4}|\d{1,2}[-/]\d{2,4}|\btet\s*\d{4}"
)


def parse_two_periods(question: str, asof: _dt.date):
    """Return ((s1, e1, l1), (s2, e2, l2)) for period comparison questions."""
    f = nq(question)

    # 1. Explicit Tet vs Truoc Tet comparison
    if re.search(r"\btruoc tet\b", f) and re.search(r"\b(dip tet|mua tet|tet nguyen dan|tet nam|\btet\b)\b", f):
        y = _resolve_tet_year(f, asof)
        if y in TET_RANGES and y in TRUOC_TET_RANGES:
            c_tet = clip_period(*TET_RANGES[y], asof)
            c_pre = clip_period(*TRUOC_TET_RANGES[y], asof)
            if c_tet and c_pre:
                p_tet = (c_tet[0], c_tet[1], "TET")
                p_pre = (c_pre[0], c_pre[1], "TRUOC_TET")
                m_so = re.search(r"so voi\s+(.+)$", f)
                if m_so and "truoc tet" in m_so.group(1):
                    return p_tet, p_pre
                if m_so and "tet" in m_so.group(1):
                    return p_pre, p_tet
                return p_tet, p_pre

    # 2a. Leading "So voi <P_old>,/thi <P_new>"
    if f.startswith("so voi "):
        tail = f[len("so voi "):].strip()
        clauses = re.split(r"[,;]|\bthi\b", tail, maxsplit=1)
        if len(clauses) == 2:
            old_c, new_c = clauses[0].strip(), clauses[1].strip()
            p1 = _parse_period_core(new_c, asof)
            if p1 is not None:
                has_rel = bool(re.search(
                    r"\b(cung thang nam truoc|cung quy nam truoc|cung ky nam truoc|cung thang nam roi|cung quy nam roi|cung ky nam roi|nam ngoai|nam roi|nam truoc|"
                    r"thang truoc do|thang ngay truoc do|thang ngay truoc|thang lien truoc|cung ky thang truoc|cung ky thang roi|thang truoc|thang roi|"
                    r"quy truoc do|quy ngay truoc do|quy ngay truoc|quy lien truoc|quy truoc|quy roi|hom truoc|hom ngay truoc)\b",
                    old_c,
                ))
                has_exp = bool(_EXPLICIT_PER_RE.search(old_c))
                if has_rel and not has_exp:
                    p2 = prev_period_bounds(p1[0], p1[1], p1[2], old_c)
                    if p2:
                        return p1, p2
                p2 = _parse_period_core(old_c, asof)
                if p2 is not None and (p2[0], p2[1]) != (p1[0], p1[1]):
                    return p1, p2

    # 2b. Split on explicit comparison connectors
    parts = re.split(
        r"\b(?:so voi|cao hay thap hon|nhieu hay it hon|hon hay kem|hon kem|tang hay giam so voi|len hay xuong so voi|len hay xuong|"
        r"so(?=\s+(?:thang|th|t|quy|(?<![a-z0-9])q|nam|hom|ngay|tet)\s*(?:truoc|lien truoc|ngoai|roi|cung ky|\d))|so(?=\s+\d{1,2}[-/]\d{2,4}))\b",
        f, maxsplit=1,
    )
    if len(parts) == 2:
        left, right = parts[0].strip(), parts[1].strip()
        p1 = _parse_period_core(left, asof)
        if p1 is None:
            p1 = parse_period(f, asof)
        if p1 is not None:
            # Check explicit relative-prior phrase on right side
            if re.search(r"\b(thang truoc do|thang ngay truoc do|thang ngay truoc|thang lien truoc|cung ky thang truoc|cung ky thang roi|thang truoc|thang roi|quy truoc do|quy ngay truoc do|quy ngay truoc|quy lien truoc|quy truoc|quy roi|ngay hom truoc|hom ngay truoc|hom truoc|cung thang nam truoc|cung quy nam truoc|cung ky nam truoc|cung thang nam roi|cung quy nam roi|cung ky nam roi|nam ngoai|nam roi|nam truoc|tet nam ngoai|tet nam truoc|tet nam roi)\b", right):
                # Prefer explicit period if right also contains a concrete date/month/year
                has_explicit = bool(_EXPLICIT_PER_RE.search(right))
                if not has_explicit:
                    p2 = prev_period_bounds(p1[0], p1[1], p1[2], f)
                    if p2:
                        return p1, p2
            p2 = _parse_period_core(right, asof)
            if p2 is not None and (p2[0], p2[1]) != (p1[0], p1[1]):
                return p1, p2

    # 3. Any implicit single period + relative-prior phrasing without "so voi"
    p1 = parse_period(question, asof)
    if p1 is not None and re.search(r"\b(thang truoc do|thang ngay truoc do|thang ngay truoc|thang lien truoc|cung ky thang truoc|cung ky thang roi|quy truoc do|quy ngay truoc do|quy ngay truoc|quy lien truoc|ngay hom truoc|cung thang nam truoc|cung quy nam truoc|cung ky nam truoc|cung thang nam roi|cung quy nam roi|cung ky nam roi|so thang truoc|so quy truoc|so nam truoc)\b", f):
        p2 = prev_period_bounds(p1[0], p1[1], p1[2], f)
        if p2:
            return p1, p2

    return None
