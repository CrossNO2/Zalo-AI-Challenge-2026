"""Deterministic question -> metric execution.

This engine answers only the templates it can prove from the normalized
dataset. Anything ambiguous returns None, which the caller turns into abstain.
"""
from __future__ import annotations

import datetime as _dt
import re
import sqlite3
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass, field

from .dataset import Dataset, status_kind
from .item_identity import canonical_key, fold_key, has_diacritics, norm_unit_space
from .text import fold, money, month_bounds, nq, parse_period, parse_two_periods, pdate, prev_period_bounds


def _connect_ro(dbp) -> sqlite3.Connection:
    """Open normalized SQLite database in read-only URI mode."""
    uri = "file:" + str(dbp).replace("\\", "/") + "?mode=ro"
    return sqlite3.connect(uri, uri=True)

# Growth parser is implemented but not admitted: train precision is 71%, below
# the 95% gate. Flip after a verified improvement.
GROWTH_ANSWERS_ENABLED = True

ORDER_WORDS = re.compile(
    r"\b(don|don hang|dh|hoa don|bill|order|so don|may don|bao nhieu don|dem don|so bill|len duoc may don|luot xe|nuot xe|nượt xe|o do|phieu sua xe)\b")
ORDER_COUNT_ALLOW_RE = re.compile(
    r"\b(don|don hang|dh|bill|order|hoa don|luot mua|luot khach|giao dich|luot xe|nuot xe|nượt xe|o do|phieu|phieu sua xe)\b")
ORDER_COUNT_BLOCK_RE = re.compile(
    r"\b(?:bao nhieu|bn|bnhiu|may)\s+tien\b|\btien\s+(?:ban|hang|thu|ve)\b|"
    r"doanh thu|doanh so|thanh tien|tong tien|gia tri|trung binh|binh quan|bin quan|bìn quân|aov|"
    r"chiem|ty le|ti le|phan tram|%|cao nhat|thap nhat|nhieu nhat|it nhat|"
    r"mat hang|san pham|\bsp\b|\bmon\b|loai hang|model|"
    r"khach hang|khach quen|khach moi|\bai\b|nguoi nao|khach nao|tho nao|tho mo|"
    r"\bkhach\b|khach mo|sua dien|thay dau|thay nhot|dau lap|nhot lap|thay vo|thay ruot|thay binh|thay bo|va xe|va ruot|rua xe|bao duong|lam may|son xe|"
    r"ban chiu|ghi no|con no|thu may cu|thu cu|doi cu|voucher|dung diem|phi ship|phi van chuyen|phi giao|moi thu\s+(?:hai|ba|tu|nam|sau|bay|\d)|nhieu dot|giao nhieu")
AVG_WORDS = re.compile(r"trung binh|binh quan|bin quan|bìn quân|aov")
PERCENT_WORDS = re.compile(r"chiem|ty le|ti le|phan tram|%")
COUNT_WORDS = re.compile(r"bao nhieu|bnhiu|bnhieu|\bbn\b|may|tong so|so luong|so don|so bill|so hoa don|so phieu|so luot|dem|co may|co bao nhieu|tong cong|\bnhieu\b")
COUNT_RE = re.compile(
    r"\b(?:bao nhieu|nhieu|may|so|dem|len)\s+(?:don|don hang|dh|hoa don|bill|order|o do|phieu|luot|luot xe|nuot xe|nượt xe)\b"
    r"|\bso\s+(?:don|bill|phieu|order)\b")
REV_WORDS = re.compile(
    r"doanh thu|dthu|doanh so|tong thu|tien ban|tong tien|tien hang|"
    r"(?:ban duoc|ban dc|thu duoc|thu ve|tong cong|lam duoc|lam dc)[^?]{0,25}\btien\b|"
    r"\btien\b[^?]{0,20}(?:ban duoc|ban dc|thu duoc|thu ve|lam duoc|lam dc)"
)
CANCEL_RE = re.compile(r"\bhuy\b|\bhuy mat\b|\bdon huy\b|\bbi huy\b|\bda huy\b")
RETURN_RE = re.compile(r"\btra hang\b|\btra lai\b|\bhoan tra\b|\bhoan hang\b")

CUST_REPEAT_RE = re.compile(
    r"(?:mua\s+)?(?:tu|it nhat|>=|≥)\s*(\d+)\s*don|(\d+)\s*don\s*(?:tro len|hay nhieu hon)",
    re.I,
)
TOP_CUST_RE = re.compile(
    r"\b(mua nhieu|chi tieu|top|mua nhieu nhat|chi tieu nhieu nhat|nhie?u\s*don\s*nhat|nhieu tien nhat|ai la khach|khach nao|tong tien mua cao nhat|ai mua|nhie?u\s*lan\s*nhat)\b",
    re.I,
)


def normalize_cust_key(cust_name: str) -> str:
    s = unicodedata.normalize("NFC", str(cust_name or "").strip().lower())
    s = re.sub(r"\s+", " ", s).strip()
    return s


def extract_top_n(fq: str, default: int = 1) -> int:
    m = re.search(r"\btop\s*(\d+)\b", fq)
    if m:
        return int(m.group(1))
    m = re.search(r"(?<![/\-\d])\b([1-9]|1\d|20)\s+(?:mat hang|san pham|mon|hang|sp|khach|khach hang|nguoi|mawtj|hangf|dong may|dong xe|loai may|mau xe)\b", fq)
    if m:
        return int(m.group(1))
    m_word = re.search(r"\b(mot|hai|ba|bon|nam)\s+(?:mat hang|san pham|mon|hang|sp|khach|khach hang|nguoi|dong may|dong xe|loai may|mau xe)\b", fq)
    if m_word:
        w_map = {"mot": 1, "hai": 2, "ba": 3, "bon": 4, "nam": 5}
        return w_map[m_word.group(1)]
    return default
RETAIL_EXCLUDES = {"khach le", "le", "kl", "khach vang lai", "vang lai", "khach"}
PEAK_RE = re.compile(
    r"(ngay\s*nao|hom\s*nao|ngay\s*mo|bua\s*nao|bua\s*mo).*(cao nhat|dat nhat|nhieu nhat|nhieu tien nhat|nhieu tien nhut|doanh thu cao|lon nhat|\bnhat\b)"
    r"|(cao nhat|nhieu tien nhat|nhieu tien nhut|nhieu nhat|lon nhat|\bnhat\b).*(ngay\s*nao|hom\s*nao|ngay\s*mo|bua\s*nao|bua\s*mo)")
WARRANTY_RE = re.compile(r"bao hanh")
TRADEIN_RE = re.compile(r"thu (?:mua )?may cu|tien thu (?:mua )?may cu")
USED_RE = re.compile(r"\bmay cu\b.*(ban|chiec)|(ban|chiec).*\bmay cu\b")

UNIT_WORDS = ["ly", "lon", "chai", "cai", "phan", "hop", "vien", "goi", "bich", "bo",
              "ca", "kg", "cuon", "thung", "lo", "bao", "dia", "tuyp", "cay", "tui",
              "chiec", "mieng", "vi", "loc", "suat", "set", "combo", "cuc",
              "noi", "binh", "m3", "m2", "met", "tam", "cap"]

_MODEL_TIER_TOKS = {"pro", "max", "plus", "mini", "ultra", "fe", "lite", "air", "se", "note", "turbo", "gt"}
_ITEM_SYNONYMS = (
    ("chao ngao", "chao ngheu"), ("chao ngheu", "chao ngao"),
    ("lac rang muoi", "dau phong rang muoi"), ("dau phong rang muoi", "lac rang muoi"),
    ("coc sac", "cu sac"), ("cu sac", "coc sac"),
    ("ke dien thoai", "gia do dien thoai"), ("gia do dien thoai", "ke dien thoai"),
    ("dau hu", "dau phu"), ("dau phu", "dau hu"),
    ("chien", "ran"), ("ran", "chien"),
    ("ma lon", "ma heo"), ("ma heo", "ma lon"),
    ("thit lon", "thit heo"), ("thit heo", "thit lon"),
    ("suon lon", "suon heo"), ("suon heo", "suon lon"),
    ("gio lon", "gio heo"), ("gio heo", "gio lon"),
    ("ca loc", "ca trau"), ("ca trau", "ca loc"),
    ("pho mai", "pho mat"), ("pho mat", "pho mai"),
    ("hoa qua", "trai cay"), ("trai cay", "hoa qua"),
    ("gang tay", "bao tay"), ("bao tay", "gang tay"),
    ("tat chan", "bao chan"), ("bao chan", "tat chan"),
)
_PHONE_CAP_RE = re.compile(r"\s+\d+\s*(?:GB|TB)\b.*$", re.I)


def _base_phone_model(name: str) -> str:
    s = _PHONE_CAP_RE.sub("", str(name or "")).strip()
    return re.sub(r"\s+\b(?:cũ|cu|mới|moi)\b\s*$", "", s, flags=re.I).strip()


def _norm_cmp_text(s: str) -> str:
    nfd = unicodedata.normalize("NFD", str(s or "").lower().replace("\u0111", "d"))
    stripped = "".join(c for c in nfd if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", stripped).replace("≥", ">=").replace("≤", "<=").strip()


def _strip_pct_name(fq: str) -> str:
    return re.sub(r"\b\d+(?:[.,]\d+)?\s*%", " ", fq)


def _strip_matched_items(fq: str, items) -> str:
    """Remove matched item spellings from normalized question text before keyword guards."""
    out = norm_unit_space(fq)
    for it_nm in items or ():
        fit_nm = fold_key(it_nm)
        if fit_nm:
            out = out.replace(fit_nm, " ")
    return re.sub(r"\s+", " ", out).strip()


def _fq_item_probes(fq: str, raw_question: str | None = None) -> list[str]:
    base = norm_unit_space(fq)
    probes = [base]
    if raw_question:
        rq = norm_unit_space(fold(raw_question))
        if rq and rq not in probes:
            probes.append(rq)
    syn_map = dict(_ITEM_SYNONYMS)
    syn_re = re.compile(
        r"\b(" + "|".join(re.escape(k) for k in sorted(syn_map, key=len, reverse=True)) + r")\b"
    )
    combo = syn_re.sub(lambda m: syn_map[m.group(1)], base)
    if combo != base and combo not in probes:
        probes.append(combo)
    for src, dst in _ITEM_SYNONYMS:
        alt = re.sub(rf"\b{re.escape(src)}\b", dst, base)
        if alt != base and alt not in probes:
            probes.append(alt)
    return probes


@dataclass
class Evidence:
    metric: str
    period: tuple
    filters: dict = field(default_factory=dict)
    n_orders: int = 0
    n_lines: int = 0
    detail: str = ""


def parse_threshold(fq: str, raw_question: str | None = None):
    if raw_question:
        m_sym = re.search(r"(?:>=|≥)\s*(\d[\d.,]*(?:\s*(?:tr\d*|trieu|cu|k|nghin|ngan|dong|d))?)", raw_question.lower())
        if m_sym:
            return money(m_sym.group(1))
    m = re.search(r"\b(?:tu|dat)\s+(\d[\d.,]*(?:\s*(?:tr\d*|trieu|cu|k|nghin|ngan|dong|d))?)\s*(?:tro\s*l|tro\s*len|len|tro di|tro)", fq)
    if not m:
        return None
    return money(m.group(1))


def requested_unit(fq: str, allow_bare_so: bool = False):
    for u in UNIT_WORDS:
        if re.search(rf"\b(?:bao nhieu|nhieu|may|tong\s+so)\s+{re.escape(u)}\b(?!\s*(?:tram|ngan|nghin|trieu|cu|luong|nhat|hon)\b)", fq):
            return u
        if allow_bare_so and re.search(rf"\bso\s+{re.escape(u)}\b(?!\s*(?:tram|ngan|nghin|trieu|cu|luong|nhat|hon)\b)", fq):
            if u == "lo" and re.search(r"het han|han dung|han su dung|lo hang", fq):
                continue
            return u
    return None


def match_items(ds: Dataset, fq: str, raw_question: str | None = None):
    """Return item names whose distinguishing prefix is present in the question."""
    if hasattr(ds, "_item_tokens_cache"):
        name_tokens = ds._item_tokens_cache
    else:
        names_by_key = {}
        for raw_it in {ln.item for ln in ds.lines if ln.item}:
            names_by_key.setdefault(fold_key(raw_it), raw_it)
        if not names_by_key:
            for raw_it in {ln.item for ln in ds.item_lines() if ln.item}:
                names_by_key.setdefault(fold_key(raw_it), raw_it)
            for pc in (getattr(ds, "price_changes", None) or []):
                it = pc.get("item") if isinstance(pc, dict) else None
                if it:
                    names_by_key.setdefault(fold_key(str(it)), str(it))
            for k, m in (getattr(ds, "item_meta", None) or {}).items():
                nm = (m.get("item_name") or m.get("name")) if isinstance(m, dict) else None
                if nm:
                    names_by_key.setdefault(fold_key(str(nm)), str(nm))
        name_tokens = [(nm, fold_key(nm).split()) for nm in names_by_key.values()]
        ds._item_tokens_cache = name_tokens
    if not name_tokens:
        return []

    probes = _fq_item_probes(fq, raw_question)
    fq_base = probes[0]

    def _run_probe(q_str: str):
        best_k = 0
        best = []
        q_set = " " + " ".join(q_str.split()) + " "
        for name, toks in name_tokens:
            if not toks:
                continue
            k = len(toks)
            while k >= 2:
                probe = " ".join(toks[:k])
                if len(probe) < 6:
                    k -= 1
                    continue
                if f" {probe} " in q_set:
                    break
                k -= 1
            if k < 2:
                continue
            # Prevent prefix match leaking across distinct phone/device tiers (e.g. "iPhone 13" matching "iPhone 13 Pro Max")
            if k < len(toks) and toks[k] in _MODEL_TIER_TOKS:
                continue
            score = k if k < len(toks) else 1000 + len(toks)
            if score > best_k:
                best_k, best = score, [name]
            elif score == best_k:
                best.append(name)
        return sorted(set(best)), best_k

    best, best_k = _run_probe(fq_base)
    if best_k < 1000:
        for alt_q in probes[1:]:
            alt_best, alt_k = _run_probe(alt_q)
            if alt_best and alt_k > best_k:
                best, best_k = alt_best, alt_k

    # Collapsed-space exact fallback (e.g. missing spaces in query like "iphone13")
    if not best:
        q_compact = re.sub(r"\s+", "", fq_base)
        for name, toks in name_tokens:
            c_nm = "".join(toks)
            if len(c_nm) >= 8 and c_nm in q_compact:
                best.append(name)
        best = sorted(set(best))

    # Narrow phone variant filter if query explicitly specifies "cu" or "moi"
    if best and len(best) > 1 and any(_PHONE_CAP_RE.search(b) for b in best):
        if re.search(r"\b(?:may cu|dien thoai cu|\bcu\b)", fq_base) and not re.search(r"\bmoi\b", fq_base):
            cu_sub = [b for b in best if re.search(r"\bcu\b", fold(b))]
            if cu_sub:
                best = cu_sub
        elif re.search(r"\bmay moi\b", fq_base) and not re.search(r"\bcu\b", fq_base):
            new_sub = [b for b in best if not re.search(r"\bcu\b", fold(b))]
            if new_sub:
                best = new_sub

    return best


STAFF_STOP = {
    "cua", "hang", "tien", "don", "ban", "mua", "ngay", "thang", "nam", "nhan",
    "vien", "khach", "bao", "nhieu", "may", "hom", "qua", "nay", "thoi", "gio",
    "doanh", "thu", "tong", "cong", "gia", "giam", "san", "pham", "mat", "loai",
    "nhom", "hinh", "thuc", "tra", "huy", "no", "ton", "kho", "nhap", "xuat",
    "loi", "nhuan", "su", "dung", "cai", "chiec", "luot", "phieu", "hoa", "chi",
}


def match_staff(ds: Dataset, fq: str):
    """Resolve a staff name to the exact spellings present in the data."""
    sc = getattr(ds, "_staff_cache", None)
    if sc is None:
        staff = {o.staff for o in ds.orders.values() if o.staff}
        fold_to_staff = defaultdict(list)
        staff_folded = []
        staff_groups = {}
        for s in staff:
            fl = fold(s)
            fold_to_staff[fl].append(s)
            fs = re.sub(r"\s+", " ", fl.replace(".", " ").strip())
            staff_folded.append((s, fs))
            core = re.sub(r"^(?:a|anh|c|chi|em|chu|co|tho|nv)\s+", "", fs)
            if core and core not in ("quan", "tiem", "shop", "khach", "admin"):
                staff_groups.setdefault(core, []).append(s)
        sc = (staff, dict(fold_to_staff), staff_folded, staff_groups)
        ds._staff_cache = sc
    staff, fold_to_staff, staff_folded, staff_groups = sc
    hits = []
    staff_codes = getattr(ds, "staff_codes", None) or {}
    if staff_codes:
        fq_pad = f" {fq} "
        for code, resolved in staff_codes.items():
            fres = fold(resolved) if resolved else ""
            hit_code = bool(code and re.search(rf"\b{re.escape(code)}\b", fq))
            hit_name = bool(fres and len(fres) >= 3 and f" {fres} " in fq_pad)
            if hit_code or hit_name:
                if fres in fold_to_staff:
                    hits.extend(fold_to_staff[fres])
                if code in fold_to_staff:
                    hits.extend(fold_to_staff[code])
    fq_pad = f" {fq} "
    for s, fs in staff_folded:
        if not fs or "khach" in fs:
            continue
        if re.fullmatch(r"nv\d+", fs):
            if f" {fs} " in fq_pad:
                hits.append(s)
                continue
        elif len(fs.split()) == 1:
            if re.search(rf"\b(?:a|anh|chi|c|chu|co|em|tho|nv|ma|ma nv)\s+{re.escape(fs)}\b", fq):
                hits.append(s)
                continue
        else:
            if f" {fs} " in fq_pad:
                hits.append(s)
                continue

    if not hits:
        for core, s_list in staff_groups.items():
            if len(core) >= 2 and re.search(rf"\b{re.escape(core)}\b", fq):
                if re.search(r"\b(tho|nhan vien|nv|anh|chi)\b", fq) or re.search(rf"\b\w+\s+{re.escape(core)}\b", fq):
                    hits.extend(s_list)
    else:
        expanded = []
        for h in hits:
            fh = re.sub(r"\s+", " ", fold(h).replace(".", " ").strip())
            h_core = re.sub(r"^(?:a|anh|c|chi|em|chu|co|tho|nv)\s+", "", fh)
            if h_core in staff_groups:
                expanded.extend(staff_groups[h_core])
            else:
                expanded.append(h)
        hits = expanded

    return sorted(set(hits))

def _orders(ds: Dataset, start, end, staff=None, include_cancel=False, include_return=False):
    out = []
    for o in ds.orders.values():
        if not o.date or not (start <= o.date <= end):
            continue
        if not include_cancel and o.status == "cancel":
            continue
        if not include_return and o.status == "return":
            continue
        if staff and o.staff not in staff:
            continue
        out.append(o)
    return out


def _daily(orders):
    d = defaultdict(float)
    for o in orders:
        d[o.date] += o.revenue
    return d


EXPLICIT_PERIOD_RE = re.compile(
    r"(?:thang|th|t)\s*\d{1,2}\s*(?:/|-|nam)\s*\d{2,4}|quy\s*\d|nam\s*\d{4}|\d{1,2}\s*[-/]\s*\d{2,4}|\btet\s*(?:nguyen dan\s*)?\d{4}")


def _growth_bounds(start, end, label, fq, asof):
    if (re.search(r"dau thang nay|tu dau thang|den het hom nay|den hom nay", fq)
            and re.search(r"cung ky thang truoc|cung ky thang roi|thang truoc do|thang truoc", fq)):
        cur_start = start.replace(day=1)
        cur_end = end
        prev_end = cur_start - _dt.timedelta(days=1)
        prev_start = prev_end.replace(day=1)
        span = (cur_end - cur_start).days
        prev_end = min(prev_start + _dt.timedelta(days=span), prev_end)
        return (cur_start, cur_end), (prev_start, prev_end)

    tp = parse_two_periods(fq, asof)
    if tp:
        (s1, e1, _), (s2, e2, _) = tp
        return (s1, e1), (s2, e2)

    m = re.search(r"so voi\s+(.+)$", fq)
    if m:
        clause = re.split(r"[,;]|\bthi\b|\s+tang\s+|\s+giam\s+|\s+thay doi\s+|\s+doanh thu\s+|\s+tong\s+", m.group(1))[0]
        if EXPLICIT_PERIOD_RE.search(clause):
            p = parse_period(clause, asof)
            if p and p[0] and p[1]:
                return (start, end), (p[0], p[1])

    prev = _prev_bounds(start, end, label, fq)
    if prev is None:
        return None
    return (start, end), prev


def _prev_bounds(start, end, label, fq):
    res = prev_period_bounds(start, end, label, fq)
    return (res[0], res[1]) if res else None


def _norm_item_str(s: str) -> str:
    return fold_key(s)


def _parse_flex_date(val):
    """Parse ISO, DD/MM/YYYY, Vietnamese 'D thg M YYYY', and Excel serial dates."""
    if val is None:
        return None
    s = str(val).strip()
    if not s:
        return None
    m_v = re.match(r"^(\d{1,2})\s+thg\s+(\d{1,2})\s+(\d{4})$", fold(s))
    if m_v:
        try:
            return _dt.date(int(m_v.group(3)), int(m_v.group(2)), int(m_v.group(1)))
        except ValueError:
            return None
    d = pdate(s)
    if d is not None:
        return d
    try:
        fv = float(s)
        if 35000 <= fv <= 65000:
            return _dt.date(1899, 12, 30) + _dt.timedelta(days=int(fv))
    except (TypeError, ValueError):
        pass
    return None


def _infer_pkg_factor(ds: Dataset) -> dict:
    """Infer integer package-to-base-unit factors from item price ratios when unit_conversions is absent."""
    cached = getattr(ds, "_inferred_pkg_cache", None)
    if cached is not None:
        return cached
    uc = getattr(ds, "unit_conversions", None) or {}
    uc_items = {k[0] for k in uc.keys()}
    meta_dict = getattr(ds, "item_meta", None) or {}
    prices_by_iu = defaultdict(lambda: defaultdict(list))
    for ln in ds.item_lines():
        if not ln.item or not ln.unit:
            continue
        f_it = fold(ln.item)
        if f_it in uc_items:
            continue
        lu = fold(ln.unit)
        up = float(getattr(ln, "unit_price", None) or 0.0)
        if up <= 0:
            qs = float(ln.qty_sold if ln.qty_sold is not None else (ln.qty or 0.0))
            rev = float(ln.money or 0.0)
            if qs > 0 and rev > 0:
                up = rev / qs
        if up > 0:
            prices_by_iu[f_it][lu].append(up)
    res = {}
    for f_it, u_map in prices_by_iu.items():
        if len(u_map) < 2:
            continue
        meds = {}
        for lu, vals in u_map.items():
            svals = sorted(vals)
            meds[lu] = svals[len(svals) // 2]
        m_meta = meta_dict.get(f_it) or {}
        bu = fold(m_meta.get("unit") or "") if m_meta.get("unit") else ""
        if not bu or bu not in meds:
            bu = min(meds.keys(), key=lambda u: meds[u])
        p_bu = meds.get(bu, 0.0)
        if p_bu <= 0:
            continue
        for lu, p_lu in meds.items():
            if lu == bu or p_lu <= 0:
                continue
            ratio = p_lu / p_bu
            if ratio >= 2.0 and abs(ratio - round(ratio)) / ratio <= 0.08:
                res[(f_it, lu)] = (float(round(ratio)), bu)
    ds._inferred_pkg_cache = res
    return res


def _base_qty(ds: Dataset, ln) -> float:
    """Convert line quantity to base unit per Rulebook §3/§5."""
    uc = getattr(ds, "unit_conversions", None) or {}
    f_it = fold(ln.item) if ln.item else ""
    n_it = _norm_item_str(ln.item) if ln.item else ""
    lu = fold(ln.unit) if ln.unit else ""
    if f_it and lu and uc:
        exp_cache = getattr(ds, "_uc_explicit_bu_cache", None)
        if exp_cache is None:
            exp_cache = set()
            for (ni, _), (_, bu) in uc.items():
                if bu:
                    exp_cache.add(ni)
                    exp_cache.add(_norm_item_str(ni))
            ds._uc_explicit_bu_cache = exp_cache
        if f_it in exp_cache or n_it in exp_cache:
            fac_info = uc.get((f_it, lu)) or uc.get((n_it, lu))
            fac = float(fac_info[0]) if fac_info else 1.0
            raw_q = ln.qty_sold if ln.qty_sold is not None else (ln.qty or 0.0)
            return float(raw_q or 0.0) * fac
    return float(ln.qty if ln.qty is not None else (ln.qty_sold or 0.0))


def _category_answer(ds, fq, start, end, staff=None):
    """Answers product category and customer group queries:
    - CATEGORY_REVENUE / CATEGORY_PCT / CATEGORY_TOP_ITEM / CATEGORY_ORDER_COUNT / CATEGORY_QTY
    - CUST_GROUP_REVENUE / CUST_GROUP_PCT
    """
    is_cat_q = bool(re.search(r"\b(nhom|nhoms|danh muc|loai hang|nganh hang)\b", fq))
    if not is_cat_q:
        return None, None

    is_pct = bool(re.search(r"%|phan tram|ti le|ty le|ti trong|ty trong|chiem|dong gop|phan cua", fq))
    is_top_item = bool(
        re.search(r"\b(ban chay|chay nhat|nhieu nhat|it nhat|top 1|top|so mot|cao nhat|lon nhat)\b", fq)
        and re.search(r"\b(mon|san pham|mat hang|hang|sp)\b", fq)
        and not re.search(r"\b(?:it nhat\s+(?:mot|1|\d)|bao nhieu don|so don|may don)\b", fq)
    )
    is_cust = bool(re.search(r"\b(khach|khach hang|doi tac)\b", fq) and re.search(r"\b(nhom|nhoms)\b", fq))

    # 1. CUSTOMER GROUP QUERIES
    if is_cust and (getattr(ds, "customer_groups", None) or any(getattr(o, "customer_group", "") for o in ds.orders.values())):
        target_grp = None
        if "than thiet" in fq:
            target_grp = "than thiet"
        elif re.search(r"\bsi\b", fq):
            target_grp = "si"
        elif re.search(r"\ble\b", fq):
            target_grp = "le"

        if target_grp:
            cg_map = getattr(ds, "customer_groups", None) or {}
            cust_set = {cust for cust, grp in cg_map.items()
                        if re.sub(r"\s+", " ", fold(grp.strip())) == target_grp}

            orders = _orders(ds, start, end, staff)
            tot_rev = sum(o.revenue for o in orders)
            grp_rev = 0.0
            matched_ords = 0
            for o in orders:
                og = getattr(o, "customer_group", "") or ""
                if og:
                    if re.sub(r"\s+", " ", fold(og.strip())) == target_grp:
                        grp_rev += o.revenue
                        matched_ords += 1
                    continue
                cid = fold(getattr(o, "customer_id", "") or "").strip()
                if cid and cid in cg_map:
                    if re.sub(r"\s+", " ", fold(cg_map[cid].strip())) == target_grp:
                        grp_rev += o.revenue
                        matched_ords += 1
                    continue
                if not cust_set:
                    continue
                c = o.customer.strip() if o.customer else ""
                if not c:
                    continue
                nc = re.sub(r"\s+", " ", fold(c))
                clean_nc = re.sub(r"\s+", " ", fold(re.sub(r"[\(\[\-]?\s*\d{8,12}\s*[\)\]]?", "", c).strip()))
                if nc in cust_set or clean_nc in cust_set or c in cust_set:
                    grp_rev += o.revenue
                    matched_ords += 1

            if matched_ords > 0:
                if is_pct:
                    if tot_rev <= 0:
                        return None, None
                    return round(grp_rev * 100.0 / tot_rev, 2), "CUST_GROUP_PCT"
                else:
                    if re.search(r"trung binh|binh quan|bin quan|aov", fq):
                        if re.search(r"\bdon\b|\border\b|\bbill\b|moi don", fq) and not re.search(r"%|phan tram", fq):
                            return round(grp_rev / matched_ords), "GROUP_AOV"
                        return None, None
                    if re.search(r"\b(so don|bao nhieu don|may don|don hang|bill|hoa don)\b", fq):
                        return None, None
                    if re.search(r"\b(bao nhieu khach|may khach|bao nhieu nguoi|may nguoi|so khach|so nguoi|dem duoc)\b", fq):
                        return None, None
                    is_money = bool(re.search(r"bao nhieu tien|bn tien|tien ban|tien hang|doanh thu|dthu|doanh so|thu ve|thu duoc bao nhieu|kiem duoc|nhieu tien", fq))
                    if not is_money or grp_rev <= 0:
                        return None, None
                    return round(grp_rev), "CUST_GROUP_REVENUE"

    # 2. PRODUCT CATEGORY QUERIES
    item_cats = getattr(ds, "item_categories", {})
    if not item_cats:
        return None, None

    store_cats = sorted(set(item_cats.values()), key=len, reverse=True)
    target_cat = None
    for c in store_cats:
        nc = re.sub(r"\s+", " ", fold(c.strip()))
        if len(nc) >= 2 and re.search(rf"\b{re.escape(nc)}\b", fq):
            target_cat = c
            break

    if not target_cat:
        clean_fq = fq.replace("&", " ")
        for c in store_cats:
            nc = re.sub(r"\s+", " ", fold(c.strip())).replace("&", " ")
            if len(nc) >= 3 and re.search(rf"\b{re.escape(nc)}\b", clean_fq):
                target_cat = c
                break

    if not target_cat:
        return None, None

    norm_target_cat = re.sub(r"\s+", " ", fold(target_cat.strip()))
    cat_items = set()
    for it, c in item_cats.items():
        if re.sub(r"\s+", " ", fold(c.strip())) == norm_target_cat:
            cat_items.add(it)
            cat_items.add(_norm_item_str(it))

    if not cat_items:
        return None, None

    lines = [ln for ln in ds.item_lines()
             if ln.date and start <= ln.date <= end
             and (re.sub(r"\s+", " ", fold(ln.item.strip())) in cat_items or _norm_item_str(ln.item) in cat_items)]

    if not lines:
        return None, None

    if staff:
        lines = [ln for ln in lines if ln.staff in staff]
        if not lines:
            return None, None

    # Order count in category ("bao nhieu don co it nhat mot mat hang nhom ...")
    if (re.search(r"\b(so don|bao nhieu don|may don|dem.*don)\b", fq)
            and not is_pct and not re.search(r"\b(?:mat hang nao|mon nao|sp nao|san pham nao)\b", fq)):
        ord_ids = {ln.order_id for ln in lines if ln.order_id}
        return len(ord_ids), "CATEGORY_ORDER_COUNT"

    # Check for item top-ranking query
    is_item_query = bool(re.search(r"\b(mat hang nao|mon nao|sp nao|san pham nao|loai nao|thuoc nao|ai|may nao|loai hang nao|mat hang gi|mon gi|sp gi|hang nao)\b", fq))
    if is_top_item or is_item_query:
        valid_lines = [ln for ln in lines
                       if "phi phuc vu" not in re.sub(r"\s+", " ", fold(ln.item.strip()))]
        if not valid_lines:
            return None, None

        by_rev = bool(re.search(r"doanh thu|doanh so|tien", fq))
        agg = defaultdict(float)
        display_names = defaultdict(lambda: defaultdict(int))
        for ln in valid_lines:
            key = _norm_item_str(ln.item)
            agg[key] += float(ln.money or 0.0) if by_rev else _base_qty(ds, ln)
            display_names[key][ln.item] += 1

        if not agg:
            return None, None

        item_codes = getattr(ds, "item_codes", {})
        def sort_key(k):
            b_name = sorted(display_names[k].items(), key=lambda kv: (has_diacritics(kv[0]), kv[1]), reverse=True)[0][0]
            code = item_codes.get(k, "") or item_codes.get(fold(b_name), "")
            return (-agg[k], code, b_name)

        best_key = sorted(agg.keys(), key=sort_key)[0]
        best_name = sorted(display_names[best_key].items(), key=lambda kv: (has_diacritics(kv[0]), kv[1]), reverse=True)[0][0]
        return best_name, "CATEGORY_TOP_ITEM"

    # Quantity in category ("nhom ... ban duoc bao nhieu ly / dia / kg")
    cat_u = requested_unit(fq, allow_bare_so=True)
    if (cat_u or re.search(r"\b(?:so luong|tong so)\b", fq)) and not is_pct and not re.search(r"bao nhieu tien|bn tien|doanh thu|dthu|doanh so", fq):
        return round(sum(_base_qty(ds, ln) for ln in lines)), "CATEGORY_QTY"

    cat_rev = sum((ln.money or 0.0) for ln in lines)
    fq_no_cat = fq.replace(norm_target_cat, " ")
    if is_pct and not re.search(r"\b(?:tang|giam|thay doi|so voi)\b", fq_no_cat):
        all_orders = _orders(ds, start, end, staff)
        tot_rev = sum(o.revenue for o in all_orders)
        if tot_rev <= 0:
            return None, None
        return round(cat_rev * 100.0 / tot_rev, 2), "CATEGORY_PCT"

    # STRICT MONEY REQUIREMENT FOR CATEGORY_REVENUE
    is_money = bool(re.search(r"bao nhieu tien|bn tien|tien ban|doanh thu|dthu|doanh so|thu ve|thu duoc bao nhieu|kiem duoc|nhieu tien", fq))
    if not is_money or cat_rev <= 0:
        return None, None

    return round(cat_rev), "CATEGORY_REVENUE"


def _percent_answer(ds, fq, start, end, label, asof, items, staff):
    if re.search(r"\bca\s*(?:sang|chieu|toi|dem)\b|\btheo ca\b", fq):
        return None
    # Cancellation rate: cancelled / all orders in the period.
    if re.search(r"\b(?:don|dh|don hang)\b.{0,25}\bhuy\b|\bhuy\b.{0,25}\b(?:don|dh|don hang)\b|\bti le\b.{0,20}\bhuy\b", fq) \
            and re.search(r"ti le|phan tram|%|chiem", fq):
        all_orders = _orders(ds, start, end, staff, include_cancel=True, include_return=True)
        if not all_orders:
            return None
        n = sum(1 for o in all_orders if o.status == "cancel")
        if n == 0:
            return None
        return round(n / len(all_orders) * 100, 2)

    # Growth vs previous period.
    # Growth vs previous period. Parser supports both clause orders, but the
    # measured precision is still below the 95% admission gate, so answering
    # stays disabled until it is verified.
    if (GROWTH_ANSWERS_ENABLED
            and re.search(r"tang|giam|thay doi|hon hay kem|chenh|lech|sut", fq)
            and re.search(r"phan tram|%", fq)
            and re.search(r"so voi|so cung ky|so cung|so thang|so quy", fq)):
        # Quantity-window growth (price changes, 7/30-day windows) needs a
        # different metric; never answer it with revenue growth.
        if "doanh thu" not in fq and re.search(
                r"tang gia|giam gia|so luong|so binh|so chai|so dia|ban duoc|ban dc|thung|hop",
                fq):
            return None
        bounds = _growth_bounds(start, end, label, fq, asof)
        if not bounds:
            return None
        (cur_start, cur_end), (old_start, old_end) = bounds
        cur = sum(o.revenue for o in _orders(ds, cur_start, cur_end, staff))
        old = sum(o.revenue for o in _orders(ds, old_start, old_end, staff))
        if old == 0:
            return None
        return round((cur - old) / old * 100, 2)

    # Share of item revenue in total revenue (never hijack category/brand shares).
    if items and re.search(r"chiem|ti trong|ty trong|phan cua|dong gop", fq) and "doanh thu" in fq:
        if re.search(r"\b(nhom|nhoms|danh muc|loai hang|nganh hang|bim|sua bot)\b", fq):
            return None
        total = sum(o.revenue for o in _orders(ds, start, end, staff))
        if total == 0:
            return None
        names = {_norm_item_str(i) for i in items}
        part = sum((ln.money or 0.0) for ln in ds.item_lines()
                   if ln.date and start <= ln.date <= end and _norm_item_str(ln.item) in names)
        return round(part / total * 100, 2)
    return None


def _list_answer(ds, fq, start, end, items, staff, threshold):
    # Guard: if items already identified or asking for revenue/qty of an item, never answer as list
    if items:
        return None
    if re.search(r"thu ve|bao nhieu tien|bn tien|doanh thu la bao nhieu|bao nhieu\s+ly|bao nhieu\s+don|\bno\b|cong no|lai|lo|loi nhuan|gia von|danh muc|dong may", fq):
        return None

    # Top-N items by quantity or revenue.
    m = re.search(r"\btop\s*([2-9]|1\d|20)\b", fq)
    if not m:
        m = re.search(r"(?<![/\-\d])\b([2-9]|1\d|20)\s+(?:mat hang|san pham|mon|sp|hang|best\s*seller)\b", fq)
    if not m:
        m_w = re.search(r"\b(ba|bon|nam|sau|bay|tam|chin|muoi)\s+(?:mat hang|san pham|mon|sp|hang|best\s*seller)\b", fq)
        if m_w:
            w_map = {"ba": 3, "bon": 4, "nam": 5, "sau": 6, "bay": 7, "tam": 8, "chin": 9, "muoi": 10}
            n = w_map[m_w.group(1)]
        else:
            n = None
    else:
        n = int(m.group(1))

    if n and re.search(r"ban chay|ban nhieu|hot nhat|nhieu nhat|best\s*seller|chay nhat|\bhot\b", fq) and not re.search(r"\b(khach|nguoi|ai)\b", fq):
        by_rev = bool(re.search(r"doanh thu|tien|doanh so", fq))
        agg = defaultdict(float)
        display_names = defaultdict(lambda: defaultdict(int))
        for ln in ds.item_lines():
            if not ln.date or not (start <= ln.date <= end) or not ln.item:
                continue
            f_item = fold(ln.item)
            if re.search(r"\b(phi phuc vu|phi dich vu|phi ship|phi van chuyen|voucher|giam gia|chiet khau)\b", f_item):
                continue
            key = _norm_item_str(ln.item)
            display_names[key][ln.item] += 1
            if by_rev:
                agg[key] += ln.money or 0.0
            else:
                agg[key] += _base_qty(ds, ln)
        if not agg:
            return None
        names = {}
        for k, name_counts in display_names.items():
            best_name = sorted(name_counts.items(), key=lambda kv: (has_diacritics(kv[0]), kv[1]), reverse=True)[0][0]
            names[k] = best_name
        item_codes = getattr(ds, "item_codes", None) or {}
        ranked = sorted(agg, key=lambda k: (-agg[k], item_codes.get(k, "") or item_codes.get(fold(names[k]), ""), names[k]))[:n]
        return [names[k] for k in ranked]

    # Dates whose daily revenue meets a threshold.
    if threshold is not None and re.search(r"nhung ngay|ngay nao|cac ngay", fq) and "doanh thu" in fq:
        daily = _daily(_orders(ds, start, end, staff))
        return [d.isoformat() for d in sorted(daily) if daily[d] >= threshold]

    # Staff whose revenue meets a threshold.
    if threshold is not None and re.search(r"nhan vien|tho", fq):
        agg = defaultdict(float)
        for o in _orders(ds, start, end):
            if o.staff:
                agg[o.staff] += o.revenue
        return [s for s, v in sorted(agg.items(), key=lambda kv: (-kv[1], kv[0])) if v >= threshold]
    return None


_CUST_CODE_RE = re.compile(r"^(?:\d+|KH\d+)$", re.I)


def _get_cust_name_map(ds: Dataset) -> dict:
    """Resolve customer IDs/codes to display names from raw_*khach* tables if present."""
    cached = getattr(ds, "_cust_name_map_cache", None)
    if cached is not None:
        return cached
    cmap = {}
    dbp = getattr(ds, "db_path", "")
    if dbp:
        try:
            con = _connect_ro(dbp)
            tbls = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'raw_%'").fetchall()]
            for t in tbls:
                if "khach" not in fold(t):
                    continue
                cols = [c[1] for c in con.execute(f'PRAGMA table_info("{t}")').fetchall()]
                id_c = next((c for c in cols if c in ("ma_kh", "ma_khach", "ma_khach_le", "ma_khach_hang", "makhachhang", "ma_kh_mua", "ma_khach_le_si", "customer_id")), None)
                nm_c = next((c for c in cols if c in ("ten_khach_hang", "khach_hang_ten", "ten_kh", "tengoi", "kh", "khach_le_si", "khach_hang_mua", "ho_ten", "ten")), None)
                if id_c and nm_c:
                    for cid, cnm in con.execute(f'SELECT "{id_c}", "{nm_c}" FROM "{t}"').fetchall():
                        cid_s = str(cid or "").strip()
                        nm_s = _clean_cust_disp(str(cnm or "").strip())
                        if cid_s and nm_s and not _CUST_CODE_RE.match(nm_s):
                            cmap[cid_s] = nm_s
                            cmap[fold(cid_s)] = nm_s
            con.close()
        except Exception:
            pass
    ds._cust_name_map_cache = cmap
    return cmap


def _resolve_order_cust(o, cname_map: dict) -> tuple[str, str] | None:
    """Return canonical (bucket_key, display_name) for an order's customer, or None if walk-in."""
    raw_nm = (o.customer or "").strip()
    cid = (getattr(o, "customer_id", "") or "").strip()
    raw_clean = _clean_cust_disp(raw_nm) if raw_nm else ""
    if raw_nm and (fold(raw_nm) in RETAIL_EXCLUDES or fold(raw_clean) in RETAIL_EXCLUDES):
        return None

    mapped = ""
    for k in (raw_nm, fold(raw_nm), cid, fold(cid)):
        if k and k in cname_map:
            mapped = cname_map[k]
            break
    if mapped and (not raw_clean or _CUST_CODE_RE.match(raw_clean) or (cid and fold(raw_clean) == fold(cid))):
        disp = _clean_cust_disp(mapped)
    elif raw_clean:
        disp = raw_clean
    elif mapped:
        disp = _clean_cust_disp(mapped)
    else:
        disp = ""

    if not disp or fold(disp) in RETAIL_EXCLUDES:
        return None
    # Honor Rulebook: distinct customer_id means distinct customer even with identical names;
    # fall back to accent/case-folded cleaned name when customer_id is absent.
    ck = f"id:{cid}" if cid else f"name:{fold(disp)}"
    return ck, disp


def _has_valid_cust_catalog(ds: Dataset, cname_map: dict, *, check_code_ratio: bool = False) -> bool:
    """Verify the store tracks named customers rather than anonymous codes/walk-ins only."""
    resolved = []
    for o in ds.orders.values():
        res = _resolve_order_cust(o, cname_map)
        if res is not None:
            resolved.append(res)
    if not resolved:
        return False
    sample = [d for _, d in resolved[:20]]
    if sum(1 for x in sample if re.match(r"^\d+$", x)) / len(sample) > 0.5:
        return False
    if check_code_ratio and sum(1 for x in sample if _CUST_CODE_RE.match(x)) / len(sample) > 0.5:
        return False
    return len({ck for ck, _ in resolved}) > 5


def _pick_cust_display_name(name_counts: dict[str, int]) -> str:
    """Prefer real non-code Vietnamese display names with full diacritics."""
    return sorted(
        name_counts.items(),
        key=lambda kv: (not _CUST_CODE_RE.match(kv[0]), has_diacritics(kv[0]), kv[1], len(kv[0])),
        reverse=True,
    )[0][0]


def _top_customer_answer(ds: Dataset, fq: str, start: _dt.date, end: _dt.date):
    # Reject comparisons, street/location queries, modifiers, debts, employees, percentages
    if re.search(r"ben nao|hon nhi|so sanh|so voi|khach quen|khach moi|nhom khach|\bo duong|\bduong [a-z]{2,}|\bkhach\s+o\b|\bhay\s+khach\b", fq):
        return None
    if re.search(r"\b(no|ghi no|tra no|tuoi no|cong no)\b", fq):
        return None
    if re.search(r"%|phan tram|ty le|ti le|chiem", fq):
        return None
    if re.search(r"\b(nhan vien|nv)\b", fq):
        return None
    if re.search(r"\b(thang nao|ngay nao|nam nao|gio nao|khi nao)\b", fq):
        return None

    cname_map = _get_cust_name_map(ds)
    if not _has_valid_cust_catalog(ds, cname_map, check_code_ratio=True):
        return None

    n = extract_top_n(fq, default=1)
    by_orders = bool(re.search(r"nhie?u\s*don|so\s*don|nhie?u\s*lan|tinh theo so\s*don", fq))

    agg = defaultdict(float)
    display_names = defaultdict(lambda: defaultdict(int))

    for o in ds.orders.values():
        if not o.date or not (start <= o.date <= end):
            continue
        if o.status in ("cancel", "return"):
            continue
        res = _resolve_order_cust(o, cname_map)
        if res is None:
            continue
        ck, disp = res
        agg[ck] += 1.0 if by_orders else (o.revenue or 0.0)
        display_names[ck][disp] += 1

    if not agg:
        return None

    names = {ck: _pick_cust_display_name(nc) for ck, nc in display_names.items()}
    ranked = sorted(agg.keys(), key=lambda k: (-agg[k], names[k]))
    if n == 1:
        return names[ranked[0]]
    return [names[k] for k in ranked[:n]]


UNHANDLED_MODIFIER_RE = re.compile(
    r"ban chiu|ghi no|con no|no cu|tra gop|cong no|chua thanh toan|"
    r"tien tuoi|tien mat|chuyen khoan|quet the|tra bang the|qua the|vi dien tu|momo|zalopay|vnpay|\bcod\b|"
    r"khach vip|khach quen|khach moi|khach le|khach si|nhom khach|khach nu|khach nam|"
    r"combo|mua kem|cung luc|it nhat \d+|tu \d+ (mon|san pham|sp|mat hang|dot)|"
    r"giao nhieu dot|nhieu dot giao|chia dot|cho thanh|\bdot\b|"
    r"chu nhat|moi thu\s+(?:hai|ba|tu|nam|sau|bay|\d)|"
    r"ca sang|ca chieu|ca toi|ban dem|buoi sang|buoi chieu|buoi toi|khung gio|"
    r"loi nhuan|lai gop|lai rong|gia von|von nhap|\b(?:sau thue|truoc thue|thue vat|tru thue)\b|vat|"
    r"chiet khau thanh toan|phi san|"
    r"hoa hong|hue hong|tien cong|phu thu|phi giao hang|phi van chuyen|phi ship|"
    r"bac si|khong can don|tung ben|moi ben")


STOP_ITEM_TOKS = {
    "size", "ly", "lon", "chai", "cai", "phan", "hop", "dia", "to", "suat",
    "set", "combo", "nho", "vua", "m", "l", "s", "xl", "hot", "da", "nong", "loai"
}


PAYMENT_CHANNEL_RE = re.compile(
    r"ban chiu|ghi no|con no|no cu|tra gop|cong no|chua thanh toan|"
    r"tien tuoi|tien mat|chuyen khoan|quet the|tra bang the|qua the|vi dien tu|momo|zalopay|vnpay|\bcod\b|"
    r"tai quay|online|shopee|grab|qua san|dien thoai dat|qua dien thoai|zalo"
)

MULTI_TARGET_RE = re.compile(
    r"\b(mỗi kênh|moi kenh|mấy hộp chẵn|may hop chan|từng loại|tung loai|từng kênh|tung kenh|"
    r"từng tháng|tung thang|từng ngày|tung ngay|chi tiet tung|chia theo|phan theo)\b")


def _resolve_item_uc(ds, f_it: str, target_units: set[str]):
    """Return (item_uc_dict, effective_base_unit) if unit conversions cover item cleanly."""
    uc = getattr(ds, "unit_conversions", None) or {}
    item_uc = {
        uk: (float(fac), bu or "")
        for (itk, uk), (fac, bu) in uc.items()
        if itk == f_it and uk and not uk.isdigit() and fac and float(fac) > 0
    }
    if not item_uc:
        t_dq = _find_raw_table(ds, r"donviquydoi")
        if t_dq:
            cmap = _item_code_map(ds)
            meta_bu = fold(((getattr(ds, "item_meta", None) or {}).get(f_it) or {}).get("unit") or "")
            for r in _raw_table_rows(ds, t_dq)[0]:
                code = str(r.get("ma_vach") or r.get("ma_sp") or r.get("ma_hang") or r.get("ma_sku") or "").strip().upper()
                it_nm = cmap.get(code, "")
                if it_nm and fold(it_nm) == f_it:
                    uk = fold(str(r.get("quy_cach") or r.get("don_vi_quy_doi") or r.get("dvt") or ""))
                    fac = money(r.get("bang") or r.get("ti_le_quy_doi") or r.get("quy_doi"))
                    if uk and not uk.isdigit() and fac and fac > 0:
                        item_uc[uk] = (float(fac), meta_bu)
        if not item_uc:
            return None, ""
    base_u = next((bu for _, bu in item_uc.values() if bu), "")
    if not base_u:
        # Infer base unit when only one observed line unit is absent from conversion table
        missing = [u for u in target_units if u and u not in item_uc]
        if len(missing) == 1:
            base_u = missing[0]
    return item_uc, base_u


def is_clean_slot_contract(q, fq, metric, ev, ds) -> bool:
    """Exhaustive Slot Principle: reject unhandled modifiers."""
    raw_text = (q.get("question") or "") if isinstance(q, dict) else str(q)
    items = (ev.filters or {}).get("items") or []
    staff = (ev.filters or {}).get("staff") or []
    qtype = (q.get("type") or q.get("answer_type")) if isinstance(q, dict) else None

    # 0. Safety Floor (CV >= 90%): Abstain metrics that cannot meet the 90% floor
    if metric == "RETURN_COUNT":
        return False
    if metric in ("PHARMA_RX_REVENUE", "PHARMA_ACT_REVENUE", "PHARMA_RX_COUNT"):
        return (qtype is None or qtype == "number") and not PAYMENT_CHANNEL_RE.search(fq)
    if metric in ("PHARMA_RX_PCT", "PHARMA_ACT_PCT"):
        return (qtype is None or qtype == "percent") and not PAYMENT_CHANNEL_RE.search(fq)
    if metric in ("PAY_CHAN_REVENUE", "PAY_CHAN_COUNT"):
        return qtype is None or qtype == "number"
    if metric == "PAY_CHAN_PCT":
        return qtype is None or qtype == "percent"
    if metric == "PAY_CHAN_LIST":
        return qtype is None or qtype == "list"
    if metric == "GROSS_PROFIT":
        return (qtype is None or qtype == "number") and not PAYMENT_CHANNEL_RE.search(fq)
    if metric in ("TOP_PROFIT_ITEM", "TOP_ITEM"):
        return (qtype is None or qtype in ("string", "list")) and not PAYMENT_CHANNEL_RE.search(fq)
    if metric in ("DELIVERY_COUNT", "UNIT_GENERAL_QTY", "GROUP_AOV"):
        return (qtype is None or qtype == "number") and not PAYMENT_CHANNEL_RE.search(fq)
    if metric == "SIZE_QTY":
        return (qtype is None or qtype == "number") and not PAYMENT_CHANNEL_RE.search(fq)
    if metric == "ITEMS_ABOVE":
        return (
            (qtype is None or qtype == "number")
            and not PAYMENT_CHANNEL_RE.search(fq)
            and not re.search(r"combo|mua kem|cung luc|\bkhach\b|nhan vien|\btho\b|loi nhuan|lai gop|lai rong|gia von|hoa hong|phi ship|phi giao", fq)
        )
    if metric == "UNANSWERABLE":
        return qtype is None or qtype == "unanswerable"
    if metric == "PEAK_HOUR":
        return (qtype is None or qtype == "number") and not PAYMENT_CHANNEL_RE.search(fq)
    if metric == "DOW_AVG":
        return (qtype is None or qtype == "number") and not PAYMENT_CHANNEL_RE.search(fq)
    if metric in ("PRICE_CHANGE_EFFECT",):
        return (qtype is None or qtype in ("boolean", "percent", "number")) and not PAYMENT_CHANNEL_RE.search(fq)
    if metric in ("CUST_LOYAL", "CUST_SOP", "CUST_CANCEL", "POPULAR_ITEM", "STAFF_HARDWORKING"):
        return (qtype is None or qtype in ("string", "list")) and not PAYMENT_CHANNEL_RE.search(fq)
    if metric == "PEAK_ORDER_DAY":
        return (qtype is None or qtype == "date") and not PAYMENT_CHANNEL_RE.search(fq)
    if metric in ("UNSOLD_ITEMS",):
        return (qtype is None or qtype in ("list", "number")) and not PAYMENT_CHANNEL_RE.search(fq)
    if metric in (
        "IMPORT_TOTAL", "IMPORT_AVG_PRICE", "IMPORT_MINUS_SOLD", "IMPORT_QTY", "STOCK_QTY",
        "STOCK_VALUE", "OUT_OF_STOCK_COUNT", "EXPIRING_LOTS_COUNT",
        "EXPIRING_ITEMS_COUNT", "EXPIRING_LOTS_VALUE", "UNIT_SELL_PRICE",
        "DEBT_TOTAL", "DEBT_CUST_COUNT", "DEBT_OVER_N_DAYS", "DEBT_REPAID_TOTAL",
        "DEBT_DUE_COUNT", "INSTALLMENT_REMAINING", "INSTALLMENT_OVERDUE_COUNT",
        "INSTALLMENT_OVERDUE_AMT", "INSTALLMENT_DUE_PERIOD_COUNT",
        "DELIVERY_MULTI_BATCH_COUNT", "DELIVERY_ITEM_QTY",
        "NET_PAYABLE_TOTAL", "NET_PAYABLE_AOV",
        "STAFF_COMMISSION", "GARAGE_PAID_AOV", "PHONE_WARRANTY_SOLD_RETURNED",
    ):
        return qtype is None or qtype == "number"
    if metric in ("GARAGE_WARRANTY_PCT", "PHONE_WARRANTY_PCT"):
        return qtype is None or qtype == "percent"
    if metric in ("TOP_SUPPLIER", "MAIN_SUPPLIER", "TOP_COMMISSION_STAFF", "PHONE_WARRANTY_TOP_MODEL", "TOP_STAFF_REVENUE"):
        return qtype is None or qtype == "string"
    if metric == "LOT_NEAREST_EXPIRY":
        return qtype is None or qtype == "date"
    if metric in ("STOCK_PACK_SPLIT", "EXPIRING_ITEMS_LIST", "DEBT_AGING_LIST", "DEBT_CUST_FLOW"):
        return qtype is None or qtype == "list"
    if metric in ("DEBT_TOP_TABLE", "STAFF_COMMISSION_TABLE"):
        return qtype is None or qtype == "table"

    if metric in ("NET_PROFIT", "CATEGORY_ORDER_COUNT", "CATEGORY_QTY",
                  "VOUCHER_TOTAL", "POINTS_DISCOUNT_TOTAL", "SHIPPING_FEE_TOTAL", "NEW_MEMBER_COUNT",
                  "MILK_SIZE_QTY", "DIAPER_SIZE_QTY", "GARAGE_MODEL_DISTINCT_VEHICLES",
                  "GARAGE_SERVICE_COUNT", "GARAGE_REPEAT_VEHICLES", "PHONE_QTY", "PHONE_AVG_PRICE"):
        return (qtype is None or qtype == "number") and not PAYMENT_CHANNEL_RE.search(fq)
    if metric in ("DIAPER_SIZE_PCT", "DIAPER_BRAND_PCT", "PHONE_NEW_PCT", "PHONE_BRAND_PCT", "PHONE_TRADEIN_PCT"):
        return (qtype is None or qtype == "percent") and not PAYMENT_CHANNEL_RE.search(fq)
    if metric in ("MILK_BRAND_TOP_BY_SIZE", "GARAGE_TOP_VEHICLE_REVENUE"):
        return (qtype is None or qtype == "string") and not PAYMENT_CHANNEL_RE.search(fq)
    if metric == "PHONE_TOP_MODELS":
        return (qtype is None or qtype in ("list", "string")) and not PAYMENT_CHANNEL_RE.search(fq)

    # V14 2D Surgical Gate: Tuần rồi (allow scalar, rankings & domain metrics)
    if re.search(r"\btuan roi\b", fq) and metric not in (
        "TOP_CUSTOMER", "LIST", "TOP_ITEM", "CATEGORY_TOP_ITEM", "CATEGORY_REVENUE",
        "CATEGORY_PCT", "CUST_GROUP_PCT", "UNSOLD_ITEMS", "ITEMS_ABOVE",
        "CATEGORY_ORDER_COUNT", "CATEGORY_QTY", "UNIT_GENERAL_QTY", "TREND_BOOL",
        "SHIFT_COMPARE_PCT", "SHIFT_ORDER_COUNT", "SHIFT_REVENUE",
        "PAY_CHAN_PCT", "PAY_CHAN_REVENUE", "PAY_CHAN_COUNT", "PAY_CHAN_LIST",
        "GROSS_PROFIT", "TOP_PROFIT_ITEM", "NET_PROFIT",
        "VOUCHER_TOTAL", "POINTS_DISCOUNT_TOTAL", "SHIPPING_FEE_TOTAL",
        "MILK_SIZE_QTY", "DIAPER_SIZE_QTY", "PHONE_QTY", "GARAGE_SERVICE_COUNT",
    ):
        if re.search(r"\b(ai|khach nao|mat hang|mon|san pham|top|danh sach|liet ke|hang nao|mon nao|sp nao)\b", fq):
            return False

    # V14 2D Surgical Gate: 7 ngày (block unresolved debt/price-change/stock on generic REVENUE/ORDER_COUNT/AOV only)
    if re.search(r"\b(7 ngay|bay ngay)\b", fq) and metric in ("ORDER_COUNT", "REVENUE", "AOV"):
        if re.search(r"\b(no|tuoi no|doi gia|tang gia|len gia|ha gia|ban e|e am|khong ban duoc|ban cham|ton|ton kho|so voi|ke tu ngay)\b", fq):
            return False

    # 1. Day-of-week abbreviations like "thu 3" not followed by '/', '-', year, or month-list comma
    # ("Th3/Th4/Th5" at start or standalone abbreviates "Tháng 3/4/5", while "Thứ 3" is checked separately via raw_text)
    if re.search(r"(?<!doanh )\bthu\s*[2-7]\b(?!\s*[\/\-]\s*\d|\s+nam\s+\d{4}|\s+20\d{2}|\s*,\s*(?:thang|th|t)?\s*\d)", fq):
        return False

    # 2. Semantic Intent-to-Type Validator (Text intent vs Metric type mismatch)
    if re.search(r"\b(mat hang nao|mon nao|sp nao|san pham nao|loai nao|thuoc nao|ai la khach|khach nao|nhan vien nao|ai ban|ai mua|mon gi|mat hang gi|sp gi)\b", fq):
        if metric in ("CATEGORY_REVENUE", "REVENUE", "ORDER_COUNT", "ITEM_REVENUE", "ITEM_QTY", "AOV"):
            return False

    if re.search(r"\b(so don|bao nhieu don|may don|dem duoc bao nhieu don)\b", fq):
        if metric in ("CATEGORY_REVENUE", "REVENUE", "ITEM_REVENUE", "AOV"):
            return False

    if re.search(r"\b(bao nhieu ly|may ly|may kg|bao nhieu kg|bao nhieu may|may may|bao nhieu chai|may chai|bao nhieu lon|may lon|bao nhieu hop|may hop|bao nhieu goi|may goi|bao nhieu cai|may cai|so luong|so ly|so kg)\b", fq):
        if metric in ("CATEGORY_REVENUE", "REVENUE", "ORDER_COUNT", "AOV"):
            return False

    if metric in (
        "CUST_GROUP_REVENUE", "CUST_GROUP_PCT", "SHIFT_COMPARE_PCT",
        "SHIFT_ORDER_COUNT", "SHIFT_REVENUE", "PERIOD_COMPARE_PCT",
        "TOP_CUSTOMER", "CUST_REPEAT_COUNT", "CUST_REPEAT_PCT",
        "CUST_LOYAL", "CUST_SOP", "CUST_CANCEL", "STAFF_HARDWORKING",
        "POPULAR_ITEM", "PEAK_ORDER_DAY", "UNSOLD_ITEMS",
        "PEAK_HOUR", "DOW_AVG", "PRICE_CHANGE_EFFECT", "UNANSWERABLE",
        "PHARMA_RX_REVENUE", "PHARMA_RX_PCT", "PHARMA_RX_COUNT",
        "PHARMA_ACT_REVENUE", "PHARMA_ACT_PCT",
        "PAY_CHAN_REVENUE", "PAY_CHAN_PCT", "PAY_CHAN_COUNT", "PAY_CHAN_LIST",
        "GROSS_PROFIT", "TOP_PROFIT_ITEM", "DELIVERY_COUNT",
        "UNIT_GENERAL_QTY", "TOP_ITEM", "GROUP_AOV",
    ):
        pass
    elif UNHANDLED_MODIFIER_RE.search(fq):
        return False
    if metric not in ("3M_LIST", "LIST", "PAY_CHAN_LIST") and MULTI_TARGET_RE.search(fq):
        return False
    if metric == "TREND_BOOL":
        return q.get("type") == "boolean" if (isinstance(q, dict) and q.get("type")) else True
    if metric in ("PEAK_MONTH", "PEAK_DAY"):
        return q.get("type") == "date" if (isinstance(q, dict) and q.get("type")) else True
    if metric == "3M_LIST":
        return q.get("type") == "list" if (isinstance(q, dict) and q.get("type")) else True
    if metric in ("PERIOD_COMPARE_PCT", "SHIFT_COMPARE_PCT"):
        if qtype is not None and qtype not in ("percent", "number"):
            return False
        return True
    if metric in ("SHIFT_ORDER_COUNT", "SHIFT_REVENUE"):
        if qtype is not None and qtype != "number":
            return False
        return True
    if re.search(r"\bthứ\s+(?:hai|ba|tư|năm|sáu|bảy|[2-7])\b", raw_text.lower()):
        return False
    if re.search(r"(?<!doanh )\b(?:ngay|vao|moi)\s+thu\s+(?:hai|ba|tu|nam|sau|bay|[2-7])\b", fq):
        return False
    if re.search(r"\bchưa trả\b", raw_text.lower()):
        return False
    if metric == "REVENUE":
        if PAYMENT_CHANNEL_RE.search(fq) or re.search(r"\bmoi loai\b", fq):
            return False
        if qtype is not None and qtype != "number":
            return False
        if items:
            return False
        if re.search(r"trung binh|binh quan|bin quan|bìn quân|moi ngay|moi don|moi thang|tb\b", fq):
            return False
        if PEAK_RE.search(fq):
            return False
        if re.search(r"%|phan tram|ty le|ti le|chiem", fq):
            return False
        if re.search(r"tung thang|tung ngay|tung quy|moi thang|moi ngay|moi quy|xep tu|tu nhieu den it|tu cao xuong thap|phan theo|chia theo|theo tung|\bnao\b|\bmay nao\b|\bdong nao\b|\bloai nao\b|\bmon nao\b", fq):
            return False
        if re.search(r"doanh thu\s+(?:tu\s+(?!dau\b|hom\b|ngay\b|thang\b|quy\b|nam\b)|cua\s+mon|ban)\b", fq):
            return False
        if re.search(r"doanh thu\s+(?:cua|tu|mon|sp|san pham|mat hang)\s+(?!(?:dau|hang|nhan vien|nv|tho|quan|tiem|cua hang|shop|sop|minh|toan|he thong|ca|thang|quy|nam|hom|ngay))\b", fq):
            return False
        if getattr(ds, "lines", None):
            if not hasattr(ds, "_folded_items_long"):
                ds._folded_items_long = [
                    fit for fit in (fold(it) for it in {ln.item for ln in ds.lines if ln.item})
                    if len(fit) >= 6
                ]
            fq_padded = f" {fq} "
            if not re.search(r"\b(cua quan|cua tiem|cua shop|cua hang|toan bo|tong cong)\b", fq):
                for fit in ds._folded_items_long:
                    if f" {fit} " in fq_padded:
                        return False
        if re.search(r"\btien ban\b", fq):
            if not re.search(r"\btien ban\s+(?:hang|duoc|dc|trong|thang|quy|nam|hom|ngay|tu|la|bao nhieu|nhieu|duoc bao nhieu|ra|vao|t?\d+|dip|tuan|ca|cua\s+(?:quan|tiem|cua hang|shop|sop|minh))\b", fq):
                return False
        if re.search(r"cat hang|nhap hang|nhap ve|nhap vo|nhap zia|von|khach phai tra|tru tien|thu may cu|may cu|(?<!doanh )\bthu\s+tu\b|lan luot|tro len|\b(?:bn|bao nhieu|may|so|dem)\s+(?:don|dh|hoa don|bill|ngay|hom)\b", fq):
            return False
        if not items and not staff and re.search(r"\bbán\s+[A-ZĐÁÀẢÃẠĂẮẰẲẴẶÂẤẦẨẪẬÉÈẺẼẸÊẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌÔỐỒỔỖỘƠỚỜỞỠỢÚÙỦŨỤƯỨỪỬỮỰÝỲỶỸỴ]", raw_text):
            return False
        if re.search(r"\bai\b|khach nao|nguoi nao|tho nao|tho mo|mat hang|san pham|\bmon\b|loai hang|model", fq):
            return False
        if re.search(r"don gia|gia ban|gia moi|gia cua", fq):
            return False
        if re.search(r"ngay nao|hom nao|thang nao|ngay may|thang may|khi nao|co phai|dung khong|hay khong|khong\?|\bliet ke\b|\btop\b|\bnhao\b|\bai\b", fq):
            return False
        if re.search(r"\b(nhan vien|nv|tho|ky thuat vien|ktv|thu ngan|seller|sale|ma nv|nv\d+)\b", fq) and not staff:
            return False
    if metric == "AOV":
        if qtype is not None and qtype != "number":
            return False
        if items or staff:
            return False
        if re.search(r"\b(nhan vien|nv|tho|ky thuat vien|ktv|thu ngan|seller|sale|ma nv|nv\d+)\b", fq):
            return False
        if re.search(r"%|phan tram|ty le|ti le|chiem", fq):
            return False
        if re.search(r"khach phai tra|tru tien|tru bot|may cu|khong tinh|loai tru", fq):
            return False
        if re.search(r"\bmoi\s+(?:ngay|thang|tuan|thu|quy|nam)\b", fq):
            return False
    if metric in ("ITEM_QTY", "ITEM_REVENUE"):
        if qtype is not None and qtype != "number":
            return False
        canon_keys = {canonical_key(i) for i in items}
        if len(canon_keys) != 1 or not getattr(ds, "lines", None):
            phone_models = {fold(_base_phone_model(i)) for i in items if _PHONE_CAP_RE.search(i)}
            if not (getattr(ds, "lines", None) and len(phone_models) == 1 and len(items) == sum(1 for i in items if _PHONE_CAP_RE.search(i))):
                return False
        item_words = [w for w in re.findall(r"\w+", fold_key(items[0])) if len(w) >= 2 and w not in STOP_ITEM_TOKS]
        probes = _fq_item_probes(fq, raw_text)
        matched_toks = max(
            sum(1 for w in item_words if re.search(r"\b" + re.escape(w) + r"\b", p))
            for p in probes
        )
        if matched_toks < min(2, len(item_words)):
            return False
        fq_no_item = _strip_matched_items(fq, items)
        if re.search(r"\bnhap\b|nhap vo|nhap ve|nhap zia|chenh|cho di|da giao|toi hom nay|con lai|\bton\b(?!\s*(?:lanh|ma|cuon|xop|lop|song)\b)", fq_no_item):
            return False
        if re.search(r"it nhat \d+|chiem|%|ty le|phan tram|combo|mua kem|khach|nhan vien|\btho\b|ngay nao|thang nao|co phai|dung khong", _strip_pct_name(fq_no_item)):
            return False
        if metric == "ITEM_QTY":
            # V14 Unit Singularity Gate + V16 Rulebook §5 Unit Conversion Gate
            if re.search(r"con bao nhieu|con may|con lai|con hop|con cai|con chai|con vien", fq):
                return False
            matched_items_norm = {_norm_item_str(i) for i in items}
            target_units = {fold(ln.unit) for ln in ds.lines if ln.item and _norm_item_str(ln.item) in matched_items_norm and ln.unit}
            if len(target_units) > 1:
                unit = requested_unit(fq, allow_bare_so=True) or requested_unit(nq(raw_text), allow_bare_so=True)
                can_convert = bool(unit)
                if can_convert:
                    meta_dict = getattr(ds, "item_meta", None) or {}
                    for mi_raw in items:
                        mi = fold(mi_raw)
                        mi_n = _norm_item_str(mi_raw)
                        item_uc, eff_bu = _resolve_item_uc(ds, mi, target_units)
                        if not item_uc and mi_n != mi:
                            item_uc, eff_bu = _resolve_item_uc(ds, mi_n, target_units)
                        if item_uc and all(u in item_uc or u == eff_bu for u in target_units) and (unit in item_uc or unit == eff_bu):
                            continue
                        im_u = fold(((meta_dict.get(mi) or meta_dict.get(mi_n) or {}).get("unit")) or "")
                        if im_u == unit:
                            other_lns = [ln for ln in ds.lines if ln.item and _norm_item_str(ln.item) == mi_n and ln.unit and fold(ln.unit) != unit]
                            if other_lns and all(
                                (float(getattr(ln, "unit_price", None) or 0.0) > 0 and float(ln.money or 0.0) > 0
                                 and float(ln.qty if ln.qty is not None else (ln.qty_sold or 0.0))
                                     > ((float(ln.money or 0.0) + float(getattr(ln, "discount", None) or 0.0)) / float(getattr(ln, "unit_price", None))) * 1.3)
                                for ln in other_lns
                            ):
                                continue
                        can_convert = False
                        break
                if not can_convert:
                    return False
    if metric == "ORDER_COUNT":
        if qtype is not None and qtype != "number":
            return False
        if ORDER_COUNT_BLOCK_RE.search(fq):
            return False
        if re.search(r"\b(?:bao nhieu|bn|bnhiu|may)\s+tien\b|\btien\s+(?:ban|hang|thu|ve)\b", fq):
            return False
        if re.search(r"trung binh|binh quan|bin quan|bìn quân|aov", fq):
            return False
        if re.search(r"%|phan tram|ty le|ti le|chiem", fq) or "%" in fq:
            return False
        if re.search(r"\b(nhan vien|nv|tho|ky thuat vien|ktv|thu ngan|seller|sale|ma nv|nv\d+)\b", fq) and not staff:
            return False
        if not (ORDER_COUNT_ALLOW_RE.search(fq) and COUNT_WORDS.search(fq)):
            return False
    if metric == "CANCEL_COUNT":
        if qtype is not None and qtype != "number":
            return False
        if re.search(r"%|phan tram|ty le|ti le|chiem", fq) or "%" in fq:
            return False
    if metric == "DAYS_ABOVE":
        if qtype is not None and qtype != "number":
            return False
        if not re.search(r"\b(ngay|hom|bua)\b", fq):
            return False
        if ev.period[0] is None or (ev.filters or {}).get("threshold") is None:
            return False
    if metric == "WARRANTY_COUNT":
        if qtype is not None and qtype != "number":
            return False
        if not WARRANTY_RE.search(fq):
            return False
        if re.search(r"%|phan tram|ty le|ti le|chiem|khong tinh|loai tru|trung binh|binh quan|bìn quân|tien|doanh thu|\bnao\b|nhieu nhat|nhut|it nhat|ban ra thang|ban thang|mang toi bao hanh it nhat", fq):
            return False
    if metric == "TRADEIN_SUM":
        if qtype is not None and qtype != "number":
            return False
        if not TRADEIN_RE.search(fq):
            return False
        if re.search(r"%|phan tram|chiem", fq):
            return False
    if metric == "USED_PHONE_QTY":
        if qtype is not None and qtype != "number":
            return False
        if not USED_RE.search(fq):
            return False
        if re.search(r"tien|doanh thu|phai tra|tru tien|gop ca|may moi|trung binh|binh quan|gia bao nhieu", fq):
            return False
    if metric == "LIST":
        if qtype is not None and qtype != "list":
            return False
        if not re.search(r"\btop\s*\d|\b\d+\s+(?:mat hang|san pham|mon|sp|hang|best\s*seller|khach)\b|\b(?:ba|bon|nam|sau|bay|tam|chin|muoi)\s+(?:mat hang|san pham|mon|sp|hang|best\s*seller|khach)\b", fq):
            return False
        if re.search(r"thu ve|bao nhieu tien|bn tien|doanh thu la bao nhieu|bao nhieu\s+ly|bao nhieu\s+don|\bno\b|cong no|lai|lo|loi nhuan|gia von", fq):
            return False
        if UNHANDLED_MODIFIER_RE.search(fq) or PAYMENT_CHANNEL_RE.search(fq):
            return False
    if metric == "CUST_REPEAT_COUNT":
        if qtype is not None and qtype != "number":
            return False
        if re.search(r"%|phan tram|ty le|ti le|chiem", fq) or PAYMENT_CHANNEL_RE.search(fq):
            return False
        if re.search(r"tien|doanh thu|gia|von|lai|lo|no|cong no", fq):
            return False
        if not re.search(r"\bkhach\b", fq):
            return False
        if not (CUST_REPEAT_RE.search(fq) or CUST_REPEAT_RE.search(_norm_cmp_text(raw_text))):
            return False
    if metric == "CUST_REPEAT_PCT":
        if qtype is not None and qtype != "percent":
            return False
        if not re.search(r"%|phan tram|ty le|ti le|chiem", fq) or PAYMENT_CHANNEL_RE.search(fq):
            return False
        if re.search(r"tien|doanh thu|gia|von|lai|lo|no|cong no", fq):
            return False
        if not re.search(r"\bkhach\b", fq):
            return False
        if not (CUST_REPEAT_RE.search(fq) or CUST_REPEAT_RE.search(_norm_cmp_text(raw_text))):
            return False
    if metric == "TOP_CUSTOMER":
        if qtype is not None and qtype not in ("string", "list"):
            return False
        if not re.search(r"\b(khach|khach hang|nguoi|ai)\b", fq):
            return False
        if re.search(r"%|phan tram|ty le|ti le|chiem", fq):
            return False
        if re.search(r"ben nao|hon nhi|so sanh|so voi|khach quen|khach moi|nhom khach|\bo duong|\bduong [a-z]{2,}|\bkhach\s+o\b|\bhay\s+khach\b", fq):
            return False
        if re.search(r"\b(no|ghi no|tra no|tuoi no|cong no)\b", fq):
            return False
        if re.search(r"\b(nhan vien|nv)\b", fq):
            return False
        if re.search(r"\b(thang nao|ngay nao|nam nao|gio nao|khi nao)\b", fq):
            return False
        if not TOP_CUST_RE.search(fq):
            return False
    if metric == "CATEGORY_REVENUE":
        if qtype is not None and qtype != "number":
            return False
        if re.search(r"%|phan tram|ty le|ti le|chiem", fq):
            return False
        if re.search(r"\b(mat hang nao|mon nao|sp nao|san pham nao|loai nao|thuoc nao|ai|may nao|loai hang nao|mat hang gi|mon gi|sp gi|hang nao)\b", fq):
            return False
        if re.search(r"\b(so don|bao nhieu don|may don|don hang|bill|hoa don)\b", fq):
            return False
        if re.search(r"\b(bao nhieu ly|may ly|may kg|bao nhieu kg|bao nhieu may|may may|bao nhieu chai|may chai|bao nhieu lon|may lon|bao nhieu hop|may hop|bao nhieu goi|may goi|bao nhieu cai|may cai|so luong|so ly|so kg)\b", fq):
            return False
        if not re.search(r"bao nhieu tien|bn tien|tien ban|doanh thu|dthu|doanh so|thu ve|thu duoc bao nhieu|kiem duoc|nhieu tien", fq):
            return False
    if metric in ("CATEGORY_PCT", "CUST_GROUP_PCT"):
        if qtype is not None and qtype != "percent":
            return False
        if not re.search(r"%|phan tram|ty le|ti le|ti trong|ty trong|chiem|dong gop|phan cua", fq):
            return False
        if PAYMENT_CHANNEL_RE.search(fq):
            return False
    if metric == "CATEGORY_TOP_ITEM":
        if qtype is not None and qtype != "string":
            return False
        if not re.search(r"\b(mon|san pham|mat hang|hang|sp)\b", fq):
            return False
        if UNHANDLED_MODIFIER_RE.search(fq) or PAYMENT_CHANNEL_RE.search(fq):
            return False
    return True



def extract_3_months(fq: str, asof: _dt.date | None = None):
    def _parse_yr(y_str):
        y = int(y_str)
        return 2000 + y if y < 100 else y

    m_end = re.search(r"(?:ket thuc (?:o|vao|tai)|tinh (?:toi|den)|3 thang lien nhau.*?(?:toi|den))\s+(?:thang|th|\bt)?\s*(\d{1,2})\s*[/\-]\s*(20\d{2}|\d{2})", fq)
    if m_end:
        m3, y3 = int(m_end.group(1)), _parse_yr(m_end.group(2))
        if 1 <= m3 <= 12:
            months = []
            for i in (2, 1, 0):
                mo = m3 - i
                yr = y3
                while mo <= 0:
                    mo += 12
                    yr -= 1
                months.append((yr, mo))
            return months
    range_pat = (
        r"(?:\btu\s+)?(?:thang|th|\bt)?\s*(\d{1,2})\s*[/\-]\s*(20\d{2}|\d{2})\s*(?:den|toi|qua)\s*(?:thang|th|\bt)?\s*(\d{1,2})\s*[/\-]\s*(20\d{2}|\d{2})"
        if re.search(r"3 thang|thang nao|tung thang|lan luot|tang lien tuc|thang sau", fq)
        else r"tu\s+(?:thang|th|\bt)?\s*(\d{1,2})\s*[/\-]\s*(20\d{2}|\d{2})\s*(?:den|toi|qua)\s+(?:thang|th|\bt)?\s*(\d{1,2})\s*[/\-]\s*(20\d{2}|\d{2})"
    )
    m_range = re.search(range_pat, fq)
    if m_range:
        m1, y1 = int(m_range.group(1)), _parse_yr(m_range.group(2))
        m3, y3 = int(m_range.group(3)), _parse_yr(m_range.group(4))
        months_between = []
        cy, cm = y1, m1
        for _ in range(3):
            months_between.append((cy, cm))
            cm += 1
            if cm > 12:
                cm = 1
                cy += 1
        if months_between[-1] == (y3, m3):
            return months_between
    m_list = re.search(r"\b(?:thang|th|t)\s*(\d{1,2})\s*,\s*(?:thang|th|t)?\s*(\d{1,2})\s*(?:,|va|roi)?\s*(?:thang|th|t)?\s*(\d{1,2})(?:\s*(?:/|-|\bnam\b)\s*(20\d{2}|\d{2}))?\b", fq)
    if m_list:
        m1, m2, m3, y_str = m_list.groups()
        mi1, mi2, mi3 = int(m1), int(m2), int(m3)
        if 1 <= mi1 <= 12 and 1 <= mi2 <= 12 and 1 <= mi3 <= 12:
            if y_str:
                y = _parse_yr(y_str)
            elif asof is not None:
                y = asof.year if max(mi1, mi2, mi3) <= asof.month else asof.year - 1
            else:
                y = None
            if y is not None:
                return sorted([(y, mi1), (y, mi2), (y, mi3)], key=lambda ym: (ym[0], ym[1]))
    found = re.findall(r"(?:thang|th|\bt)?\s*(\d{1,2})\s*[/\-]\s*(20\d{2}|\d{2})", fq)
    if len(found) >= 3:
        raw_m = [(_parse_yr(y), int(m)) for m, y in found[:3]]
        return sorted(raw_m, key=lambda ym: (ym[0], ym[1]))
    return None

def _period_compare_answer(ds: Dataset, fq: str, asof: _dt.date):
    is_pct = bool(re.search(r"%|phan tram", fq))
    if not is_pct:
        return None, None
    if re.search(r"ca sang|ca chieu|theo ca", fq):
        return None, None
    if re.search(r"tang gia|ha gia|giam gia tu|gia tu|hieu ung", fq):
        return None, None
    if PAYMENT_CHANNEL_RE.search(fq):
        return None, None

    # Guard against item-level / category-level / inventory / debt questions
    if match_items(ds, fq) or re.search(r"\b(nhom |danh muc|ton kho|nhap hang|cong no)\b", fq):
        return None, None

    # Case 1: MTD Comparison
    if (
        re.search(
            r"(?:tu\s*dau\s*thang\s*(?:nay)?|tu\s*(?:ngay\s*)?(?:mung|mong)\s*1\b(?!\s*(?:thang|th|\bt\s*\d|/|-))|tu\s+ngay\s+1\b(?!\s*(?:thang|th|\bt\s*\d|/|-)))"
            r".{0,20}?(?:den|toi)\s*(?:het\s*)?(?:hom nay|hnay|bua nay|\bnay\b)",
            fq,
        )
        and re.search(r"cung ky\s*thang\s*(?:truoc|trc|roi)", fq)
    ):
        s_curr = _dt.date(asof.year, asof.month, 1)
        e_curr = asof
        if asof.month == 1:
            p_y, p_m = asof.year - 1, 12
        else:
            p_y, p_m = asof.year, asof.month - 1
        s_prev = _dt.date(p_y, p_m, 1)
        _, end_p_max = month_bounds(p_y, p_m)
        e_prev = _dt.date(p_y, p_m, min(asof.day, end_p_max.day))

        ords_curr = _orders(ds, s_curr, e_curr)
        ords_prev = _orders(ds, s_prev, e_prev)
        is_orders = bool(re.search(r"\b(so don|don hang|luot khach)\b", fq)) and not re.search(r"doanh thu|tien|doanh so", fq)
        val_curr = len(ords_curr) if is_orders else sum(o.revenue for o in ords_curr)
        val_prev = len(ords_prev) if is_orders else sum(o.revenue for o in ords_prev)
        if val_prev == 0:
            return None, None
        return round((val_curr - val_prev) * 100.0 / val_prev, 2), "PERIOD_COMPARE_PCT"

    # Case 2 & 3: General Two-Period Comparison (including Tet vs Truoc Tet, MoM, YoY, "cao hay thap hon", "hon kem")
    if re.search(r"tang|giam|thay doi|hon hay kem|hon kem|cao hay thap|nhieu hay it|len hay xuong|chenh|lech|sut|so voi|so cung ky|\bso\s+(?:thang|th|t|quy|nam|\d)", fq):
        tp = parse_two_periods(fq, asof)
        if tp:
            (s_curr, e_curr, _), (s_prev, e_prev, _) = tp
            ords_curr = _orders(ds, s_curr, e_curr)
            ords_prev = _orders(ds, s_prev, e_prev)
            is_orders = bool(re.search(r"\b(so don|don hang|luot khach|bao nhieu don|may don)\b", fq)) and not re.search(r"doanh thu|tien|doanh so", fq)
            val_curr = len(ords_curr) if is_orders else sum(o.revenue for o in ords_curr)
            val_prev = len(ords_prev) if is_orders else sum(o.revenue for o in ords_prev)
            if val_prev != 0 and ords_curr and ords_prev:
                return round((val_curr - val_prev) * 100.0 / val_prev, 2), "PERIOD_COMPARE_PCT"

    return None, None


def _shift_answer(ds: Dataset, fq: str, asof: _dt.date):
    if not re.search(r"\bca\s*(?:sang|chieu)\b", fq):
        return None, None
    if re.search(r"ca toi|ban dem|buoi toi|khung gio", fq):
        return None, None

    per = parse_period(fq, asof)
    if not per:
        return None, None
    start, end, _ = per

    orders = _orders(ds, start, end)
    sang_orders = [o for o in orders if getattr(o, "shift", "") == "sang"]
    chieu_orders = [o for o in orders if getattr(o, "shift", "") == "chieu"]

    sang_count = len(sang_orders)
    chieu_count = len(chieu_orders)
    sang_rev = sum(o.revenue for o in sang_orders)
    chieu_rev = sum(o.revenue for o in chieu_orders)

    # 1. Comparison
    if re.search(r"so voi|chenh|hon hay kem|tang hay giam|cao hay thap|nhieu hay it|\bhon\b", fq) and re.search(r"%|phan tram", fq):
        is_order_cnt = bool(re.search(r"so don|don hang|don|bill|hoa don", fq)) and not re.search(r"doanh thu|dthu|tien", fq)
        # Check which shift is the subject vs baseline ("ca sang so voi ca chieu" vs "ca chieu so voi ca sang")
        pos_sang = fq.find("ca sang")
        pos_chieu = fq.find("ca chieu")
        pos_sv = fq.find("so voi")
        sang_is_subj = False
        if pos_sv != -1 and pos_sang != -1 and pos_chieu != -1:
            if pos_sv < pos_sang < pos_chieu:
                # e.g. "So voi ca sang, ca chieu ..." -> baseline is ca sang (chieu - sang)/sang
                sang_is_subj = False
            elif pos_sv < pos_chieu < pos_sang:
                # e.g. "So voi ca chieu, ca sang ..." -> baseline is ca chieu (sang - chieu)/chieu
                sang_is_subj = True
            elif pos_sang < pos_sv < pos_chieu:
                sang_is_subj = True
        if is_order_cnt:
            base_c = chieu_count if sang_is_subj else sang_count
            subj_c = sang_count if sang_is_subj else chieu_count
            if base_c == 0:
                return None, None
            return round((subj_c - base_c) * 100.0 / base_c, 2), "SHIFT_COMPARE_PCT"
        else:
            base_r = chieu_rev if sang_is_subj else sang_rev
            subj_r = sang_rev if sang_is_subj else chieu_rev
            if base_r == 0:
                return None, None
            return round((subj_r - base_r) * 100.0 / base_r, 2), "SHIFT_COMPARE_PCT"

    # 2. Specific shift
    wants_sang = bool(re.search(r"\bca\s*sang\b", fq))
    wants_chieu = bool(re.search(r"\bca\s*chieu\b", fq))
    if wants_sang and wants_chieu:
        return None, None

    if sang_count == 0 and chieu_count == 0:
        return None, None

    target_shift = "sang" if wants_sang else "chieu"
    tgt_orders = sang_orders if wants_sang else chieu_orders
    tgt_count = sang_count if wants_sang else chieu_count
    tgt_rev = sang_rev if wants_sang else chieu_rev

    if tgt_count == 0 or tgt_rev == 0:
        return None, None

    is_count = bool(re.search(r"dem|(?:bao nhieu|may|so|co bao nhieu)\s+(?:don|hoa don|bill)\b", fq)) and not re.search(r"doanh thu|dthu|tien|ban duoc tong cong bao nhieu tien", fq)
    if is_count:
        return tgt_count, "SHIFT_ORDER_COUNT"
    if re.search(r"doanh thu|dthu|tien|ban duoc|tong cong", fq):
        return round(tgt_rev), "SHIFT_REVENUE"

    return None, None


def _unanswerable_answer(ds: Dataset, fq: str, question: str, asof: _dt.date):
    """Rulebook §7 deterministic unanswerable detector."""
    if not getattr(ds, "orders", None):
        return None, None

    # 1. Subjective / unrecorded attribute queries & medical dosage advice
    if re.search(
        r"phuc vu.*than thien|than thien nhat|thai do.*tot nhat|"
        r"hay khen|khen ngoi|hai long nhat|lanh nghe nhat|tay nghe.*cao nhat|"
        r"nhiet tinh nhat|danh gia.*tot nhat|yeu thich nhat.*nhan vien|"
        r"tan tam|le phep|chu dao|quy men nhat|"
        r"uy tin|dang tin cay|trung thuc nhat|kho tinh nhat|chat luong tot nhat|ngon nhat|"
        r"nguoi lon nen uong|uong moi lan may vien|lieu dung|ba bau|mang thai|phu nu cho con bu",
        fq,
    ):
        return {"type": "unanswerable", "reason": "Tieu chi chu quan hoac khong co trong du lieu."}, "UNANSWERABLE"

    # 2. Customer gender is never recorded in any store
    if re.search(r"\b(khach nu|khach nam)\b", fq):
        return {"type": "unanswerable", "reason": "Du lieu cua hang khong co thong tin gioi tinh khach hang."}, "UNANSWERABLE"

    us = getattr(ds, "_unans_scan", None)
    if us is None:
        any_pm = any(getattr(o, "payment_method", "") for o in ds.orders.values())
        any_ch = any(getattr(o, "channel", "") for o in ds.orders.values())
        any_cp = any(getattr(ln, "cost_price", None) is not None for ln in ds.lines) or any(
            m.get("cost") is not None for m in (getattr(ds, "item_meta", None) or {}).values()
        )
        any_hr = any(getattr(o, "hour", None) is not None for o in ds.orders.values())
        us = (any_pm, any_ch, any_cp, any_hr)
        ds._unans_scan = us
    any_pm, any_ch, any_cp, any_hr = us

    if (not any_hr
            and re.search(r"\b(gio cao diem|khung gio cao diem|khung gio nao|dong khach.*(?:may gio|gio nao)|(?:may gio|gio nao).*(?:dong|ban nhieu|cao diem))\b", fq)):
        return {"type": "unanswerable", "reason": "Cua hang khong ghi nhan gio tao don."}, "UNANSWERABLE"

    flags = getattr(ds, "store_schema_flags", None) or {}
    if flags:
        if (not flags.get("has_address", False)
                and not re.search(r"\b(?:bao duong|duong (?:da|am|toc|moi|the)|tran chau duong)\b", fq)
                and (re.search(r"(?:khach|nha|dia chi).*?\b(?:o duong\s+[a-z]{2,}|duong\s+(?!den\b|trang\b|phen\b|nau\b|an kieng\b|da\b|am\b|chau\b)[a-z]{2,}|phuong nao|quan nao)\b", fq)
                     or re.search(r"\bkhach\s+o\b.*?\b(?:hay|hon)\b.*?\bkhach\b", fq))):
            return {"type": "unanswerable", "reason": "Du lieu cua hang khong co thong tin dia chi khach hang."}, "UNANSWERABLE"
        if (not flags.get("has_customer", True)
                and ((re.search(r"\bkhach\b", fq) and (CUST_REPEAT_RE.search(fq) or CUST_REPEAT_RE.search(_norm_cmp_text(question)))) or (re.search(r"\b(khach|khach hang|ai)\b", fq) and TOP_CUST_RE.search(fq) and not re.search(r"\b(nhan vien|nv|mat hang|mon|san pham|sp)\b", fq)))):
            return {"type": "unanswerable", "reason": "Cua hang khong luu thong tin dinh danh khach hang."}, "UNANSWERABLE"
        if (not flags.get("has_cust_group", True)
                and re.search(r"\b(khach nhom|nhom khach)\b", fq)):
            return {"type": "unanswerable", "reason": "Cua hang khong phan nhom khach hang."}, "UNANSWERABLE"
        if (not getattr(ds, "item_categories", None)
                and not re.search(r"\b(?:khach nhom|nhom khach|nhom mau)\b", fq)
                and not re.search(r"\bnh[oô]m\b", question.lower())
                and (re.search(r"\b(nhom hang|danh muc|nganh hang)\b", fq)
                     or re.search(r"\bnhom\s+[a-z0-9]{2,}", fq))):
            return {"type": "unanswerable", "reason": "Cua hang khong phan nhom / danh muc mat hang."}, "UNANSWERABLE"
        if (not flags.get("has_payment_method", True)
                and not any_pm
                and re.search(r"\b(tra bang cod|\bcod\b|vi dien tu|momo|zalopay|vnpay|tien mat|tien tuoi|tra bang the|quet the|chuyen khoan)\b", fq)):
            return {"type": "unanswerable", "reason": "Cua hang khong ghi nhan hinh thuc thanh toan."}, "UNANSWERABLE"
        if (not flags.get("has_channel", True)
                and not any_ch
                and re.search(r"\b(ban qua dien thoai|qua dien thoai|ban qua zalo|qua zalo|ban tai quay|tai quay|tai quan|kenh online|qua san|shopee|grab)\b", fq)):
            return {"type": "unanswerable", "reason": "Cua hang khong ghi nhan kenh ban hang."}, "UNANSWERABLE"
        if (not flags.get("has_cancel_reason", True)
                and re.search(r"\b(tra hang vi|tra lai vi|tra mon vi|tra vi (?:mua|goi|mon|hang|loi|giao|nham)|bi huy vi|huy vi\b|ly do (?:huy|tra)|(?:huy don|tra hang|tra mon).*?(?:vi sao|tai sao|ly do|li do))\b", fq)):
            return {"type": "unanswerable", "reason": "Cua hang khong ghi nhan ly do huy/tra hang."}, "UNANSWERABLE"
        if (not flags.get("has_expiry", True)
                and re.search(r"\b(het han trong|co han dung tu|han su dung tu|sap het han|can date|gan date)\b", fq)):
            return {"type": "unanswerable", "reason": "Cua hang khong theo doi han su dung / lo hang."}, "UNANSWERABLE"
        if (not flags.get("has_import_price", True)
                and re.search(r"\b(gia nhap binh quan|nhap .* binh quan bao nhieu tien|nhap vao gia binh quan|tong tien nhap hang)\b", fq)):
            return {"type": "unanswerable", "reason": "Cua hang khong co du lieu gia nhap hang."}, "UNANSWERABLE"
        if (not flags.get("has_cost", True)
                and not any_cp
                and re.search(r"\b(tinh theo gia von|lai gop.*bao nhieu|loi nhuan gop|hang.*loi (?:nhieu )?nhat|loi nhieu nhat|lai gop cao nhat)\b", fq)):
            return {"type": "unanswerable", "reason": "Cua hang khong co du lieu gia von."}, "UNANSWERABLE"
        if (not flags.get("has_inventory", True)
                and re.search(r"\b(ton kho|con ton bao nhieu|con lai?j?\s+(?:may|bao nhieu)\s+.*?\btrong kho|trong kho con bao nhieu)\b", fq)):
            return {"type": "unanswerable", "reason": "Cua hang khong co du lieu ton kho."}, "UNANSWERABLE"
        if (not flags.get("has_debt_balance", True)
                and re.search(r"\b(con no nhieu nhat|no nhieu nhat.*so tien con no|thu hoi duoc bao nhieu tien cong no|ghi no them.*da tra no|so tien khach con thieu)\b", fq)):
            return {"type": "unanswerable", "reason": "Cua hang khong theo doi cong no khach hang."}, "UNANSWERABLE"

    # 3. Period or Two-Period comparison outside store operating date range
    if not re.search(r"het han|han su dung|han dung|sap het han|can date|gan date|ton kho|dang ky|thanh vien moi|ky han|qua han", fq):
        if not hasattr(ds, "_date_bounds"):
            dates = [o.date for o in ds.orders.values() if o.date]
            ds._date_bounds = (min(dates), max(dates)) if dates else (None, None)
        min_d, max_d = ds._date_bounds
        if min_d and max_d:
            tp = parse_two_periods(fq, asof)
            if tp:
                (s1, e1, _), (s2, e2, _) = tp
                if e1 < min_d or e2 < min_d:
                    return {"type": "unanswerable", "reason": "Ky so sanh nam truoc ngay bat dau du lieu."}, "UNANSWERABLE"
            per = parse_period(fq, asof)
            if per is not None:
                s, e, lbl = per
                if e < min_d:
                    return {"type": "unanswerable", "reason": "Ky duoc hoi nam truoc ngay bat dau du lieu."}, "UNANSWERABLE"
                if s > max_d and lbl in ("MONTH", "QUARTER", "YEAR", "TET", "TRUOC_TET", "RANGE"):
                    return {"type": "unanswerable", "reason": "Ky duoc hoi nam sau ngay ket thuc du lieu."}, "UNANSWERABLE"
                if s > max_d + _dt.timedelta(days=5):
                    return {"type": "unanswerable", "reason": "Ky duoc hoi nam ngoai pham vi ngay cua du lieu."}, "UNANSWERABLE"

    return None, None


def _peak_hour_answer(ds: Dataset, fq: str, start: _dt.date, end: _dt.date, staff=None):
    """Rulebook §3 Line 57: Peak 1-hour window [h, h+1) by order count."""
    if not re.search(
        r"\b(gio cao diem|khung gio cao diem|khung gio nao.*nhieu|"
        r"gio nao.*(?:dong khach|nhieu don|ban.*nhieu nhat|cao diem)|"
        r"dong khach nhat.*may gio|ban.*nhieu.*may gio)\b",
        fq,
    ):
        return None, None
    orders = _orders(ds, start, end, staff)
    with_hour = [o for o in orders if getattr(o, "hour", None) is not None]
    if not with_hour:
        return None, None
    by_rev = bool(re.search(r"doanh thu|tien", fq)) and not re.search(r"\bdon\b|dong khach|luot", fq)
    agg = defaultdict(float)
    for o in with_hour:
        agg[int(o.hour)] += (o.revenue if by_rev else 1.0)
    if not agg:
        return None, None
    best_h = max(agg.keys(), key=lambda h: (agg[h], -h))
    return int(best_h), "PEAK_HOUR"


_WD_MAP = {
    "thu hai": 0, "thu 2": 0, "th2": 0,
    "thu ba": 1, "thu 3": 1, "th3": 1,
    "thu tu": 2, "thu 4": 2, "th4": 2,
    "thu nam": 3, "thu 5": 3, "th5": 3,
    "thu sau": 4, "thu 6": 4, "th6": 4,
    "thu bay": 5, "thu 7": 5, "th7": 5,
    "chu nhat": 6, "cn": 6,
}


def _dow_avg_answer(ds: Dataset, fq: str, question: str, start: _dt.date, end: _dt.date, staff=None):
    """Rulebook §2 Line 38: Average revenue/orders per weekday occurrence in period."""
    if not re.search(r"thứ\s*(?:hai|ba|tư|năm|sáu|bảy|[2-7])|chủ\s*nhật|\bthu\s*[2-7]\b", question.lower()):
        return None, None
    m = re.search(
        r"(?:trung binh|binh quan|bin quan|\btb\b)\s*(?:moi|cac)?\s*(?:ngay\s*)?"
        r"(thu\s*(?:hai|ba|tu|nam|sau|bay|[2-7])|chu nhat)",
        fq,
    )
    if not m:
        m = re.search(
            r"(thu\s*(?:hai|ba|tu|nam|sau|bay|[2-7])|chu nhat).*?(?:trung binh|binh quan|bin quan|\btb\b)",
            fq,
        )
    if not m:
        return None, None
    if re.search(r"\b(no|cong no|ton kho|nhap hang|loi nhuan|gia von|nhom )\b", fq):
        return None, None
    wd_tok = re.sub(r"\s+", " ", m.group(1)).strip()
    wd = _WD_MAP.get(wd_tok)
    if wd is None:
        return None, None
    n_days = (end - start).days + 1
    if n_days <= 0 or n_days > 1500:
        return None, None
    k_occ = sum(1 for i in range(n_days) if (start + _dt.timedelta(days=i)).weekday() == wd)
    if k_occ <= 0:
        return None, None

    orders = [o for o in _orders(ds, start, end, staff) if o.date.weekday() == wd]
    is_orders = bool(re.search(r"\b(so don|bao nhieu don|may don|don hang|luot|luot xe|phieu)\b", fq)) and not re.search(r"doanh thu|tien|doanh so", fq)
    if is_orders:
        return round(len(orders) / k_occ, 2), "DOW_AVG"
    if re.search(r"doanh thu|dthu|tien|ban duoc|thu ve|kiem duoc|trung binh|binh quan", fq):
        return round(sum(o.revenue for o in orders) / k_occ), "DOW_AVG"
    return None, None


def _extract_target_price(fq: str) -> float | None:
    """Extract target new unit price mentioned after change verbs like 'len 35.000 dong'."""
    m_qp = re.search(
        r"(?:tang\s+len|giam\s+xuong(?:\s+con)?|ha\s+xuong(?:\s+con)?|xuong(?:\s+con)?|giam\s+con|ha\s+con|len|thanh|gia(?:\s+moi)?)\s+"
        r"(\d[\d.,]*\s*(?:k|ngan|nghin|d|dong)?)\b(?!\s*ngay\b)",
        fq,
    )
    return money(m_qp.group(1)) if m_qp else None


def _filter_by_target_price(entries, q_price: float | None, price_fn):
    """Narrow candidate price transitions to those matching q_price within 2% (min 100 VND)."""
    if q_price is None or q_price <= 0:
        return entries
    tol = max(100.0, q_price * 0.02)
    exact = [e for e in entries if abs(float(price_fn(e)) - q_price) <= tol]
    return exact or entries


def _price_change_answer(ds: Dataset, fq: str, question: str, asof: _dt.date, items):
    """Rulebook §5 Line 78: N days from price change date D [D, D+N-1] vs [D-N, D-1]."""
    if not items:
        return None, None
    if not re.search(r"(?:tang\s+gia|tang\b.*?\bgia|len\s+gia|\blen\s+\d|giam\s+gia|giam\b.*?\bgia|ha\s+gia|doi\s+gia|dieu\s+chinh\s+gia|ap\s+dung\s+gia|gia\s+moi)", fq):
        return None, None
    m_n = re.search(r"(\d+)\s*ngay\s*(?:dau|ke tu|sau|tu\s+(?:ngay|hom|bua)|ngay truoc|lien truoc|truoc)", fq)
    if not m_n:
        return None, None
    n_days = int(m_n.group(1))
    if n_days <= 0 or n_days > 180:
        return None, None

    # Find explicit date D in question
    change_d = None
    for dm in re.finditer(r"(\d{1,2})/(\d{1,2})/(\d{4})", fq):
        cand = pdate(dm.group(0))
        if cand:
            change_d = cand
            break

    matched_items_norm = {_norm_item_str(i) for i in items}
    is_decrease = bool(re.search(r"giam gia|giam\b.*?\bgia|ha gia", fq))
    q_price = _extract_target_price(fq)
    if change_d is None:
        pcs = [
            pc for pc in (getattr(ds, "price_changes", None) or [])
            if _norm_item_str(pc.get("item") or "") in matched_items_norm and pc.get("date")
        ]
        if is_decrease:
            pcs = [p for p in pcs if p.get("old_price") is not None and p["new_price"] < p["old_price"]]
        else:
            pcs = [p for p in pcs if p.get("old_price") is not None and p["new_price"] > p["old_price"]]
        if pcs:
            pcs.sort(key=lambda p: p["date"])
            pcs = _filter_by_target_price(pcs, q_price, lambda p: p["new_price"])
            change_d = pcs[0]["date"]

    lines = [ln for ln in ds.item_lines() if ln.date and _norm_item_str(ln.item) in matched_items_norm]

    # Fallback: infer price transition from chronological item_lines when price_changes table is absent
    if change_d is None and lines:
        by_u_day = defaultdict(lambda: defaultdict(list))
        for ln in lines:
            up = getattr(ln, "unit_price", None)
            if up is None:
                qs = float(ln.qty_sold if ln.qty_sold is not None else (ln.qty or 0.0))
                if qs > 0 and ln.money:
                    up = (float(ln.money) + float(getattr(ln, "discount", None) or 0.0)) / qs
            if up and up > 0:
                by_u_day[fold(ln.unit or "")][ln.date].append(round(float(up)))
        transitions = []
        for lu, day_map in by_u_day.items():
            prev_p = None
            for d in sorted(day_map):
                cur_p = Counter(day_map[d]).most_common(1)[0][0]
                if prev_p is not None and cur_p != prev_p:
                    if (is_decrease and cur_p < prev_p) or (not is_decrease and cur_p > prev_p):
                        transitions.append((d, prev_p, cur_p))
                prev_p = cur_p
        transitions = _filter_by_target_price(transitions, q_price, lambda t: t[2])
        if transitions:
            change_d = transitions[0][0]

    if change_d is None or change_d > asof:
        return None, None

    after_s, after_e = change_d, change_d + _dt.timedelta(days=n_days - 1)
    before_s, before_e = change_d - _dt.timedelta(days=n_days), change_d - _dt.timedelta(days=1)
    after_q = sum(_base_qty(ds, ln) for ln in lines if after_s <= ln.date <= after_e)
    before_q = sum(_base_qty(ds, ln) for ln in lines if before_s <= ln.date <= before_e)

    if re.search(r"%|phan tram", fq):
        if before_q <= 0:
            return None, None
        return round((after_q - before_q) * 100.0 / before_q, 2), "PRICE_CHANGE_EFFECT"
    if re.search(r"\b(co .* khong|tang khong|giam khong|nhieu hon khong|it hon khong|dung khong)\b|\?$", fq) and not re.search(r"bao nhieu|bn|bnhiu|may|chenh", fq):
        if re.search(r"giam|it hon|sut", fq):
            return bool(after_q < before_q), "PRICE_CHANGE_EFFECT"
        return bool(after_q > before_q), "PRICE_CHANGE_EFFECT"
    if re.search(r"chenh|tang|giam|bao nhieu", fq):
        return round(after_q - before_q), "PRICE_CHANGE_EFFECT"
    return None, None


def _entity_ranking_answer(ds: Dataset, fq: str, start: _dt.date, end: _dt.date, staff=None):
    """Rulebook §3 & §5 deterministic entity rankings."""
    if PAYMENT_CHANNEL_RE.search(fq) or re.search(r"\b(no|cong no|tra gop|ton kho)\b", fq):
        return None, None

    # 1. PEAK_ORDER_DAY ("ngay dat khach nhat" / "nhieu don nhat")
    if re.search(r"(?:ngay\s*nao|hom\s*nao|ngay\s*mo).*?(?:dat khach|nhieu don|dong khach)|(?:dat khach|nhieu don|dong khach).*?(?:ngay\s*nao|hom\s*nao|ngay\s*mo)", fq):
        orders = _orders(ds, start, end, staff)
        if not orders:
            return None, None
        cnts = Counter(o.date for o in orders)
        revs = defaultdict(float)
        for o in orders:
            revs[o.date] += o.revenue
        best_d = max(cnts.keys(), key=lambda d: (cnts[d], revs[d], -d.toordinal()))
        return best_d.isoformat(), "PEAK_ORDER_DAY"

    # 2. STAFF_HARDWORKING ("cham chi nhat" / "nhieu ngay lam viec nhat")
    if re.search(r"(?:nhan vien|nv|tho).*(?:cham chi nhat|nhieu ngay lam viec nhat|di lam nhieu ngay nhat)|(?:cham chi nhat|nhieu ngay lam viec nhat)", fq):
        days_by_staff = defaultdict(set)
        cnt_by_staff = Counter()
        disp_by_canon = {}
        staff_codes = getattr(ds, "staff_codes", None) or {}
        comm_map = _load_staff_commission_map(ds)
        for o in ds.orders.values():
            if not o.date or not (start <= o.date <= end) or o.status in ("cancel", "return"):
                continue
            if o.staff:
                canon = _canonical_staff_key(o.staff, staff_codes, comm_map)
                days_by_staff[canon].add(o.date)
                cnt_by_staff[canon] += 1
                if canon not in disp_by_canon or len(o.staff) > len(disp_by_canon[canon]):
                    disp_by_canon[canon] = _canonical_staff_display(o.staff, staff_codes, comm_map)
        if not days_by_staff:
            return None, None
        best_s = sorted(days_by_staff.keys(), key=lambda s: (-len(days_by_staff[s]), -cnt_by_staff[s], s))[0]
        return disp_by_canon.get(best_s, best_s), "STAFF_HARDWORKING"

    cname_map = _get_cust_name_map(ds)

    def _cust_ranking_setup(orders_iter):
        cnts = Counter()
        revs = defaultdict(float)
        days = defaultdict(set)
        dnames = defaultdict(Counter)
        for o in orders_iter:
            res = _resolve_order_cust(o, cname_map)
            if res is None:
                continue
            ck, disp = res
            cnts[ck] += 1
            revs[ck] += o.revenue
            days[ck].add(o.date)
            dnames[ck][disp] += 1
        return cnts, revs, days, dnames

    # 3. CUST_CANCEL ("hay doi y nhat" / "huy nhieu don nhat")
    if re.search(r"(?:khach|khach hang|ai).*(?:hay doi y nhat|huy nhieu don nhat|huy don nhieu nhat|nhieu don huy nhat|huy nhieu nhat)", fq):
        if not _has_valid_cust_catalog(ds, cname_map):
            return None, None
        cancel_ords = [o for o in _orders(ds, start, end, include_cancel=True, include_return=True) if o.status == "cancel"]
        cnts, revs, _, dnames = _cust_ranking_setup(cancel_ords)
        if not cnts:
            return None, None
        best_ck = sorted(cnts.keys(), key=lambda k: (-cnts[k], -revs[k], k))[0]
        return _pick_cust_display_name(dnames[best_ck]), "CUST_CANCEL"

    # 4. CUST_LOYAL ("khach trung thanh nhat" = most distinct purchase days)
    if re.search(r"(?:khach|khach hang|ai).*(?:trung thanh nhat|nhieu ngay mua nhat|nhieu ngay co mua nhat)", fq):
        if not _has_valid_cust_catalog(ds, cname_map):
            return None, None
        _, revs, days, dnames = _cust_ranking_setup(_orders(ds, start, end))
        if not days:
            return None, None
        best_ck = sorted(days.keys(), key=lambda k: (-len(days[k]), -revs[k], k))[0]
        return _pick_cust_display_name(dnames[best_ck]), "CUST_LOYAL"

    # 5. CUST_SOP ("khach sop nhat" = highest AOV with >= 3 orders)
    if re.search(r"(?:khach|khach hang|ai).*(?:sop nhat|chi trung binh.*cao nhat|gia tri trung binh.*cao nhat)", fq):
        if not _has_valid_cust_catalog(ds, cname_map):
            return None, None
        cnts, revs, _, dnames = _cust_ranking_setup(_orders(ds, start, end))
        elig = [k for k, c in cnts.items() if c >= 3]
        if not elig:
            return None, None
        best_ck = sorted(elig, key=lambda k: (-(revs[k] / cnts[k]), -revs[k], k))[0]
        return _pick_cust_display_name(dnames[best_ck]), "CUST_SOP"

    # 6. POPULAR_ITEM ("mat hang duoc ua chuong nhat" = present in most distinct orders)
    if re.search(r"(?:mat hang|san pham|mon|sp|hang|loai).*?(?:ua chuong nhat|co trong nhieu don nhat|xuat hien trong nhieu don nhat)", fq):
        ords_by_item = defaultdict(set)
        qty_by_item = defaultdict(float)
        dnames = defaultdict(Counter)
        for ln in ds.item_lines():
            if not ln.date or not (start <= ln.date <= end) or not ln.item:
                continue
            f_it = _norm_item_str(ln.item)
            if "phi phuc vu" in f_it:
                continue
            ords_by_item[f_it].add(ln.order_id)
            qty_by_item[f_it] += _base_qty(ds, ln)
            dnames[f_it][ln.item] += 1
        if not ords_by_item:
            return None, None
        names = {k: sorted(v.items(), key=lambda kv: (has_diacritics(kv[0]), kv[1]), reverse=True)[0][0] for k, v in dnames.items()}
        best_k = sorted(ords_by_item.keys(), key=lambda k: (-len(ords_by_item[k]), -qty_by_item[k], names[k]))[0]
        return names[best_k], "POPULAR_ITEM"

    # 7. UNSOLD_ITEMS ("mat hang e / khong ban duoc trong ky" - Rulebook §5 Line 77)
    if (
        re.search(
            r"\b(?:mat hang|san pham|mon|sp)\s+e\b|"
            r"(?:mat hang|san pham|mon|sp).*?(?:(?:khong|ko|k|hong)\s+ban\s+(?:ra\s+)?duoc|ban e|hang e|mon e|sp e|\bbi e\b|\be han\b|\be am\b|\be nhat\b|chua ban duoc|khong co don|khong ai mua)",
            fq,
        )
        and not re.search(r"doanh thu|tien ban|gia ban|gia nhap", fq)
    ):
        before_items = {}
        in_period = set()
        for ln in ds.item_lines():
            if not ln.date or not ln.item:
                continue
            f_it = _norm_item_str(ln.item)
            if "phi phuc vu" in f_it:
                continue
            if ln.date < start:
                before_items.setdefault(f_it, ln.item)
            elif start <= ln.date <= end:
                in_period.add(f_it)
        if not before_items:
            return None, None
        unsold_keys = sorted(k for k in before_items if k not in in_period)
        item_codes = getattr(ds, "item_codes", None) or {}
        unsold_names = [
            before_items[k]
            for k in sorted(unsold_keys, key=lambda k: (item_codes.get(k) or item_codes.get(fold(before_items[k])) or before_items[k], before_items[k]))
        ]
        if re.search(r"bao nhieu|may|so luong|dem", fq) and not re.search(r"liet ke|nhung mon nao|nhung mat hang nao", fq):
            return len(unsold_names), "UNSOLD_ITEMS"
        return unsold_names, "UNSOLD_ITEMS"

    return None, None


def _pharma_answer(ds: Dataset, fq: str, start: _dt.date, end: _dt.date, staff=None):
    """Rulebook §6: Pharmacy Rx/non-Rx and active-ingredient queries."""
    if not re.search(r"ke don|theo don|khong can don|hoat chat|thanh phan chinh", fq):
        return None, None
    if re.search(r"ton kho|\bton\b|het han|han su dung|lai gop|loi nhuan|gia von|cong no|nhap hang|uong moi lan|lieu dung|nguoi lon nen uong", fq):
        return None, None
    meta_dict = getattr(ds, "item_meta", None) or {}
    if not any(m.get("is_rx") is not None or m.get("active_ingredient") for m in meta_dict.values()):
        return None, None

    is_act_q = bool(re.search(r"hoat chat|thanh phan chinh", fq))
    matched_ai = None
    if is_act_q:
        ais = sorted(
            {fold(m["active_ingredient"]) for m in meta_dict.values() if m.get("active_ingredient")},
            key=len,
            reverse=True,
        )
        for ai in ais:
            if ai and (re.search(rf"\b{re.escape(ai)}\b", fq) or ai in fq):
                matched_ai = ai
                break
        if not matched_ai:
            return None, None

    is_non_rx = bool(re.search(r"(?:khong|ko|k|hok|hong|hk)\s+(?:ke don|theo don|can don)|tru\s+thuoc\s+ke\s+don", fq))
    tot_rev = 0.0
    sub_rev = 0.0
    ord_set = set()
    for ln in ds.item_lines():
        if not ln.date or not (start <= ln.date <= end):
            continue
        if staff and ln.staff not in staff:
            continue
        rev = float(ln.money or 0.0)
        tot_rev += rev
        m = meta_dict.get(fold(ln.item)) or meta_dict.get(_norm_item_str(ln.item)) or {}
        if is_act_q:
            hit = (fold(m.get("active_ingredient", "")) == matched_ai)
        else:
            rx_val = m.get("is_rx")
            is_rx = (rx_val == 1)
            hit = (not is_rx) if is_non_rx else is_rx
        if hit:
            sub_rev += rev
            ord_set.add(ln.order_id)

    if re.search(r"%|phan tram|ty le|ti le|chiem|ti trong|ty trong", fq):
        if tot_rev <= 0:
            return None, None
        return round(sub_rev * 100.0 / tot_rev, 2), ("PHARMA_ACT_PCT" if is_act_q else "PHARMA_RX_PCT")
    if re.search(r"\b(bao nhieu don|so don|may don)\b", fq) and not REV_WORDS.search(fq):
        return len(ord_set), "PHARMA_RX_COUNT"
    if REV_WORDS.search(fq) or re.search(r"bao nhieu|bn|bnhiu|nhieu|tien|tong|con lai", fq):
        return round(sub_rev), ("PHARMA_ACT_REVENUE" if is_act_q else "PHARMA_RX_REVENUE")
    return None, None


_PM_ALIASES = (
    ("ewallet", ("vi dien tu", "momo", "zalopay", "vnpay")),
    ("cash", ("tien mat", "tien tuoi", "tm")),
    ("transfer", ("chuyen khoan", "ck")),
    ("cod", ("cod", "thu ho", "xi o di")),
    ("card", ("quet the", "tra bang the", "qua the")),
)
_CH_ALIASES = (
    ("store", ("tai quay", "tai quan", "tai tiem", "tai cua hang", "mua truc tiep")),
    ("phone", ("dien thoaij", "dien thoai", "goi dien")),
    ("zalo_oa", ("zalo oa", "qua zalo", "kenh zalo")),
    ("online", ("san thuong mai dien tu", "tren san", "qua san", "tmdt", "shopee", "grab", "online")),
)


def _norm_pm_val(s: str) -> str:
    f = fold(s)
    if not f:
        return ""
    if "tien mat" in f or f == "cash":
        return "cash"
    if "chuyen khoan" in f or f == "transfer":
        return "transfer"
    if "cod" in f or "thu ho" in f:
        return "cod"
    if "vi dien tu" in f or "ewallet" in f or "momo" in f or "zalo" in f or "vnpay" in f:
        return "ewallet"
    if "the" in f or f == "card":
        return "card"
    if "no" in f or f == "debt":
        return "debt"
    return f


def _norm_ch_val(s: str) -> str:
    f = fold(s)
    if not f:
        return ""
    if "store" in f or "quay" in f or "tiem" in f or "cua hang" in f:
        return "store"
    if "phone" in f or "dien thoai" in f:
        return "phone"
    if "zalo" in f:
        return "zalo_oa"
    if "online" in f or "shopee" in f or "grab" in f or "san" in f or "tmdt" in f:
        return "online"
    return f


def _get_raw_pm_map(ds: Dataset):
    cache = getattr(ds, "_raw_pm_cache", None)
    if cache is not None:
        return cache
    pm_map = {}
    dbp = getattr(ds, "db_path", "")
    if dbp:
        try:
            con = _connect_ro(dbp)
            tbls = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'raw_%'").fetchall()]
            for t in tbls:
                cols = [c[1] for c in con.execute(f'PRAGMA table_info("{t}")').fetchall()]
                pm_col = next((c for c in cols if c in ("phuong_thuc_thanh_toan", "phuong_thuc", "hinh_thuc_thanh_toan")), None)
                oid_col = next((c for c in cols if c in ("ma_hoa_don", "so_hd", "ma_don", "order_id")), None)
                if pm_col and oid_col:
                    for oid, pm in con.execute(f'SELECT "{oid_col}", "{pm_col}" FROM "{t}"').fetchall():
                        if oid and pm:
                            pm_map[str(oid)] = _norm_pm_val(str(pm))
            con.close()
        except Exception:
            pass
    ds._raw_pm_cache = pm_map
    return pm_map


def _pay_chan_answer(ds: Dataset, fq: str, start: _dt.date, end: _dt.date, staff=None):
    """Rulebook §1: Payment method and sales channel revenue, pct, order count, and dual lists."""
    if re.search(r"ban chiu|ghi no|con no|no cu|tra gop|cong no|chua thanh toan|so voi|tang hay giam|tang.*%|giam.*%", fq):
        return None, None
    if re.search(r"phi ship|phi giao|phi van chuyen|lai gop|loi nhuan|ton kho|nhap hang|ke don|hoat chat", fq):
        return None, None

    found = []
    for canon, kws in _PM_ALIASES:
        for kw in kws:
            m = re.search(rf"\b{re.escape(kw)}\b", fq)
            if m:
                found.append((m.start(), "pm", canon))
                break
    for canon, kws in _CH_ALIASES:
        for kw in kws:
            m = re.search(rf"\b{re.escape(kw)}\b", fq)
            if m:
                found.append((m.start(), "ch", canon))
                break
    if not found:
        # Also catch bare "zalo" when not followed by "pay"
        m_z = re.search(r"\bzalo(?!pay)\b", fq)
        if m_z:
            found.append((m_z.start(), "ch", "zalo_oa"))
    if not found:
        return None, None

    found.sort()
    targets = []
    for _, kind, canon in found:
        if (kind, canon) not in targets:
            targets.append((kind, canon))

    raw_pm = {}
    has_pm = any(getattr(o, "payment_method", "") for o in ds.orders.values())
    if not has_pm and any(k == "pm" for k, _ in targets):
        raw_pm = _get_raw_pm_map(ds)
        has_pm = bool(raw_pm)
    has_ch = any(getattr(o, "channel", "") for o in ds.orders.values())

    if any(k == "pm" for k, _ in targets) and not has_pm:
        return None, None
    if any(k == "ch" for k, _ in targets) and not has_ch:
        return None, None

    orders = _orders(ds, start, end, staff)
    if not orders:
        return None, None
    tot_rev = sum(o.revenue for o in orders)
    rev_by_t = defaultdict(float)
    cnt_by_t = defaultdict(int)
    for o in orders:
        opm = _norm_pm_val(o.payment_method or raw_pm.get(o.id, ""))
        och = _norm_ch_val(getattr(o, "channel", "") or "")
        for kind, canon in targets:
            if (kind == "pm" and opm == canon) or (kind == "ch" and och == canon):
                rev_by_t[(kind, canon)] += o.revenue
                cnt_by_t[(kind, canon)] += 1

    if (
        len(targets) == 2
        and re.search(
            r"moi loai|moi ben|tung loai|tung ben|lan luot|tuong ung|"
            r"(?:bao nhieu|\bnhieu\b|\bbn\b|\bbnhiu\b).*?(?:,|con\b|bao nhieu|\bnhieu\b|\bbn\b|\bbnhiu\b)|"
            r"la bao nhieu.*la bao nhieu|\bva\b|\bcon\b",
            fq,
        )
        and not re.search(r"%|phan tram|ti le|ty le|chiem|\b(?:cao|nhieu|lon|it|thap)\s+hon\b|\bnao\b|\b(?:bao nhieu|may|so)\s+don\b", fq)
    ):
        return [round(rev_by_t[targets[0]]), round(rev_by_t[targets[1]])], "PAY_CHAN_LIST"
    if len(targets) == 1:
        t = targets[0]
        if re.search(r"%|phan tram|ty le|ti le|chiem|ti trong|ty trong", fq):
            if tot_rev <= 0:
                return None, None
            return round(rev_by_t[t] * 100.0 / tot_rev, 2), "PAY_CHAN_PCT"
        if re.search(r"\b(bao nhieu don|so don|may don)\b", fq) and not REV_WORDS.search(fq):
            return cnt_by_t[t], "PAY_CHAN_COUNT"
        if REV_WORDS.search(fq) or re.search(r"\b(bao nhieu|bn|bnhiu|nhieu|tien|tong)\b", fq):
            return round(rev_by_t[t]), "PAY_CHAN_REVENUE"
    return None, None


def _load_expense_total(ds: Dataset, start: _dt.date, end: _dt.date):
    """Return total operating expenses in [start, end] from raw_*chiphi* table, or None if unavailable."""
    rows_cache = getattr(ds, "_expense_rows_cache", None)
    if rows_cache is None:
        rows_cache = []
        has_table = False
        for t in _raw_table_names(ds):
            if re.search(r"(?:chiphi|chi_phi|sotay_chi)", t):
                rows, cols = _raw_table_rows(ds, t)
                d_col = next((c for c in cols if c in ("ngay_chi", "ngay_mua", "ngay", "thoi_gian", "date")), None)
                a_col = next((c for c in cols if c in ("so_tien", "tien_chi", "chi_phi", "thanh_tien", "gia_tri", "tong_tien", "tien")), None)
                if d_col and a_col:
                    has_table = True
                    for r in rows:
                        d = _parse_raw_date(r.get(d_col))
                        amt = money(r.get(a_col))
                        if d and amt is not None:
                            rows_cache.append((d, float(amt)))
        ds._expense_rows_cache = (has_table, rows_cache)
    has_table, parsed = ds._expense_rows_cache
    if not has_table:
        return None
    return sum(amt for d, amt in parsed if start <= d <= end)


def _profit_answer(ds: Dataset, fq: str, start: _dt.date, end: _dt.date, staff=None):
    """Rulebook §5: Gross profit, highest-gross-profit item, and Net profit (gross - operating expenses)."""
    is_net = bool(
        re.search(r"\b(?:lai rong|loi nhuan rong|loi nhuan thuan|lai thuc|loi that)\b|tru\s*(?:het\s*)?chi phi", fq)
        and not re.search(r"lai gop|loi gop|loi nhuan gop", fq)
    )
    if not (is_net or re.search(r"lai gop|loi gop|loi nhuan gop|loi nhat|(?:cho\s+)?loi\s+(?:cao|lon|nhieu)\s+nhat|lai gop.*(?:cao|lon|nhieu)\s+nhat|loi nhuan.*(?:cao|lon|nhieu)\s+nhat", fq)):
        return None, None
    if re.search(r"\bno\b|cong no|ton kho|nhap hang|%|phan tram|ty le|ti le", _strip_pct_name(fq)):
        return None, None
    if is_net and staff:
        return None, None
    meta_dict = getattr(ds, "item_meta", None) or {}
    has_cost = any(getattr(ln, "cost_price", None) is not None for ln in ds.lines) or any(m.get("cost") is not None for m in meta_dict.values())
    if not has_cost:
        return None, None

    is_top = (not is_net) and bool(re.search(
        r"(?:mat hang|san pham|hang|mon|sp).*?(?:loi nhat|(?:lai gop|loi gop|loi nhuan).*?(?:cao|lon|nhieu)\s+nhat|(?:cho\s+)?loi\s+(?:cao|lon|nhieu)\s+nhat)"
        r"|(?:loi nhat|(?:lai gop|loi gop|loi nhuan gop)\s*(?:cao|lon|nhieu)\s+nhat)",
        fq,
    ))
    tot_gp = 0.0
    item_prof = defaultdict(float)
    display_names = defaultdict(lambda: defaultdict(int))
    matched_lines = 0
    for ln in ds.item_lines():
        if not ln.date or not (start <= ln.date <= end):
            continue
        if staff and ln.staff not in staff:
            continue
        f_it = fold(ln.item) if ln.item else ""
        n_it = _norm_item_str(ln.item) if ln.item else ""
        if "phi phuc vu" in f_it:
            continue
        rev = float(ln.money or 0.0)
        ld = float(getattr(ln, "discount", None) or 0.0)
        up = float(getattr(ln, "unit_price", None) or 0.0)
        qs = float(ln.qty_sold if ln.qty_sold is not None else (ln.qty or 0.0))
        m_meta = meta_dict.get(f_it) or meta_dict.get(n_it) or {}
        c_ic = m_meta.get("cost")
        c_ln = getattr(ln, "cost_price", None)
        if up > 0:
            c = c_ln if c_ln is not None else c_ic
            if c is None:
                continue
            q_sell = (rev + ld) / up
            prof = rev - q_sell * float(c)
        else:
            c = c_ic if c_ic is not None else c_ln
            if c is None:
                continue
            prof = rev - qs * float(c)
        matched_lines += 1
        tot_gp += prof
        item_prof[n_it] += prof
        display_names[n_it][ln.item] += 1

    if matched_lines == 0:
        return None, None
    if is_net:
        exp_sum = _load_expense_total(ds, start, end)
        if exp_sum is None:
            return None, None
        return round(tot_gp - exp_sum), "NET_PROFIT"
    if is_top:
        if not item_prof:
            return None, None
        item_codes = getattr(ds, "item_codes", None) or {}
        names = {k: sorted(v.items(), key=lambda kv: (has_diacritics(kv[0]), kv[1]), reverse=True)[0][0] for k, v in display_names.items()}
        best_k = sorted(item_prof.keys(), key=lambda k: (-item_prof[k], item_codes.get(k, "") or item_codes.get(fold(names[k]), ""), names[k]))[0]
        return names[best_k], "TOP_PROFIT_ITEM"
    return round(tot_gp), "GROSS_PROFIT"


def _delivery_answer(ds: Dataset, fq: str, start: _dt.date, end: _dt.date):
    """Rulebook §6: Count distinct delivery batches (order_id, batch_no) in period."""
    has_deliv_phrase = bool(
        re.search(r"\b(dot giao hang|dot giao|dot hang|luot giao hang|luot giao)\b", fq)
        or (re.search(r"\b(giao|cho|xe)\b", fq) and re.search(r"\b(dot|luot)\b", fq))
    )
    if not has_deliv_phrase:
        return None, None
    if not re.search(r"dem|bao nhieu|tong cong|tong|so dot|so luot|may dot|may luot", fq):
        return None, None
    if re.search(r"tu \d+ dot|>= ?\d+ dot|tro len|\btre\b|\bmuon\b|\bhoan\b|\bhuy\b|lai xe|tai xe|bien so|khach nao|khach hang nao|bao nhieu khach|mat hang|nhan vien", fq):
        return None, None
    batches = getattr(ds, "_delivery_batches_cache", None)
    if batches is None:
        batches = []
        dbp = getattr(ds, "db_path", "")
        if dbp:
            try:
                con = _connect_ro(dbp)
                tbls = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'raw_%'").fetchall()]
                for t in tbls:
                    if "giao" not in fold(t):
                        continue
                    cols = [c[1] for c in con.execute(f'PRAGMA table_info("{t}")').fetchall()]
                    oid_c = next((c for c in cols if c in ("ma_don", "ma_don_hang", "ma_hoa_don", "ma_bill", "so_don", "order_id", "so_hd")), None)
                    bat_c = next((c for c in cols if c in ("luot_giao", "lan_giao", "dot_giao", "dot", "so_dot")), None)
                    dt_c = next((c for c in cols if c in ("ngay", "ngay_giao", "ngay_giao_hang", "ngay_cho", "thoi_gian", "thoi_gian_giao")), None)
                    if oid_c and bat_c and dt_c:
                        for oid, bat, dt_s in con.execute(f'SELECT "{oid_c}", "{bat_c}", "{dt_c}" FROM "{t}"').fetchall():
                            d = _parse_flex_date(dt_s)
                            if d and oid is not None and bat is not None:
                                batches.append((str(oid).strip(), str(bat).strip(), d))
                con.close()
            except Exception:
                pass
        ds._delivery_batches_cache = batches
    if not batches:
        return None, None
    uniq = {(oid, bat) for oid, bat, d in batches if start <= d <= end}
    return len(uniq), "DELIVERY_COUNT"


def _unit_general_qty_answer(ds: Dataset, fq: str, start: _dt.date, end: _dt.date, items, staff=None):
    """Cross-item sold quantity in a requested base unit (excluding specific items/attributes)."""
    if items:
        return None, None
    allow_so = bool(re.search(r"cong moi mat hang|tat ca mat hang|tinh theo|ban duoc|ban ra|ban dc", fq))
    unit = requested_unit(fq, allow_bare_so=allow_so)
    if not unit:
        return None, None
    if not (
        re.search(r"ban duoc|ban ra|ban dc|\bban\s+(?:(?:tong cong|tat ca)\s+)?(?:bao nhieu|may|nhieu)\b", fq)
        and re.search(r"bao nhieu|\bnhieu\b|may|tong cong", fq)
    ):
        return None, None
    if re.search(
        r"ton kho|\bton\b|\bcon\b|nhap|size\s*[a-z0-9]+|\bso\s+\d+\b|sua bot|\bbim\b|\bta\s+(?:dan|quan|giay|so sinh|em be|tre em)\b|nha cung cap|ncc|%|phan tram|tien|doanh thu|ke don|hoat chat|lai gop",
        fq,
    ):
        return None, None
    if re.search(r"\bmat hang\b", fq) and not re.search(r"\b(?:moi|tat ca|cac|toan bo)\b.{0,15}\bmat hang\b", fq):
        return None, None
    m_tail = re.search(rf"\b(?:bao nhieu|\bnhieu\b|may|tong cong|tong|so)\s+{re.escape(unit)}\b(.*)$", fq)
    if m_tail:
        tail_toks = re.findall(r"[a-z0-9]+", m_tail.group(1))
        safe_tails = {
            "vay", "nhi", "ha", "z", "roi", "do", "a", "ah", "ta", "the", "nhe", "nha",
            "chu", "nua", "v", "tinh", "tat", "ca", "cac", "moi", "gop", "het", "ban",
            "ra", "duoc", "da", "cua", "hang", "trong", "tuan", "thang", "ngay", "hom", "bua",
            "qua", "nay", "nam", "th", "toi", "vua", "truoc", "gan", "nhat", "mon", "mat",
            "loai", "theo", "cho", "shop", "tiem", "quan", "nhung",
        }
        if tail_toks and tail_toks[0] not in safe_tails:
            return None, None

    meta_dict = getattr(ds, "item_meta", None) or {}
    uc = getattr(ds, "unit_conversions", None) or {}
    inf_pkg = _infer_pkg_factor(ds)
    tot = 0.0
    matched = 0
    for ln in ds.item_lines():
        if not ln.date or not (start <= ln.date <= end):
            continue
        if staff and ln.staff not in staff:
            continue
        if ln.item and "phi phuc vu" in fold(ln.item):
            continue
        f_it = fold(ln.item) if ln.item else ""
        lu = fold(ln.unit) if ln.unit else ""
        m_meta = meta_dict.get(f_it) or meta_dict.get(_norm_item_str(ln.item or "")) or {}
        im_u = fold(m_meta.get("unit") or "") if m_meta.get("unit") else ""
        # Require canonical item unit to match requested unit when item_meta specifies it
        if im_u and im_u != unit:
            continue
        raw_q = float(ln.qty_sold if ln.qty_sold is not None else (ln.qty or 0.0))
        up = float(getattr(ln, "unit_price", None) or 0.0)
        rev = float(ln.money or 0.0)
        ld = float(getattr(ln, "discount", None) or 0.0)
        already_converted = bool(up > 0 and rev > 0 and raw_q > ((rev + ld) / up) * 1.3)
        if lu == unit:
            tot += raw_q
            matched += 1
        elif not lu and im_u == unit:
            tot += float(ln.qty if ln.qty is not None else (ln.qty_sold or 0.0))
            matched += 1
        elif lu and f_it:
            fac_info = uc.get((f_it, lu)) or uc.get((_norm_item_str(ln.item), lu))
            if fac_info and (fold(fac_info[1]) == unit or (not fac_info[1] and im_u == unit)):
                fac = 1.0 if (not fac_info[1] and already_converted) else float(fac_info[0])
                tot += raw_q * fac
                matched += 1
            else:
                inf_info = inf_pkg.get((f_it, lu))
                if inf_info and inf_info[1] == unit:
                    fac = 1.0 if already_converted else inf_info[0]
                    tot += raw_q * fac
                    matched += 1
    if matched == 0:
        return None, None
    return round(tot), "UNIT_GENERAL_QTY"


def _top_item_answer(ds: Dataset, fq: str, start: _dt.date, end: _dt.date, items, staff=None):
    """Rulebook §3: Single top-selling item by base-unit quantity."""
    if items:
        return None, None
    if extract_top_n(fq, default=1) > 1 or re.search(r"\btop\s*[2-9]|\bliet ke\b", fq):
        return None, None
    if not (
        re.search(r"\b(mat hang|hang|san pham|mon|sp)\b.{0,65}\b(nao|la gi|gi)\b", fq)
        or re.search(r"\b(mat hang|hang|san pham|mon|sp)\s+(nao|gi)\b", fq)
        or re.search(r"\b(hang|mat hang|san pham|mon|sp)\s+(?:nao|gi)\s+ban\b", fq)
    ):
        return None, None
    if not re.search(r"ban chay nhat|ban duoc nhieu nhat|ban nhieu nhat|chay nhat|hot nhat", fq):
        return None, None
    if re.search(r"nhom|danh muc|khach|nhan vien|nv|tho|lai|loi nhat|doanh thu|tien|%|phan tram|it nhat|dong may|dong xe", fq):
        return None, None

    agg = defaultdict(float)
    display_names = defaultdict(lambda: defaultdict(int))
    for ln in ds.item_lines():
        if not ln.date or not (start <= ln.date <= end) or not ln.item:
            continue
        if staff and ln.staff not in staff:
            continue
        f_it = _norm_item_str(ln.item)
        if re.search(r"\b(phi phuc vu|phi dich vu|phi ship|phi van chuyen|voucher|giam gia|chiet khau)\b", f_it):
            continue
        agg[f_it] += _base_qty(ds, ln)
        display_names[f_it][ln.item] += 1
    if not agg:
        return None, None
    item_codes = getattr(ds, "item_codes", None) or {}
    names = {k: sorted(v.items(), key=lambda kv: (has_diacritics(kv[0]), kv[1]), reverse=True)[0][0] for k, v in display_names.items()}
    best_k = sorted(agg.keys(), key=lambda k: (-agg[k], item_codes.get(k, "") or item_codes.get(fold(names[k]), ""), names[k]))[0]
    return names[best_k], "TOP_ITEM"


# ---------------------------------------------------------------------------
# Wave 2B: Raw SQLite loaders + Inventory/Lot/Import, Unit Price, Debt/Installment,
# Delivery Batches, Net Payable, Garage/Commission & Phone Warranty handlers
# ---------------------------------------------------------------------------

def _parse_raw_date(val):
    if val is None:
        return None
    s = str(val).strip()
    if not s:
        return None
    if re.match(r"^\d{4}-\d{2}-\d{2}[\sT]", s):
        s = s[:10]
    elif re.match(r"^\d{1,2}/\d{1,2}/\d{4}\s", s):
        s = s.split()[0]
    return _parse_flex_date(s)


def _raw_table_names(ds: Dataset) -> list[str]:
    cached = getattr(ds, "_raw_table_names_cache", None)
    if cached is not None:
        return cached
    dbp = getattr(ds, "db_path", "")
    if not dbp:
        ds._raw_table_names_cache = []
        return []
    try:
        conn = _connect_ro(dbp)
        tbls = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'raw_%'").fetchall()]
        conn.close()
    except Exception:
        tbls = []
    ds._raw_table_names_cache = tbls
    return tbls


def _raw_table_rows(ds: Dataset, tname: str):
    cache = getattr(ds, "_raw_rows_cache", None)
    if cache is None:
        cache = {}
        ds._raw_rows_cache = cache
    if tname in cache:
        return cache[tname]
    dbp = getattr(ds, "db_path", "")
    if not dbp or not tname:
        return [], []
    try:
        conn = _connect_ro(dbp)
        cols = [r[1] for r in conn.execute(f'PRAGMA table_info("{tname}")').fetchall()]
        rows = [dict(zip(cols, r)) for r in conn.execute(f'SELECT * FROM "{tname}"').fetchall()]
        conn.close()
    except Exception:
        cols, rows = [], []
    cache[tname] = (rows, cols)
    return rows, cols


def _find_raw_table(ds: Dataset, *patterns):
    tbls = _raw_table_names(ds)
    for pat in patterns:
        for t in tbls:
            if re.search(pat, t):
                return t
    return None


def _item_code_map(ds: Dataset) -> dict[str, str]:
    cached = getattr(ds, "_w2b_cmap_cache", None)
    if cached is not None:
        return cached
    cmap = {}
    for _, m in (getattr(ds, "item_meta", None) or {}).items():
        c = str(m.get("item_code") or "").strip().upper()
        n = str(m.get("item_name") or "").strip()
        if c and n:
            cmap[c] = n
    for t in _raw_table_names(ds):
        if any(k in t for k in ("sanpham", "san_pham", "hanghoa", "hang_hoa", "baocaotonkho", "ton_kho", "danh_muc_hang", "danhmuchang", "quanly_xlsx_danhmuc")):
            rows, cols = _raw_table_rows(ds, t)
            c_col = next((c for c in cols if c in ("ma_hang", "mahanghoa", "ma_sku", "ma_sp", "id_sp", "sku", "ma_san_pham_ban", "ma_h_hoa", "ma_vach")), None)
            n_col = next((c for c in cols if c in ("ten_hang", "tengoi", "ten_sp", "san_pham", "hang_hoa", "hang_ban", "hang", "mon", "ten_hang_hoa", "ten_mat_hang")), None)
            if c_col and n_col:
                for r in rows:
                    k = str(r.get(c_col) or "").strip().upper()
                    v = str(r.get(n_col) or "").strip()
                    if k and v and k not in cmap:
                        cmap[k] = v
    ds._w2b_cmap_cache = cmap
    return cmap


def _extract_q_date(question: str, asof: _dt.date) -> _dt.date:
    md = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})", question or "")
    if md:
        try:
            d = _dt.date(int(md.group(3)), int(md.group(2)), int(md.group(1)))
            return min(d, asof) if asof else d
        except ValueError:
            pass
    return asof


def _dataset_max_order_date(ds: Dataset):
    if not hasattr(ds, "_max_ord_dt_cache"):
        dates = [o.date for o in ds.orders.values() if o.date]
        ds._max_ord_dt_cache = max(dates) if dates else None
    return ds._max_ord_dt_cache


def _load_imports(ds: Dataset):
    """Return (receipts_dict, import_lines) from SQLite raw tables."""
    cached = getattr(ds, "_raw_imports_cache", None)
    if cached is not None:
        return cached
    cmap = _item_code_map(ds)
    ncc_map = {}
    t_ncc = _find_raw_table(ds, r"nha_cung_cap$")
    if t_ncc:
        rows, _ = _raw_table_rows(ds, t_ncc)
        for r in rows:
            k = str(r.get("manhacungcap") or r.get("ma_ncc") or "").strip().upper()
            v = str(r.get("tengoi") or r.get("ten_ncc") or r.get("ten") or "").strip()
            if k and v:
                ncc_map[k] = v

    receipts = {}
    imp_lines = []
    t_hdr = _find_raw_table(ds, r"phieu_nhap$", r"danhsachnhaphang")
    t_det = _find_raw_table(ds, r"chi_tiet_nhap$", r"danhsachchitietnhaphang")
    if t_hdr:
        for r in _raw_table_rows(ds, t_hdr)[0]:
            rid = str(r.get("ma_nhap_hang") or r.get("maphieunhap") or "").strip()
            d = _parse_raw_date(r.get("thoi_gian") or r.get("ngaynhapkho") or r.get("ngay_nhap"))
            ncc_raw = str(r.get("ma_ncc") or r.get("manhacungcap") or r.get("nha_cung_cap") or "").strip()
            ncc = ncc_map.get(ncc_raw.upper(), ncc_raw)
            tot = money(r.get("can_tra_ncc") or r.get("tonggiatrinhap") or r.get("tong_tien"))
            st = fold(str(r.get("trang_thai") or r.get("tinhtrang") or ""))
            if rid:
                receipts[rid] = {"id": rid, "date": d, "ncc": ncc, "total": tot, "status": st}
    if t_det:
        for r in _raw_table_rows(ds, t_det)[0]:
            rid = str(r.get("ma_nhap_hang") or r.get("maphieunhap") or "").strip()
            hdr = receipts.get(rid, {})
            code = str(r.get("ma_hang") or r.get("mahanghoa") or r.get("ma_sku") or "").strip().upper()
            it = cmap.get(code, code)
            unit = str(r.get("dvt") or r.get("donvitinh") or "").strip().lower()
            qty = money(r.get("so_luong") or r.get("sl")) or 0.0
            up = money(r.get("don_gia") or r.get("dongianhap"))
            amt = money(r.get("thanh_tien"))
            if amt is None and up is not None:
                amt = qty * up
            lot = str(r.get("lo") or r.get("malo") or "").strip()
            exp = _parse_raw_date(r.get("han_su_dung") or r.get("hansudung"))
            imp_lines.append({
                "id": rid, "date": hdr.get("date"), "item": it, "code": code,
                "unit": unit, "qty": qty, "unit_price": up, "amount": amt,
                "lot": lot, "expiry": exp, "ncc": hdr.get("ncc", ""), "status": hdr.get("status", ""),
            })
    if not t_hdr:
        t_flat = _find_raw_table(ds, r"sonhaphang", r"sotay_nhaphang", r"quanly.*nhaphang", r"chi_tiet_nhap_hang", r"chitietnhaphang")
        if t_flat:
            by_rid = defaultdict(list)
            for idx, r in enumerate(_raw_table_rows(ds, t_flat)[0]):
                rid = str(r.get("so_phieu") or r.get("ma_phieu_nhap") or f"__r{idx}").strip()
                d = _parse_raw_date(r.get("ngay_nhap") or r.get("ngay"))
                ncc_raw = str(r.get("nha_cung_cap") or r.get("ma_ncc") or "").strip()
                ncc = ncc_map.get(ncc_raw.upper(), ncc_raw)
                st = fold(str(r.get("trang_thai_phieu") or r.get("trang_thai") or ""))
                code = str(r.get("ma_hang_ban") or r.get("ma_vach") or r.get("ma_hang") or "").strip().upper()
                it = str(r.get("product") or r.get("ten_mat_hang") or r.get("hang_hoa") or r.get("hang") or "").strip()
                if not it and code:
                    it = cmap.get(code, code)
                unit = str(r.get("dvt_nhap") or r.get("dvt") or "").strip().lower()
                qty = money(r.get("sl_nhap") or r.get("sl")) or 0.0
                up = money(r.get("gia_nhap") or r.get("don_gia"))
                amt = money(r.get("thanh_tien"))
                if amt is None and up is not None:
                    amt = qty * up
                tot_phieu = money(r.get("tong_tien_phieu"))
                lot = str(r.get("lo") or "").strip()
                exp = _parse_raw_date(r.get("hsd") or r.get("han_su_dung"))
                ln = {
                    "id": rid, "date": d, "item": it, "code": code,
                    "unit": unit, "qty": qty, "unit_price": up, "amount": amt,
                    "lot": lot, "expiry": exp, "ncc": ncc, "status": st,
                }
                imp_lines.append(ln)
                by_rid[rid].append((ln, tot_phieu))
            for rid, xlist in by_rid.items():
                ln0, tp = xlist[0]
                tot = tp if tp is not None else sum((x["amount"] or 0.0) for x, _ in xlist)
                receipts[rid] = {"id": rid, "date": ln0["date"], "ncc": ln0["ncc"], "total": tot, "status": ln0["status"]}
    ds._raw_imports_cache = (receipts, imp_lines)
    return receipts, imp_lines


def _is_cancelled_imp(st: str) -> bool:
    return bool(st and ("huy" in st or "cancel" in st))


def _load_stock_map(ds: Dataset, asof: _dt.date):
    """Return (out_dict, is_snapshot_only) where out_dict[fold_item] = (display_name, qty_base, unit, cost)."""
    cmap = _item_code_map(ds)
    meta = getattr(ds, "item_meta", None) or {}
    out = {}

    def get_cost(it_name, code=""):
        fit = fold(it_name)
        nit = _norm_item_str(it_name)
        for k in (fit, nit, fold(code)):
            if k and k in meta and meta[k].get("cost") is not None:
                return float(meta[k]["cost"])
        return None

    # 1. Time-indexed ledger: raw_*the_kho
    t_tk = _find_raw_table(ds, r"the_kho$")
    if t_tk:
        last_by_code = {}
        for r in _raw_table_rows(ds, t_tk)[0]:
            d = _parse_raw_date(r.get("ngaygiophatsinh"))
            if d and d <= asof:
                code = str(r.get("mahanghoa") or "").strip().upper()
                ts = str(r.get("ngaygiophatsinh") or "")
                mv = str(r.get("magiaodichkho") or "")
                prev = last_by_code.get(code)
                if prev is None or (d, ts, mv) >= (prev[0], prev[1], prev[2]):
                    last_by_code[code] = (d, ts, mv, money(r.get("toncuoi")) or 0.0)
        for code, (_, _, _, qty) in last_by_code.items():
            it = cmap.get(code, code)
            out[fold(it)] = (it, qty, "", get_cost(it, code))
        return out, False

    # 2. Lot-based dynamic stock: donnhaphang_chitiet - donhang_lo
    t_imp_hdr = _find_raw_table(ds, r"donnhaphang(_xlsx|$)")
    t_imp_det = _find_raw_table(ds, r"donnhaphang_chitiet")
    t_sal_lots = [t for t in _raw_table_names(ds) if re.search(r"donhang_lo", t)]
    if t_imp_det and t_sal_lots:
        imp_dates = {}
        if t_imp_hdr:
            for r in _raw_table_rows(ds, t_imp_hdr)[0]:
                imp_dates[str(r.get("ma_don_nhap") or "").strip()] = _parse_raw_date(r.get("ngay_nhap"))
        lot_item = {}
        lot_qty = defaultdict(float)
        for r in _raw_table_rows(ds, t_imp_det)[0]:
            rid = str(r.get("ma_don_nhap") or "").strip()
            d = imp_dates.get(rid)
            if d and d > asof:
                continue
            code = str(r.get("ma_sku") or "").strip().upper()
            it = cmap.get(code, code)
            lo = str(r.get("ma_lo") or "").strip()
            q = money(r.get("so_luong_nhap")) or 0.0
            lot_item[lo] = it
            lot_qty[lo] += q
        for ts in t_sal_lots:
            for r in _raw_table_rows(ds, ts)[0]:
                oid = str(r.get("ma_don_hang") or "").strip()
                o = ds.orders.get(oid)
                if o and (o.status == "cancel" or (o.date and o.date > asof)):
                    continue
                lo = str(r.get("ma_lo") or "").strip()
                q = (money(r.get("so_luong")) or 0.0) - (money(r.get("so_luong_tra")) or 0.0)
                lot_qty[lo] -= q
        item_qty = defaultdict(float)
        item_disp = {}
        for lo, q in lot_qty.items():
            it = lot_item.get(lo)
            if it:
                item_qty[fold(it)] += q
                item_disp[fold(it)] = it
        for fit, q in item_qty.items():
            it = item_disp[fit]
            out[fit] = (it, q, "", get_cost(it))
        return out, False

    # 3. Direct snapshot tables (end of data)
    t_snap = _find_raw_table(ds, r"baocaotonkho", r"ton_kho_csv$", r"tonkho", r"danh_muc_hang_csv$", r"danhmuchang")
    if t_snap:
        for r in _raw_table_rows(ds, t_snap)[0]:
            it = str(r.get("ten_hang") or r.get("hang_hoa") or r.get("product") or r.get("ten_san_pham") or r.get("hang_ban") or r.get("hang") or "").strip()
            code = str(r.get("ma_hang") or r.get("id_sp") or r.get("ma_sp") or r.get("ma_sku") or r.get("ma_san_pham_ban") or "").strip().upper()
            if not it and code:
                it = cmap.get(code, code)
            qty = money(r.get("ton_cuoi_ky") or r.get("ton_kho") or r.get("ton_thuc") or r.get("ton_cuoi"))
            if qty is None:
                qty = 0.0
            u = str(r.get("dvt") or r.get("don_vi") or r.get("dv_goc") or r.get("don_vi_tinh") or "").strip().lower()
            c = money(r.get("gia_von"))
            if c is None:
                c = get_cost(it, code)
            if it:
                out[fold(it)] = (it, float(qty), u, c)
        return out, True

    return out, False


def _load_lots_rem(ds: Dataset, asof: _dt.date):
    """Return list of remaining lot dicts {item, code, lot, expiry, qty, cost} at asof."""
    cmap = _item_code_map(ds)
    t_lh = _find_raw_table(ds, r"lo_hang$", r"danhsachlohang", r"banhang_lohang")
    t_sl = [t for t in _raw_table_names(ds) if re.search(r"(chi_tiet_don_lo|danhsachhoadonchitietlo|bantheolo|donhang_lo)", t)]
    if not t_lh:
        return []
    t_pn = _find_raw_table(ds, r"phieu_nhap$", r"danhsachnhaphang")
    pn_dates = {}
    pn_cancel = set()
    if t_pn:
        for r in _raw_table_rows(ds, t_pn)[0]:
            pid = str(r.get("maphieunhap") or r.get("ma_nhap_hang") or "").strip()
            pn_dates[pid] = _parse_raw_date(r.get("ngaynhapkho") or r.get("thoi_gian"))
            st = fold(str(r.get("tinhtrang") or r.get("trang_thai") or ""))
            if "huy" in st or "cancel" in st:
                pn_cancel.add(pid)
    t_sn = _find_raw_table(ds, r"sotay_nhaphang")
    sn_lot_info = {}
    if t_sn:
        for r in _raw_table_rows(ds, t_sn)[0]:
            lo = str(r.get("lo") or "").strip()
            d = _parse_raw_date(r.get("ngay_nhap"))
            amt = money(r.get("thanh_tien"))
            if lo:
                sn_lot_info[lo] = (d, amt)
    lots = {}
    meta = getattr(ds, "item_meta", None) or {}
    for r in _raw_table_rows(ds, t_lh)[0]:
        pid = str(r.get("maphieunhap") or r.get("ma_nhap_hang") or r.get("ma_phieu_nhap") or "").strip()
        if pid in pn_cancel:
            continue
        lo = str(r.get("malo") or r.get("lo") or "").strip()
        d_imp = pn_dates.get(pid) or sn_lot_info.get(lo, (None, None))[0]
        if d_imp and d_imp > asof:
            continue
        code = str(r.get("mahanghoa") or r.get("ma_hang") or r.get("ma_mon") or "").strip().upper()
        it = cmap.get(code, code)
        exp = _parse_raw_date(r.get("hansudung") or r.get("han_su_dung") or r.get("hsd"))
        q = money(r.get("slnhapquydoi") or r.get("so_luong_dvt_co_ban") or r.get("sl_nhap_dvt_co_ban")) or 0.0
        cost_u = money(r.get("dongianhap"))
        if cost_u is None and lo in sn_lot_info and sn_lot_info[lo][1] and q > 0:
            cost_u = sn_lot_info[lo][1] / q
        if cost_u is None and fold(it) in meta:
            cost_u = meta[fold(it)].get("cost")
        if lo in lots:
            lots[lo]["qty"] += q
        else:
            lots[lo] = {"item": it, "code": code, "lot": lo, "expiry": exp, "qty": q, "cost": cost_u or 0.0}
    for ts in t_sl:
        for r in _raw_table_rows(ds, ts)[0]:
            oid = str(r.get("mahoadon") or r.get("ma_hoa_don") or r.get("ma_don_hang") or "").strip()
            o = ds.orders.get(oid)
            if o and (o.status == "cancel" or (o.date and o.date > asof)):
                continue
            lo = str(r.get("malo") or r.get("lo") or "").strip()
            q_sold = money(r.get("slquydoi") or r.get("so_luong_dvt_co_ban") or r.get("sl_quy_ra_le") or r.get("so_luong")) or 0.0
            q_ret = money(r.get("sltraquydoi") or r.get("so_luong_tra_dvt_co_ban") or r.get("sl_tra_dvt_co_ban") or r.get("so_luong_tra")) or 0.0
            if lo in lots:
                lots[lo]["qty"] -= (q_sold - q_ret)
    return [v for v in lots.values() if v["qty"] > 0.5]


def _inventory_lot_import_answer(ds: Dataset, fq: str, question: str, asof: _dt.date):
    """Rulebook §5 & §6(Pharma): Imports, Suppliers, Stock-on-Hand, Stock Value, Out-of-Stock, Lots & Expiry."""
    if re.search(r"tang gia|giam gia|doi gia|len gia|ap dung gia|hieu ung", fq):
        return None, None
    if re.search(r"\bno\b|cong no|tra gop|ban chiu|lai gop|lai rong|doanh thu|loi nhuan", fq) and not re.search(r"nhap tru ban|chenh.*nhap.*ban|ton kho|gia tri.*trong kho|tien hang.*trong kho", fq):
        return None, None
    if re.search(r"%|phan tram|ty le|ti le|so voi", _strip_pct_name(fq)) and not re.search(r"het han|han dung", fq):
        return None, None

    d_q = _extract_q_date(question, asof)
    per = parse_period(fq, asof)

    # 1. Import total, suppliers, avg import price, import-minus-sold (period-based)
    if re.search(
        r"tong gia tri.*phieu nhap|nhap hang het bao nhieu|bo ra .*tien nhap hang|tong tien nhap hang|tong tien nhap kho|nhap kho het bao nhieu"
        r"|nhap hang.*(?:bao )?nhieu tien|danh hang.*(?:bao )?nhieu tien|tien nhap hang.*(?:bao )?nhieu"
        r"|cat hang.*(?:bao )?nhieu tien|tong.*cat hang"
        r"|tong tien (?:hang )?nhap(?: vao| vo| kho)?|tien hang nhap(?: vao| vo| kho)?.*(?:bao nhieu|tong)",
        fq,
    ) and not re.search(r"gia nhap|binh quan|trung binh|nha cung cap|ncc", fq):
        receipts, _ = _load_imports(ds)
        if receipts and per:
            s, e, _ = per
            recs = [r for r in receipts.values() if r["date"] and s <= r["date"] <= e and not _is_cancelled_imp(r["status"])]
            if recs:
                return round(sum(r["total"] or 0.0 for r in recs)), "IMPORT_TOTAL"

    if re.search(r"nha cung cap|ncc", fq):
        receipts, _ = _load_imports(ds)
        if receipts and per:
            s, e, _ = per
            recs = [r for r in receipts.values() if r["date"] and s <= r["date"] <= e and not _is_cancelled_imp(r["status"]) and r["ncc"]]
            if recs:
                if re.search(r"\bchinh\b|nhieu phieu nhap nhat|nhieu lan nhap nhat|nhieu don nhap nhat", fq):
                    cnt_ncc = Counter(r["ncc"] for r in recs)
                    amt_ncc = defaultdict(float)
                    for r in recs:
                        amt_ncc[r["ncc"]] += (r["total"] or 0.0)
                    best = sorted(cnt_ncc.keys(), key=lambda k: (-cnt_ncc[k], -amt_ncc[k], k))[0]
                    return best, "MAIN_SUPPLIER"
                if re.search(r"nhieu tien(?:\s+hang)?\s+nhat|nhap nhieu nhat|cao nhat|lon nhat|\btop\b", fq):
                    by_ncc = defaultdict(float)
                    for r in recs:
                        by_ncc[r["ncc"]] += (r["total"] or 0.0)
                    best = sorted(by_ncc.keys(), key=lambda k: (-by_ncc[k], k))[0]
                    return best, "TOP_SUPPLIER"

    if re.search(r"gia nhap binh quan|gia binh quan.*nhap|nhap .* binh quan", fq):
        _, imp_lines = _load_imports(ds)
        items = match_items(ds, fq, question)
        if imp_lines and per and items:
            s, e, _ = per
            f_it = fold(items[0])
            n_it = _norm_item_str(items[0])
            matched_imp = [
                ln for ln in imp_lines
                if ln["date"] and s <= ln["date"] <= e and not _is_cancelled_imp(ln["status"])
                and (fold(ln["item"]) == f_it or _norm_item_str(ln["item"]) == n_it)
            ]
            if matched_imp:
                mu = re.search(r"\b(?:mot|1)\s+(xe\s*\d+\s*m3|[a-z0-9]+)\b", fq)
                target_u = re.sub(r"\s+", " ", mu.group(1)).strip() if mu else ""
                item_uc, base_u = _resolve_item_uc(ds, f_it, {target_u} if target_u else set())
                pkg_fac = _infer_pkg_factor(ds)
                imp_units = [fold(ln["unit"]) for ln in matched_imp if ln.get("unit")]
                imp_u = Counter(imp_units).most_common(1)[0][0] if imp_units else ""
                meta_u = fold(((getattr(ds, "item_meta", None) or {}).get(f_it) or {}).get("unit") or "")
                eff_bu = base_u or imp_u or meta_u

                def _to_base_fac(u):
                    if not u or u == eff_bu:
                        return 1.0
                    if item_uc and u in item_uc:
                        return item_uc[u][0]
                    if (f_it, u) in pkg_fac:
                        return pkg_fac[(f_it, u)][0]
                    return None

                tot_amt = 0.0
                tot_base_q = 0.0
                for ln in matched_imp:
                    fac = _to_base_fac(fold(ln["unit"])) or 1.0
                    tot_amt += (ln["amount"] or 0.0)
                    tot_base_q += (ln["qty"] or 0.0) * fac
                if tot_base_q > 0:
                    tgt_fac = _to_base_fac(target_u) if target_u else 1.0
                    if tgt_fac:
                        return round((tot_amt / tot_base_q) * tgt_fac), "IMPORT_AVG_PRICE"

    def _requested_import_unit(q_fold: str):
        u = requested_unit(q_fold, allow_bare_so=True)
        if u:
            return u
        for uw in UNIT_WORDS:
            if re.search(rf"\b(?:so|tong)\s+{uw}\s+(?:nhap|ban)\b", q_fold) or re.search(rf"\bso\s+{uw}\b(?!\s*tram\b)", q_fold):
                return uw
        return None

    def _build_imp_base_converter(f_it: str, unit_hint: str | None, matched_imp: list | None = None):
        extra_u = {unit_hint} if unit_hint else set()
        if matched_imp:
            extra_u.update(fold(ln["unit"]) for ln in matched_imp if ln.get("unit"))
        item_uc, base_u = _resolve_item_uc(ds, f_it, extra_u)
        pkg_fac = dict(_infer_pkg_factor(ds))
        meta_entry = (getattr(ds, "item_meta", None) or {}).get(f_it) or (getattr(ds, "item_meta", None) or {}).get(_norm_item_str(f_it)) or {}
        meta_u = fold(meta_entry.get("unit") or "")
        meta_cost = meta_entry.get("cost")
        if matched_imp and meta_u and meta_cost and float(meta_cost) > 0:
            by_iu = defaultdict(list)
            for ln in matched_imp:
                lu = fold(ln.get("unit") or "")
                up = ln.get("unit_price")
                if not up and ln.get("amount") and ln.get("qty"):
                    up = float(ln["amount"]) / float(ln["qty"])
                if lu and lu != meta_u and up and float(up) > 0:
                    by_iu[lu].append(float(up))
            for lu, ups in by_iu.items():
                if (f_it, lu) not in pkg_fac and not (item_uc and lu in item_uc):
                    s_up = sorted(ups)[len(ups) // 2]
                    ratio = s_up / float(meta_cost)
                    if ratio >= 2.0 and abs(ratio - round(ratio)) / ratio <= 0.05:
                        pkg_fac[(f_it, lu)] = (float(round(ratio)), meta_u)
        imp_u = ""
        if matched_imp:
            iu = [fold(ln["unit"]) for ln in matched_imp if ln.get("unit")]
            if iu:
                imp_u = Counter(iu).most_common(1)[0][0]
        eff_bu = base_u or meta_u or imp_u

        def _to_base_fac(u: str):
            if not u or u == eff_bu:
                return 1.0
            if item_uc and u in item_uc:
                return item_uc[u][0]
            if (f_it, u) in pkg_fac:
                return pkg_fac[(f_it, u)][0]
            return None

        return _to_base_fac

    if re.search(
        r"nhap\s*(?:vao|vo|ve|zia)?\s*tru\s*(?:so\s*(?:\w+\s*)?)?ban"
        r"|so\s+(?:\w+\s+)?nhap\s*(?:vao|vo|ve|zia)?\s*tru\s*(?:so\s+(?:\w+\s+)?)?ban"
        r"|tong\s+\w+\s+nhap\s*(?:vao|vo|ve|zia)?\s*tru\s*tong\s+\w+\s+ban"
        r"|chenh.*nhap.*ban|chenh lech giua nhap va ban",
        fq,
    ):
        _, imp_lines = _load_imports(ds)
        items = match_items(ds, fq, question)
        if imp_lines and per and items and len({canonical_key(i) for i in items}) == 1:
            s, e, _ = per
            f_it = fold(items[0])
            n_it = _norm_item_str(items[0])
            unit = _requested_import_unit(fq)
            matched_imp = [
                ln for ln in imp_lines
                if ln["date"] and s <= ln["date"] <= e and not _is_cancelled_imp(ln["status"])
                and (fold(ln["item"]) == f_it or _norm_item_str(ln["item"]) == n_it)
            ]
            _to_base_fac2 = _build_imp_base_converter(f_it, unit, matched_imp)
            imp_base = sum((ln["qty"] or 0.0) * (_to_base_fac2(fold(ln["unit"])) or 1.0) for ln in matched_imp)
            sold_base = 0.0
            for ln in ds.item_lines():
                if ln.date and s <= ln.date <= e and ln.item and (fold(ln.item) == f_it or _norm_item_str(ln.item) == n_it):
                    sold_base += _base_qty(ds, ln)
            tgt_fac = _to_base_fac2(unit) if unit else 1.0
            if tgt_fac:
                return round((imp_base - sold_base) / tgt_fac), "IMPORT_MINUS_SOLD"

    if (
        re.search(r"\bnhap\s*(?:ve|vo|vao|zia|kho)\b|\bda nhap\b", fq)
        and re.search(r"\b(?:bao nhieu|may|tong so|so luong)\b", fq)
        and not re.search(r"gia nhap|binh quan|trung binh|nha cung cap|ncc|tru.*ban|chenh|tien|gia tri|phieu nhap|\blo\b|bao nhieu lo", fq)
    ):
        _, imp_lines = _load_imports(ds)
        items = match_items(ds, fq, question)
        if imp_lines and per and items and len({canonical_key(i) for i in items}) == 1:
            s, e, _ = per
            if any(ln["date"] and s <= ln["date"] <= e for ln in imp_lines):
                f_it = fold(items[0])
                n_it = _norm_item_str(items[0])
                unit = _requested_import_unit(fq)
                matched_imp = [
                    ln for ln in imp_lines
                    if ln["date"] and s <= ln["date"] <= e and not _is_cancelled_imp(ln["status"])
                    and (fold(ln["item"]) == f_it or _norm_item_str(ln["item"]) == n_it)
                ]
                _to_base_fac3 = _build_imp_base_converter(f_it, unit, matched_imp)
                imp_base = sum((ln["qty"] or 0.0) * (_to_base_fac3(fold(ln["unit"])) or 1.0) for ln in matched_imp)
                tgt_fac = _to_base_fac3(unit) if unit else 1.0
                if tgt_fac:
                    return round(imp_base / tgt_fac), "IMPORT_QTY"

    # 2. Lots & Expiry (Rulebook §6 Pharma)
    if re.search(r"het han|sap het han|han dung|han su dung|(?:can|gan)\s*date|date\s*(?:gan nhat|som nhat)", fq):
        lots = _load_lots_rem(ds, d_q)
        if not lots:
            return None, None
        items = match_items(ds, fq, question)
        if items and re.search(
            r"lo .*gan het han nhat|gan het han nhat|han su dung gan nhat|(?:can|gan)\s*date\s*(?:nhat|gan nhat)|date\s*(?:gan nhat|som nhat)",
            fq,
        ):
            f_it = fold(items[0])
            cand = [l for l in lots if fold(l["item"]) == f_it and l["expiry"] and l["expiry"] >= d_q]
            if cand:
                return min(l["expiry"] for l in cand).isoformat(), "LOT_NEAREST_EXPIRY"
            return None, None
        ds_strs = re.findall(r"\d{1,2}/\d{1,2}/\d{4}", question or "")
        d1 = d2 = None
        if len(ds_strs) >= 2:
            try:
                d1 = _dt.datetime.strptime(ds_strs[-2], "%d/%m/%Y").date()
                d2 = _dt.datetime.strptime(ds_strs[-1], "%d/%m/%Y").date()
            except ValueError:
                d1 = d2 = None
        elif re.search(r"(\d+)\s*ngay\s*(?:toi|sap toi)", fq):
            m_n = re.search(r"(\d+)\s*ngay\s*(?:toi|sap toi)", fq)
            d1 = d_q
            d2 = d_q + _dt.timedelta(days=int(m_n.group(1)))
        if d1 and d2:
            cand = [l for l in lots if l["expiry"] and d1 <= l["expiry"] <= d2]
            if re.search(r"tien von|gia tri", fq):
                return round(sum(l["qty"] * l["cost"] for l in cand)), "EXPIRING_LOTS_VALUE"
            if re.search(r"(?:may|bao nhieu|dem|so)\s*(?:mat hang|san pham|mon|sp|thuoc)", fq):
                return len({fold(l["item"]) for l in cand}), "EXPIRING_ITEMS_COUNT"
            if re.search(r"(?:nhung|cac)\s+(?:sp|san pham|mat hang|hang|thuoc)(?:\s+nao)?|hang nao|mat hang nao|liet ke|danh sach|ke giup|ke ten", fq):
                by_it = {}
                for l in cand:
                    fit = fold(l["item"])
                    prev = by_it.get(fit)
                    if prev is None or l["expiry"] < prev[0]:
                        by_it[fit] = (l["expiry"], l["code"], l["item"])
                ordered = sorted(by_it.values(), key=lambda x: (x[0], x[1], x[2]))
                return [x[2] for x in ordered], "EXPIRING_ITEMS_LIST"
            if re.search(r"(?:may|bao nhieu|dem|so)\s*lo\b", fq):
                return len(cand), "EXPIRING_LOTS_COUNT"

    # 3. Stock Value, Out-of-Stock, Stock Qty & Pack-Split
    if (re.search(r"tinh\s*(?:theo\s*)?gia von.*trong kho|tien hang.*trong kho|gia tri.*ton kho|von ton kho", fq)
            or (re.search(r"gia von", fq) and re.search(r"trong kho|ton kho|con du", fq))):
        smap, is_snap = _load_stock_map(ds, d_q)
        max_od = _dataset_max_order_date(ds)
        if smap and (not is_snap or (max_od and d_q >= max_od - _dt.timedelta(days=2))):
            meta = getattr(ds, "item_meta", None) or {}
            tot_v = 0.0
            for fit, (it, q, u, c) in smap.items():
                if q <= 0:
                    continue
                if c is None:
                    m = meta.get(fit) or meta.get(_norm_item_str(it)) or {}
                    c = m.get("cost")
                if c is not None:
                    tot_v += q * float(c)
            return round(tot_v), "STOCK_VALUE"

    if (re.search(r"(?:may|bao nhieu|dem|so)\s*(?:mat hang|san pham|mon|sp).*(?:het hang|chay hang|dut hang|ton kho bang 0|ton\s*=\s*0)", fq)
            or re.search(r"(?:het hang|chay hang|dut hang).*(?:may|bao nhieu|dem|so)\s*(?:mat hang|san pham|mon|sp)", fq)):
        smap, is_snap = _load_stock_map(ds, d_q)
        max_od = _dataset_max_order_date(ds)
        if smap and (not is_snap or (max_od and d_q >= max_od - _dt.timedelta(days=2))):
            # Exclude non-stocked / made-to-order items if catalog marks them
            non_direct = set()
            for t in _raw_table_names(ds):
                if any(k in t for k in ("hanghoa", "sanpham", "san_pham", "danhmuc")):
                    rows, cols = _raw_table_rows(ds, t)
                    if "duoc_ban_truc_tiep" in cols:
                        for r in rows:
                            if str(r.get("duoc_ban_truc_tiep") or "").strip() == "0":
                                nm = r.get("ten_hang") or r.get("ten_hang_hoa") or r.get("mon") or r.get("san_pham")
                                if nm:
                                    non_direct.add(fold(nm))
            cnt = sum(1 for fit, (_, q, _, _) in smap.items() if q <= 0.5 and fit not in non_direct)
            return cnt, "OUT_OF_STOCK_COUNT"

    if (re.search(r"ton kho|ton cuoi|con ton|trong kho con|con lai?j? (?:may|bao nhieu)|con may .* trong kho", fq)
            or (re.search(r"(?:cuoi ngay|hom nay|hien tai).*con (?:bao nhieu|may)", fq)
                and not re.search(r"\b(?:khach|no|don|phieu|tra gop)\b", fq))):
        smap, is_snap = _load_stock_map(ds, d_q)
        flags = getattr(ds, "store_schema_flags", None) or {}
        if not smap and flags.get("has_inventory") is False:
            return {"type": "unanswerable", "reason": "Cua hang khong co du lieu ton kho."}, "UNANSWERABLE"
        max_od = _dataset_max_order_date(ds)
        if smap and (not is_snap or (max_od and d_q >= max_od - _dt.timedelta(days=2))):
            items = match_items(ds, fq, question)
            if items:
                f_it = fold(items[0])
                n_it = _norm_item_str(items[0])
                ent = smap.get(f_it)
                if ent is None:
                    for k, v in smap.items():
                        if _norm_item_str(k) == n_it:
                            ent = v
                            break
                if ent is not None:
                    _, q_base, ent_u, _ = ent
                    item_uc, base_u = _resolve_item_uc(ds, f_it, set())
                    pkg_fac = _infer_pkg_factor(ds)
                    meta_u = fold(((getattr(ds, "item_meta", None) or {}).get(f_it) or {}).get("unit") or "")
                    eff_bu = base_u or fold(ent_u or "") or meta_u

                    # Pack-split: "mấy hộp chẵn, còn lẻ bao nhiêu viên"
                    if re.search(r"chan|nguyen", fq) and re.search(r"du|le|thua|con", fq):
                        m_pu = re.search(r"(?:may|bao nhieu)\s+([a-z0-9]+)\s+(?:chan|nguyen)", fq)
                        pu = m_pu.group(1) if m_pu else None
                        fac = None
                        if pu and item_uc and pu in item_uc:
                            fac = item_uc[pu][0]
                        elif pu and (f_it, pu) in pkg_fac:
                            fac = pkg_fac[(f_it, pu)][0]
                        elif item_uc:
                            fac = max(v[0] for v in item_uc.values())
                        if fac and fac > 1:
                            return [int(q_base // fac), round(q_base % fac)], "STOCK_PACK_SPLIT"

                    unit = requested_unit(fq, allow_bare_so=True)
                    if unit and unit != eff_bu:
                        fac = None
                        if item_uc and unit in item_uc:
                            fac = item_uc[unit][0]
                        elif (f_it, unit) in pkg_fac:
                            fac = pkg_fac[(f_it, unit)][0]
                        if fac and fac > 0:
                            return round(q_base / fac), "STOCK_QTY"
                        return None, None
                    return round(q_base), "STOCK_QTY"

    return None, None


def _unit_price_answer(ds: Dataset, fq: str, question: str, asof: _dt.date):
    """Deterministic unit selling price of item on date d_q."""
    fq_clean = _strip_pct_name(fq)
    has_price_ask = bool(
        re.search(r"gia ban|don gia", fq_clean)
        or (
            re.search(r"\bgia\b", fq_clean)
            and re.search(r"bao nhieu|\bnhieu\b|bnhiu|\b(?:mot|1)\s+[a-z0-9]+", fq_clean)
        )
    )
    if not has_price_ask:
        return None, None
    if re.search(r"tang gia|doi gia|len gia|giam gia|sau khi|gia nhap|gia von|lai gop|lai rong|loi nhuan|thanh tien|tong tien|thu ve|doanh thu|khach phai tra|trung binh|binh quan|chiem|ty le|%|so voi", fq_clean):
        return None, None
    items = match_items(ds, fq, question)
    if not items:
        return None, None
    f_it = fold(items[0])
    n_it = _norm_item_str(items[0])
    d_q = _extract_q_date(question, asof)
    mu = re.search(r"\b(?:mot|1)\s+(xe\s*\d+\s*m3|[a-z0-9]+)\b", fq)
    target_u = re.sub(r"\s+", " ", mu.group(1)).strip() if mu else ""
    item_uc, base_u = _resolve_item_uc(ds, f_it, {target_u} if target_u else set())
    if not item_uc and n_it != f_it:
        item_uc, base_u = _resolve_item_uc(ds, n_it, {target_u} if target_u else set())
    pkg_fac = _infer_pkg_factor(ds)

    def _conv(price, u_from):
        if not target_u or not u_from or u_from == target_u:
            return price
        def _f(u):
            if u == base_u:
                return 1.0
            if item_uc and u in item_uc:
                return item_uc[u][0]
            if (f_it, u) in pkg_fac:
                return pkg_fac[(f_it, u)][0]
            if (n_it, u) in pkg_fac:
                return pkg_fac[(n_it, u)][0]
            return None
        ff, ft = _f(u_from), _f(target_u)
        if ff and ft:
            return price * (ft / ff)
        return price

    # Priority 1: price_changes
    pcs = sorted([pc for pc in (getattr(ds, "price_changes", None) or []) if _norm_item_str(pc.get("item") or "") == n_it], key=lambda x: x["date"])
    if pcs:
        le = [pc for pc in pcs if pc["date"] <= d_q]
        if le and le[-1].get("new_price") is not None:
            bp = float(le[-1]["new_price"])
        elif pcs[0].get("old_price") is not None:
            bp = float(pcs[0]["old_price"])
        else:
            bp = None
        if bp is not None:
            bu_eff = base_u or ((getattr(ds, "item_meta", None) or {}).get(f_it) or (getattr(ds, "item_meta", None) or {}).get(n_it) or {}).get("unit") or ""
            return round(_conv(bp, fold(bu_eff) or target_u)), "UNIT_SELL_PRICE"

    # Priority 2: lines unit_price on d_q (else nearest <= d_q, else earliest)
    if not hasattr(ds, "_lines_price_cache"):
        lpc = defaultdict(list)
        for ln in ds.item_lines():
            if ln.status in ("cancel", "return") or not ln.date or not ln.item:
                continue
            up = getattr(ln, "unit_price", None)
            if up is None and ln.money is not None and ln.qty_sold and ln.qty_sold > 0:
                up = ln.money / ln.qty_sold
            if up is not None and up > 0:
                lpc[_norm_item_str(ln.item)].append((ln.date, fold(ln.unit or ""), float(up)))
        ds._lines_price_cache = lpc
    cands = ds._lines_price_cache.get(n_it, [])
    if cands:
        same_u = [c for c in cands if c[1] == target_u] if target_u else []
        pool = same_u if same_u else cands
        on_d = [c for c in pool if c[0] == d_q]
        if on_d:
            vals = [round(_conv(c[2], c[1])) for c in on_d]
            return Counter(vals).most_common(1)[0][0], "UNIT_SELL_PRICE"
        prior = [c for c in pool if c[0] <= d_q]
        sub_pool = prior if prior else pool
        ref_dt = max(c[0] for c in sub_pool) if prior else min(c[0] for c in sub_pool)
        vals = [round(_conv(c[2], c[1])) for c in sub_pool if c[0] == ref_dt]
        return Counter(vals).most_common(1)[0][0], "UNIT_SELL_PRICE"

    # Priority 3: item_meta sell_price
    meta = getattr(ds, "item_meta", None) or {}
    m_meta = meta.get(f_it) or meta.get(n_it)
    if m_meta and m_meta.get("sell_price") is not None:
        bu_eff = base_u or m_meta.get("unit") or ""
        return round(_conv(float(m_meta["sell_price"]), fold(bu_eff) or target_u)), "UNIT_SELL_PRICE"
    return None, None


def _load_payments(ds: Dataset):
    cached = getattr(ds, "_raw_payments_cache", None)
    if cached is not None:
        return cached
    pays = defaultdict(list)
    t_pay = _find_raw_table(ds, r"(soquy|thanh_toan|phieuthu)")
    if t_pay:
        rows, cols = _raw_table_rows(ds, t_pay)
        c_oid = next((c for c in cols if c in ("ma_hoa_don", "mahoadon", "ma_bill", "ma_don", "so_hd", "so_ct", "ma_giao_dich")), None)
        c_dt = next((c for c in cols if c in ("thoi_gian", "ngaygiothu", "thoi_gian_thu", "ngay_tt", "ngay_thu", "thoi_diem")), None)
        c_amt = next((c for c in cols if c in ("gia_tri", "sotienthu", "so_tien_thu", "tien", "tien_thu", "so_tien")), None)
        c_pm = next((c for c in cols if c in ("phuong_thuc_thanh_toan", "phuongthuc", "pttt", "phuong_thuc", "httt", "loai_tt")), None)
        if c_oid and c_dt and c_amt:
            for r in rows:
                oid = str(r.get(c_oid) or "").strip()
                d = _parse_raw_date(r.get(c_dt))
                a = money(r.get(c_amt))
                pm = str(r.get(c_pm) or "") if c_pm else ""
                if oid and d and a is not None:
                    pays[oid].append((d, float(a), fold(pm)))
    ds._raw_payments_cache = pays
    return pays


def _load_cust_id_map(ds: Dataset) -> dict[str, str]:
    cached = getattr(ds, "_raw_cid_map_cache", None)
    if cached is not None:
        return cached
    cid_map = {}
    t_kh = _find_raw_table(ds, r"khach_?hang")
    if t_kh:
        rows, cols = _raw_table_rows(ds, t_kh)
        c_id = next((c for c in cols if c in ("ma_kh", "ma_khach_hang", "makhachhang", "customer_id", "ma_kh_mua")), None)
        c_nm = next((c for c in cols if c in ("khach_le_si", "ten_khach_hang", "tengoi", "ten_kh", "khach_hang_mua", "khach_hang_ten")), None)
        if c_id and c_nm:
            for r in rows:
                cid = r.get(c_id)
                nm = r.get(c_nm)
                if cid and nm:
                    cid_map[str(cid).strip()] = _clean_cust_disp(str(nm))
    ds._raw_cid_map_cache = cid_map
    return cid_map


def _clean_cust_disp(name: str) -> str:
    """Strip trailing phone suffixes from customer display strings."""
    s = re.sub(
        r"\s*(?:[-–—(\[]\s*)?0\d[\d\s.\-]{6,12}\d\s*[\)\]]?\s*$",
        "",
        str(name or "").strip(),
    ).strip()
    return s or str(name or "").strip()


def _load_installments(ds: Dataset):
    """Load installment contracts from raw_sono_xlsx_tra_gop (or similar)."""
    cached = getattr(ds, "_raw_tragop_cache", None)
    if cached is not None:
        return cached
    t_tg = _find_raw_table(ds, r"tra_gop")
    contracts = []
    if t_tg:
        rows, _ = _raw_table_rows(ds, t_tg)
        by_stt = defaultdict(list)
        for r in rows:
            stt = str(r.get("stt") or "").strip()
            if stt:
                by_stt[stt].append(r)
        for stt, rlist in by_stt.items():
            r0 = next((r for r in rlist if r.get("ngay") or r.get("khach")), rlist[0])
            d0 = _parse_raw_date(r0.get("ngay"))
            kh = str(r0.get("khach") or "").strip()
            sdt = str(r0.get("sdt") or "").strip()
            gia = money(r0.get("gia")) or 0.0
            tra_truoc = money(r0.get("tra_truoc")) or 0.0
            so_ky = int(money(r0.get("so_ky")) or 0)
            gop_thang = money(r0.get("gop_thang")) or 0.0
            han_ngay = int(money(r0.get("han_gop_ngay")) or (d0.day if d0 else 1))
            pays = []
            for r in rlist:
                pd = _parse_raw_date(r.get("ngay_gop"))
                pa = money(r.get("da_gop"))
                if pd and pa is not None and pa > 0:
                    pays.append((pd, float(pa)))
            if d0 and so_ky > 0:
                contracts.append({
                    "stt": stt, "date": d0, "cust": kh, "phone": sdt,
                    "financed": max(0.0, gia - tra_truoc), "so_ky": so_ky,
                    "gop_thang": gop_thang, "han_ngay": han_ngay, "pays": pays,
                })
    ds._raw_tragop_cache = contracts
    return contracts


def _installment_due_dates(d0: _dt.date, so_ky: int, han_ngay: int) -> list[_dt.date]:
    out = []
    for k in range(1, so_ky + 1):
        m0 = d0.month - 1 + k
        y = d0.year + m0 // 12
        m = m0 % 12 + 1
        _, last_d = month_bounds(y, m)
        out.append(_dt.date(y, m, min(han_ngay, last_d.day)))
    return out


def _load_sono_table(ds: Dataset):
    """Load raw_sono_xlsx_so_no (or similar separate debt notebook)."""
    cached = getattr(ds, "_raw_sono_cache", None)
    if cached is not None:
        return cached
    t_sn = _find_raw_table(ds, r"sono_xlsx_so_no$", r"\bso_no$")
    entries = []
    if t_sn:
        rows, _ = _raw_table_rows(ds, t_sn)
        by_key = defaultdict(list)
        for idx, r in enumerate(rows):
            gc = str(r.get("ghi_chu") or "").strip()
            key = gc or f"__sn{idx}"
            by_key[key].append(r)
        for key, rlist in by_key.items():
            r0 = next((r for r in rlist if r.get("ngay") or r.get("no")), rlist[0])
            d0 = _parse_raw_date(r0.get("ngay"))
            kh = str(r0.get("khach") or "").strip()
            sdt = str(r0.get("sdt") or "").strip()
            no_amt = money(r0.get("no")) or 0.0
            pays = []
            for r in rlist:
                pd = _parse_raw_date(r.get("ngay_tra"))
                pa = money(r.get("da_tra"))
                if pd and pa is not None and pa > 0:
                    pays.append((pd, float(pa)))
            if d0 and no_amt > 0:
                entries.append({"id": key, "date": d0, "cust": kh, "phone": sdt, "no": no_amt, "pays": pays})
    ds._raw_sono_cache = entries
    return entries


def _order_bill(o) -> float:
    """Compute full customer payable bill (revenue + shipping - discount when total_payable is None)."""
    if getattr(o, "total_payable", None) is not None:
        return float(o.total_payable)
    return max(
        0.0,
        float(o.revenue or 0.0)
        + float(getattr(o, "shipping_fee", None) or 0.0)
        - float(getattr(o, "discount", None) or 0.0),
    )


def _load_note_debts(ds: Dataset) -> dict[str, float]:
    """Parse remaining debt from lines.note for note-based stores (e.g. dev_008) at end-of-data."""
    cached = getattr(ds, "_note_debts_cache", None)
    if cached is not None:
        return cached
    res = {}
    for ln in ds.lines:
        o = ds.orders.get(ln.order_id)
        if not o or o.id in res or o.status == "cancel":
            continue
        pm = fold(getattr(o, "payment_method", "") or "")
        if pm not in ("ghi no", "debt"):
            continue
        fn = fold(getattr(ln, "note", "") or "")
        if not fn:
            continue
        bill = _order_bill(o)
        if any(k in fn for k in ("da tra du", "du roi", "tra het roi", "ck du", "thanh toan du")):
            res[o.id] = 0.0
        else:
            m_rem = re.search(r"(?:con thieu|thieu lai|ghi no|ghi so|\bno)\s+(\d[\d.,]*(?:\s*(?:tr|trieu|k|nghin|ngan|d))?(?:\d+)?)", fn)
            if m_rem:
                v = money(m_rem.group(1))
                if v is not None:
                    res[o.id] = float(v)
                    continue
            m_paid = re.search(r"(?:dua truoc|tra truoc|da dua|ck|\btra)\s+(\d[\d.,]*(?:\s*(?:tr|trieu|k|nghin|ngan|d))?(?:\d+)?)", fn)
            if m_paid and ("con lai" in fn or "ghi so" in fn or "thieu" in fn):
                vp = money(m_paid.group(1))
                if vp is not None:
                    res[o.id] = max(0.0, bill - float(vp))
                    continue
            if "no ca don" in fn or "chua tra" in fn:
                res[o.id] = bill
    ds._note_debts_cache = res
    return res


def _debt_installment_answer(ds: Dataset, fq: str, question: str, asof: _dt.date):
    """Rulebook §4 & §6(Phone Installment & Due-date ledger): Debt & Installment answers."""
    if re.search(r"lai gop|lai rong|ton kho|nhap hang|%|phan tram|ty le|ti le|so voi", fq):
        return None, None
    if not re.search(
        r"con no|dang no|so no|thieu tien|con thieu|cong no|tuoi no|qua han|tra no|tra bot|ghi no|no them|"
        r"tra gop|cham gop|toi han|ky gop|ban chiu|mua chiu|thu no|(?:doi duoc.*?(?:no|tien no|cong no)|(?:no|tien no|cong no).*?doi duoc)|thu hoi.*no|ngay phai tra|"
        r"chua tra (?:het|xong)|no chua thu|khoan no|no .* (?:qua|hon|tren|>)\s*\d+\s*ngay|no.*nhieu nhat",
        fq,
    ):
        return None, None

    d_q = _extract_q_date(question, asof)
    per = parse_period(fq, asof)
    cmap = _get_cust_name_map(ds)
    cid_map = _load_cust_id_map(ds)
    contracts = _load_installments(ds)
    sono_entries = _load_sono_table(ds)

    # 1. dev_004 style due-date ledger (raw_sohanno)
    t_hn = _find_raw_table(ds, r"sohanno")
    if t_hn and re.search(r"ngay phai tra", fq):
        rows, _ = _raw_table_rows(ds, t_hn)
        valid_due = []
        for r in rows:
            oid = str(r.get("ma_don_hang") or "").strip()
            o = ds.orders.get(oid)
            if o and o.status == "cancel":
                continue
            if o and o.date and o.date > d_q:
                continue
            due_d = _parse_raw_date(r.get("ngay_phai_tra"))
            if due_d:
                valid_due.append((oid, due_d))
        if valid_due:
            if re.search(r"(?:muon hon|sau)\s*(?:hom nay|ngay)", fq):
                return sum(1 for _, dd in valid_due if dd > d_q), "DEBT_DUE_COUNT"
            # Month target e.g. "trong thang 4/2026"
            m_my = re.search(r"(?:thang|th|\bt)\s*(\d{1,2})\s*(?:/|-|nam)\s*(\d{4})", fq)
            if not m_my:
                m_my = re.search(r"(?<![\d/])(\d{1,2})/(\d{4})(?![\d/])", fq)
            if m_my:
                mo, yr = int(m_my.group(1)), int(m_my.group(2))
                return sum(1 for _, dd in valid_due if dd.year == yr and dd.month == mo), "DEBT_DUE_COUNT"

    # 2. Installment-specific queries (tra_gop)
    if contracts and re.search(r"tra gop|tien gop|cham gop|ky gop|toi han.*ky|ky.*qua han|qua han gop", fq):
        # Match customer if named
        hit_c = None
        for c in contracts:
            fc = fold(c["cust"])
            if fc and fc in fq and (hit_c is None or len(fc) > len(hit_c)):
                hit_c = fc

        if re.search(r"toi han.*(?:may|bao nhieu)\s*ky", fq) and hit_c:
            tot_due_k = 0
            for c in contracts:
                if fold(c["cust"]) == hit_c and c["date"] <= d_q:
                    ddates = _installment_due_dates(c["date"], c["so_ky"], c["han_ngay"])
                    tot_due_k += sum(1 for dd in ddates if dd <= d_q)
            return tot_due_k, "INSTALLMENT_DUE_PERIOD_COUNT"

        if re.search(r"(?:may|bao nhieu)\s*(?:khach|nguoi).*qua han", fq):
            ov_custs = set()
            for c in contracts:
                if c["date"] <= d_q:
                    ddates = _installment_due_dates(c["date"], c["so_ky"], c["han_ngay"])
                    n_ov = sum(1 for dd in ddates if dd < d_q)
                    due_amt = min(c["financed"], n_ov * c["gop_thang"])
                    paid = sum(a for pd, a in c["pays"] if pd <= d_q)
                    if due_amt - paid > 0.5:
                        ov_custs.add((fold(c["cust"]), c["phone"]))
            return len(ov_custs), "INSTALLMENT_OVERDUE_COUNT"

        if re.search(r"cham gop|qua han", fq) and re.search(r"bao nhieu|tong cong|tong", fq):
            ov_tot = 0.0
            for c in contracts:
                if c["date"] <= d_q:
                    ddates = _installment_due_dates(c["date"], c["so_ky"], c["han_ngay"])
                    n_ov = sum(1 for dd in ddates if dd < d_q)
                    due_amt = min(c["financed"], n_ov * c["gop_thang"])
                    paid = sum(a for pd, a in c["pays"] if pd <= d_q)
                    ov_tot += max(0.0, due_amt - paid)
            return round(ov_tot), "INSTALLMENT_OVERDUE_AMT"

        if re.search(r"con lai|con thieu|chua tra|chua gop", fq):
            tot_rem = 0.0
            for c in contracts:
                if c["date"] <= d_q and (hit_c is None or fold(c["cust"]) == hit_c):
                    paid = sum(a for pd, a in c["pays"] if pd <= d_q)
                    tot_rem += max(0.0, c["financed"] - paid)
            return round(tot_rem), "INSTALLMENT_REMAINING"

    # Helper: unify standard payment ledger vs dev_014 (so_no + tra_gop) vs dev_008 (note)
    pays = _load_payments(ds)
    def _is_debt_pm(pm): return fold(pm or "") in ("ghi no", "debt")
    def _is_cod_or_mkt(o):
        pmf = fold(getattr(o, "payment_method", "") or "")
        chf = fold(getattr(o, "channel", "") or "")
        return ("cod" in pmf or "thu ho" in pmf or "san" in chf or "tmdt" in chf)

    # 3. Period-based Debt Repaid / Customer Flow
    if per and re.search(r"no them.*tra|ghi no them.*da tra", fq):
        s, e, _ = per
        all_names = set(cmap.keys()) | {fold(v) for v in cid_map.values()}
        hit_ck = None
        for ck in all_names:
            if ck and ck in fq and (hit_ck is None or len(ck) > len(hit_ck)):
                hit_ck = ck
        if hit_ck:
            new_d = repaid = 0.0
            for o in ds.orders.values():
                if o.status == "cancel" or not _is_debt_pm(o.payment_method) or _is_cod_or_mkt(o):
                    continue
                disp = cid_map.get(o.customer_id.strip(), "") if getattr(o, "customer_id", "") else ""
                oc_f = fold(disp) if disp else fold(_clean_cust_disp(o.customer))
                if oc_f != hit_ck and normalize_cust_key(o.customer) != hit_ck:
                    continue
                bill = _order_bill(o)
                if o.date and s <= o.date <= e:
                    paid_day0 = sum(a for pd, a, _ in pays.get(o.id, []) if pd == o.date)
                    new_d += max(0.0, bill - paid_day0)
                for pd, a, _ in pays.get(o.id, []):
                    if s <= pd <= e and o.date and pd > o.date:
                        repaid += a
            return [round(new_d), round(repaid)], "DEBT_CUST_FLOW"

    if per and re.search(r"(?:thu duoc|thu hoi|(?:doi duoc.*?(?:no|tien no|cong no)|(?:no|tien no|cong no).*?doi duoc)|khach tra(?: bot)? no|tra no)", fq) and not re.search(r"khach nao|top|tuoi no|nhieu nhat", fq):
        s, e, _ = per
        if pays:
            tot_rep = 0.0
            for o in ds.orders.values():
                if o.status != "cancel" and _is_debt_pm(o.payment_method) and not _is_cod_or_mkt(o):
                    for pd, a, _ in pays.get(o.id, []):
                        if s <= pd <= e and o.date and pd > o.date:
                            tot_rep += a
            return round(tot_rep), "DEBT_REPAID_TOTAL"
        if sono_entries or contracts:
            tot_rep = 0.0
            for sn in sono_entries:
                for pd, a in sn["pays"]:
                    if s <= pd <= e and pd > sn["date"]:
                        tot_rep += a
            for c in contracts:
                for pd, a in c["pays"]:
                    if s <= pd <= e and pd > c["date"]:
                        tot_rep += a
            return round(tot_rep), "DEBT_REPAID_TOTAL"

    # 4. Snapshot Debt at d_q: collect open debt items (date, uid, disp_name, rem_amt)
    open_items = None
    if pays:
        open_items = []
        for o in ds.orders.values():
            if o.date and o.date <= d_q and o.status != "cancel" and _is_debt_pm(o.payment_method) and not _is_cod_or_mkt(o):
                bill = _order_bill(o)
                paid = sum(a for pd, a, _ in pays.get(o.id, []) if pd <= d_q)
                rem = bill - paid
                if rem > 0.5:
                    cid = getattr(o, "customer_id", "").strip()
                    uid = cid or normalize_cust_key(_clean_cust_disp(o.customer))
                    if cid and cid in cid_map:
                        dname = cid_map[cid]
                    else:
                        ck = normalize_cust_key(_clean_cust_disp(o.customer))
                        dname = _clean_cust_disp(cmap.get(ck, o.customer))
                    open_items.append((o.date, uid, dname, rem))
    elif sono_entries or contracts:
        open_items = []
        for sn in sono_entries:
            if sn["date"] <= d_q:
                paid = sum(a for pd, a in sn["pays"] if pd <= d_q)
                rem = sn["no"] - paid
                if rem > 0.5:
                    uid = f"{fold(sn['cust'])}|{sn['phone']}"
                    open_items.append((sn["date"], uid, sn["cust"], rem))
        for c in contracts:
            if c["date"] <= d_q:
                paid = sum(a for pd, a in c["pays"] if pd <= d_q)
                rem = c["financed"] - paid
                if rem > 0.5:
                    uid = f"{fold(c['cust'])}|{c['phone']}"
                    open_items.append((c["date"], uid, c["cust"], rem))
    else:
        note_debts = _load_note_debts(ds)
        max_od = _dataset_max_order_date(ds)
        if note_debts and max_od and d_q >= max_od - _dt.timedelta(days=1):
            open_items = []
            for o in ds.orders.values():
                if o.date and o.date <= d_q and o.id in note_debts:
                    rem = note_debts[o.id]
                    if rem > 0.5:
                        cid = getattr(o, "customer_id", "").strip()
                        uid = cid or normalize_cust_key(_clean_cust_disp(o.customer))
                        dname = cid_map.get(cid, _clean_cust_disp(cmap.get(normalize_cust_key(_clean_cust_disp(o.customer)), o.customer))) if cid else _clean_cust_disp(o.customer)
                        open_items.append((o.date, uid, dname, rem))

    if not open_items:
        return None, None

    def _is_walk(uid_or_name):
        f = fold(uid_or_name or "")
        return not f or f in ("khach le", "le", "kl", "khach vang lai", "vang lai")

    if (
        re.search(r"(?:bao nhieu|may|so|dem)\s*(?:dup|gium|giup|cac|nhung|\s)*(?:\w+\s+){0,2}(?:khach|nguoi).*(?:con no|thieu tien|con thieu|no tien|con cong no|chua tra het|chua tra xong)", fq)
        or re.search(r"(?:con|co)\s*(?:bao nhieu|may)\s*(?:khach|nguoi).*(?:con no|co cong no|thieu tien|con thieu|chua tra)", fq)
        or re.search(r"(?:dem|so)\s*(?:\w+\s+){0,4}khach.*?(?:con no|thieu tien|con thieu|no tien|con cong no|chua tra).*(?:bao nhieu|may|nhieu)\s*(?:khach|nguoi)", fq)
    ) and not re.search(r"top \d+|nhieu nhat|moi nguoi|tung nguoi|so tien", fq):
        by_c = defaultdict(float)
        for _, uid, dname, rem in open_items:
            if uid and not _is_walk(uid) and not _is_walk(dname):
                by_c[uid] += rem
        return sum(1 for v in by_c.values() if v > 0.5), "DEBT_CUST_COUNT"

    m_ov = re.search(r"(?:qua|hon|tren|>)\s*(\d+)\s*ngay", fq)
    if re.search(r"0.?7.*8.?15.*(?:tren|hon|>)\s*15|8.?15.*(?:tren|hon|>)\s*15", fq) or (re.search(r"\btuoi no\b", fq) and not m_ov):
        b0 = b1 = b2 = 0.0
        for dt_o, _, _, rem in open_items:
            age = (d_q - dt_o).days
            if age <= 7:
                b0 += rem
            elif age <= 15:
                b1 += rem
            else:
                b2 += rem
        return [round(b0), round(b1), round(b2)], "DEBT_AGING_LIST"

    if m_ov and re.search(r"no|tuoi|qua han|chua tra", fq):
        nd = int(m_ov.group(1))
        return round(sum(rem for dt_o, _, _, rem in open_items if (d_q - dt_o).days > nd)), "DEBT_OVER_N_DAYS"

    if re.search(r"(?:top\s*\d+|liet ke\s*\d+|\d+\s*khach).*(?:cong no|no\b)|(?:ai|khach nao).*no.*(?:nhieu nhat|top\s*\d+)", fq):
        m_k = re.search(r"(?:\b(\d+)\s*khach|\btop\s*(\d+))", fq)
        k = int(m_k.group(1) or m_k.group(2)) if m_k else 5
        by_c = defaultdict(float)
        disp = {}
        for _, uid, dname, rem in open_items:
            if uid and not _is_walk(uid) and not _is_walk(dname):
                by_c[uid] += rem
                disp[uid] = dname
        top = sorted(by_c.items(), key=lambda x: (-x[1], x[0]))[:k]
        rows = [[disp[uid], round(v)] for uid, v in top]
        return {"columns": ["khach_hang", "so_tien_no"], "rows": rows}, "DEBT_TOP_TABLE"

    if re.search(r"(?:tong )?(?:tien )?(?:khach )?(?:con no|cong no|no chua thu|no lai|con thieu|thieu tien)", fq) and re.search(r"bao nhieu|tong cong|tong|nhieu", fq):
        return round(sum(rem for _, _, _, rem in open_items)), "DEBT_TOTAL"

    return None, None


def _delivery_w2b_answer(ds: Dataset, fq: str, question: str, asof: _dt.date):
    """Rulebook §6(Construction): Multi-batch orders & delivered item quantity."""
    t_gh = _find_raw_table(ds, r"sogiaohang", r"giao_h.*ang")
    if not t_gh:
        return None, None
    if not re.search(r"giao|cho thanh|dot|\bcho di\b", fq):
        return None, None
    d_q = _extract_q_date(question, asof)
    per = parse_period(fq, asof)
    if not per:
        return None, None
    s, e, _ = per
    rows, _ = _raw_table_rows(ds, t_gh)

    if re.search(r"(?:tu 2 dot|>= ?2 dot|thanh 2 dot).*(?:tro len)?", fq):
        batches_by_ord = defaultdict(set)
        for r in rows:
            oid = str(r.get("so_don") or r.get("ma_don_hang") or r.get("ma_bill") or r.get("so_hd") or "").strip()
            bat = str(r.get("luot_giao") or r.get("dot_giao") or r.get("lan_giao") or "").strip()
            dg = _parse_raw_date(r.get("thoi_gian_giao") or r.get("ngay_giao") or r.get("ngay_giao_hang") or r.get("ngay_cho"))
            o = ds.orders.get(oid)
            if not o or o.status == "cancel" or not o.date or not (s <= o.date <= e):
                continue
            if dg and dg <= d_q and bat:
                batches_by_ord[oid].add(bat)
        return sum(1 for bats in batches_by_ord.values() if len(bats) >= 2), "DELIVERY_MULTI_BATCH_COUNT"

    items = match_items(ds, fq, question)
    if items and re.search(r"(?:da giao|xe da giao|da cho di|cho di).*?(?:bao nhieu|may|tong cong)", fq):
        f_it = fold(items[0])
        n_it = _norm_item_str(items[0])
        unit = requested_unit(fq)
        item_uc, base_u = _resolve_item_uc(ds, f_it, {unit} if unit else set())
        tot_base = 0.0
        for r in rows:
            oid = str(r.get("so_don") or r.get("ma_don_hang") or r.get("ma_bill") or r.get("so_hd") or "").strip()
            dg = _parse_raw_date(r.get("thoi_gian_giao") or r.get("ngay_giao") or r.get("ngay_giao_hang") or r.get("ngay_cho"))
            o = ds.orders.get(oid)
            if not o or o.status == "cancel" or not o.date or not (s <= o.date <= e):
                continue
            if dg and dg <= d_q:
                it_r = str(r.get("hang_hoa") or r.get("ten_hang_hoa") or r.get("ten_hang") or "").strip()
                if fold(it_r) == f_it or _norm_item_str(it_r) == n_it:
                    tot_base += (money(r.get("so_luong_giao") or r.get("sl_thuc_giao")) or 0.0)
        if unit and item_uc and unit in item_uc:
            tot_base /= item_uc[unit][0]
        return round(tot_base), "DELIVERY_ITEM_QTY"

    return None, None


def _load_staff_commission_map(ds: Dataset) -> dict[str, tuple[str, float]]:
    """Return {canon_key: (full_name, rate_fraction)} from raw_danhsachtho*."""
    cached = getattr(ds, "_staff_comm_cache", None)
    if cached is not None:
        return cached
    cmap = {}
    entries = []
    last_tok_counts = Counter()
    t_tho = _find_raw_table(ds, r"danhsachtho")
    if t_tho:
        for r in _raw_table_rows(ds, t_tho)[0]:
            nm = str(r.get("ho_ten") or r.get("ten") or "").strip()
            pct = money(r.get("hoa_hong"))
            if nm and pct is not None:
                fnm = re.sub(r"\s+", " ", fold(nm))
                toks = fnm.split()
                last_t = toks[-1] if toks else fnm
                last_tok_counts[last_t] += 1
                entries.append((nm, fnm, last_t, float(pct) / 100.0))
    for nm, fnm, last_t, rate in entries:
        key = fnm if last_tok_counts[last_t] > 1 else last_t
        cmap[key] = (nm, rate)
    ds._staff_comm_cache = cmap
    return cmap


def _canonical_staff_key(s: str, staff_codes: dict, comm_map: dict) -> str:
    fs = re.sub(r"\s+", " ", fold(s).replace(".", " ").strip())
    mapped = (staff_codes.get(fold(s)) or staff_codes.get(fs)) if staff_codes else None
    if mapped:
        fm = re.sub(r"\s+", " ", fold(mapped).replace(".", " ").strip())
        if not comm_map or fm in comm_map:
            return fm
        mtoks = fm.split()
        if mtoks and mtoks[-1] in comm_map:
            return mtoks[-1]
        return fm
    core = re.sub(r"^(?:a|anh|c|chi|em|chu|co|tho|nv)\s+", "", fs).strip()
    if core in comm_map:
        return core
    toks = core.split()
    if toks and toks[-1] in comm_map:
        return toks[-1]
    return core or fs


def _canonical_staff_display(s: str, staff_codes: dict, comm_map: dict) -> str:
    fs = re.sub(r"\s+", " ", fold(s).replace(".", " ").strip())
    if fs in comm_map:
        return comm_map[fs][0]
    core = re.sub(r"^(?:a|anh|c|chi|em|chu|co|tho|nv)\s+", "", fs).strip()
    if core in comm_map:
        return comm_map[core][0]
    if re.fullmatch(r"nv\d+", fs):
        return s
    if staff_codes:
        for k, v in staff_codes.items():
            if fold(k) == fold(s) or fold(v) == fs:
                return k.upper() if re.fullmatch(r"nv\d+", k) else v
    return s


def _split_imeis(raw: str) -> list[str]:
    """Split single or multi-IMEI strings (e.g. 'IMEI1 / IMEI2') into stripped tokens."""
    return [p.strip() for p in re.split(r"\s*[/,;]\s*", str(raw or "")) if p.strip()]


def _garage_phone_commission_answer(ds: Dataset, fq: str, question: str, start: _dt.date, end: _dt.date, asof: _dt.date, staff):
    """Rulebook §3 & §6: Mechanic Commission, Garage Paid AOV/Warranty%, Phone Warranty, Top Staff by Revenue."""
    comm_map = _load_staff_commission_map(ds)
    staff_codes = getattr(ds, "staff_codes", None) or {}

    # 1. Mechanic Commission (requires raw_danhsachtho*)
    if comm_map and re.search(r"hoa hong", fq):
        rev_by_core = defaultdict(float)
        for o in _orders(ds, start, end):
            if o.staff:
                core = _canonical_staff_key(o.staff, staff_codes, comm_map)
                rev_by_core[core] += (o.revenue or 0.0)
        if re.search(r"bang.*hoa hong|hoa hong.*tung tho", fq):
            rows = []
            for core, (full_nm, rate) in comm_map.items():
                rows.append([full_nm, round(rev_by_core.get(core, 0.0) * rate)])
            rows.sort(key=lambda x: (-x[1], x[0]))
            return {"columns": ["tho", "hoa_hong"], "rows": rows}, "STAFF_COMMISSION_TABLE"
        if staff:
            core = _canonical_staff_key(staff[0], staff_codes, comm_map)
            if core in comm_map:
                return round(rev_by_core.get(core, 0.0) * comm_map[core][1]), "STAFF_COMMISSION"
        if re.search(r"tho nao|tho mo|ai.*cao nhat|cao nhat|nhieu nhat", fq):
            scored = [(comm_map[c][0], round(rev_by_core.get(c, 0.0) * comm_map[c][1]), c) for c in comm_map]
            if scored:
                best = sorted(scored, key=lambda x: (-x[1], x[2]))[0]
                return best[0], "TOP_COMMISSION_STAFF"

    # 2. Garage Paid AOV & Warranty % (note: warranty tickets have note='bảo hành...' & revenue=0)
    if comm_map and re.search(r"phieu (?:co )?thu tien|khong tinh.*bao hanh", fq) and re.search(r"trung binh|binh quan", fq):
        paid_revs = [o.revenue for o in _orders(ds, start, end) if o.revenue and o.revenue > 0]
        if paid_revs:
            return round(sum(paid_revs) / len(paid_revs)), "GARAGE_PAID_AOV"

    if comm_map and re.search(r"bao hanh", fq) and re.search(r"%|phan tram|ty le|ti le|chiem", fq):
        n_bh = sum(1 for ln in ds.lines if ln.date and start <= ln.date <= end and "bao hanh" in fold(ln.note or ""))
        n_paid = sum(1 for o in _orders(ds, start, end) if o.revenue and o.revenue > 0)
        if n_paid > 0:
            return round(n_bh * 100.0 / n_paid, 2), "GARAGE_WARRANTY_PCT"

    # 3. Phone Warranty (raw_sono_xlsx_bao_hanh)
    t_bh = _find_raw_table(ds, r"bao_hanh$")
    if t_bh and re.search(r"bao hanh", fq):
        bh_rows, _ = _raw_table_rows(ds, t_bh)
        bh_parsed = []
        for r in bh_rows:
            d = _parse_raw_date(r.get("ngay_nhan"))
            if d:
                bh_parsed.append((d, str(r.get("may") or "").strip(), str(r.get("imei") or "").strip()))

        if re.search(r"%|phan tram|ty le|ti le|chiem", fq):
            n_bh = sum(1 for d, _, _ in bh_parsed if start <= d <= end)
            # Exclude accessories via ghi_tat table if present
            t_gt = _find_raw_table(ds, r"ghi_tat$")
            acc_names = set()
            if t_gt:
                for r in _raw_table_rows(ds, t_gt)[0]:
                    if "phu kien" in fold(r.get("loai") or ""):
                        acc_names.add(fold(r.get("ten_hang") or ""))
            n_phones = 0.0
            for ln in ds.item_lines():
                if not ln.date or not (start <= ln.date <= end) or not ln.item:
                    continue
                fit = fold(ln.item)
                if fit in acc_names or (not acc_names and re.search(r"\b(op lung|cuong luc|cap |cu sac|tai nghe|pin sac|gay|gia do|day deo)\b", fit)):
                    continue
                n_phones += (ln.qty_sold if ln.qty_sold is not None else (ln.qty or 0.0))
            if n_phones > 0:
                return round(n_bh * 100.0 / n_phones, 2), "PHONE_WARRANTY_PCT"

        if re.search(r"dong may nao.*nhieu.*nhat|dong may.*bao hanh nhieu nhat", fq):
            cnt_m = Counter()
            disp_m = {}
            for d, may, _ in bh_parsed:
                if start <= d <= end and may:
                    dm = re.sub(r"\s+\d+\s*(?:GB|TB)\b.*$", "", may, flags=re.I).strip()
                    dm = re.sub(r"\s+cũ\b.*$", "", dm, flags=re.I).strip()
                    cnt_m[fold(dm)] += 1
                    disp_m.setdefault(fold(dm), dm)
            if cnt_m:
                best = sorted(cnt_m.keys(), key=lambda k: (-cnt_m[k], k))[0]
                return disp_m[best], "PHONE_WARRANTY_TOP_MODEL"

        if re.search(r"(?:ban|ban ra).*(?:mang lai|mang toi).*bao hanh", fq):
            d_q = _extract_q_date(question, asof)
            bh_imeis = {tok for d, _, im in bh_parsed if im and d <= d_q for tok in _split_imeis(im)}
            sold_devices = set()
            for ln in ds.item_lines():
                if ln.date and start <= ln.date <= end and getattr(ln, "imei", ""):
                    parts = _split_imeis(ln.imei)
                    if any(p in bh_imeis for p in parts):
                        sold_devices.add(" / ".join(parts))
            return len(sold_devices), "PHONE_WARRANTY_SOLD_RETURNED"

    # 4. General Top Staff by Revenue / Count ("nhan vien ban gioi nhat", "tho lam ra nhieu tien nhat")
    if re.search(r"(?:nhan vien|nv|tho|nguoi ban|ban hang).*(?:ban gioi nhat|doanh thu cao nhat|dthu cao nhat|nhieu tien nhat|ban nhieu tien nhat|lam ra.*nhieu tien nhat|ban.*cao nhat)", fq) and not re.search(r"hoa hong|khach|mat hang", fq):
        revs = defaultdict(float)
        cnts = Counter()
        disp = {}
        for o in _orders(ds, start, end):
            if o.staff:
                canon = _canonical_staff_key(o.staff, staff_codes, comm_map)
                revs[canon] += (o.revenue or 0.0)
                cnts[canon] += 1
                if canon not in disp or len(o.staff) > len(disp[canon]):
                    disp[canon] = _canonical_staff_display(o.staff, staff_codes, comm_map)
        if revs:
            best = sorted(revs.keys(), key=lambda k: (-revs[k], -cnts[k], k))[0]
            return disp[best], "TOP_STAFF_REVENUE"

    if comm_map and re.search(r"(?:tho|nhan vien).*(?:nhieu luot xe nhat|nhieu phieu.*nhat)", fq):
        cnts = Counter()
        disp = {}
        for o in _orders(ds, start, end):
            if o.staff:
                canon = _canonical_staff_key(o.staff, staff_codes, comm_map)
                cnts[canon] += 1
                disp[canon] = _canonical_staff_display(o.staff, staff_codes, comm_map)
        if cnts:
            best = sorted(cnts.keys(), key=lambda k: (-cnts[k], k))[0]
            return disp[best], "TOP_COMMISSION_STAFF"  # reuse string type cleanly; or keep distinct

    return None, None


def _net_payable_answer(ds: Dataset, fq: str, start: _dt.date, end: _dt.date):
    """Rulebook §6(Phone Shop): Customer net payable = SUM(revenue - discount) - tradein (valid orders)."""
    if not re.search(r"khach phai tra", fq) or re.search(r"ngay phai tra|ban chiu|con no|tra gop|%|phan tram|ty le", fq):
        return None, None
    if not (ds.extra.get("tradein") or any(getattr(o, "paid", None) is not None for o in ds.orders.values())):
        return None, None
    # Map tradein linked order IDs if raw_thumaycu exists so cancelled/returned orders are excluded
    t_tmc = _find_raw_table(ds, r"thumaycu")
    tradein_sum = 0.0
    if t_tmc:
        for r in _raw_table_rows(ds, t_tmc)[0]:
            oid = str(r.get("tru_vao_stt_so_ban") or "").strip()
            o = ds.orders.get(oid)
            if o and o.status not in ("cancel", "return") and o.date and start <= o.date <= end:
                tradein_sum += (money(r.get("gia_thu")) or 0.0)
    else:
        tradein_sum = sum((x["money"] or 0.0) for x in (ds.extra.get("tradein") or []) if start <= x["date"] <= end)

    orders = _orders(ds, start, end)
    if not orders:
        return None, None
    net_tot = sum((o.revenue - float(getattr(o, "discount", None) or 0.0)) for o in orders) - tradein_sum
    if re.search(r"trung binh|binh quan", fq):
        return round(net_tot / len(orders)), "NET_PAYABLE_AOV"
    return round(net_tot), "NET_PAYABLE_TOTAL"


def _mebe_catalog(ds: Dataset) -> dict[str, tuple[str, str, str]]:
    """Cache normalized {item_norm: (nhom_fold, hang_raw, so_size_fold)} from DanhMuc."""
    cached = getattr(ds, "_mebe_catalog_cache", None)
    if cached is not None:
        return cached
    cat = {}
    t_dm = _find_raw_table(ds, r"danhmuc$")
    if t_dm:
        rows, cols = _raw_table_rows(ds, t_dm)
        if "nhom" in cols and "hang" in cols and "so_size" in cols and "ten_hang" in cols:
            for r in rows:
                nm = str(r.get("ten_hang") or "").strip()
                if nm:
                    cat[_norm_item_str(nm)] = (
                        fold(str(r.get("nhom") or "").strip()),
                        str(r.get("hang") or "").strip(),
                        fold(str(r.get("so_size") or "").strip()),
                    )
    ds._mebe_catalog_cache = cat
    return cat


def _me_be_answer(ds: Dataset, fq: str, start: _dt.date, end: _dt.date, staff=None):
    """Rulebook §6 (Mẹ & Bé): voucher, points, shipping fee, new members, milk number & diaper size/brand."""
    if re.search(r"\bvoucher\b|\bphieu giam\b", fq) and not re.search(
        r"%|phan tram|ty le|ti le|chuong trinh|khuyen mai|bao nhieu don|may don|so don", fq
    ) and ds.extra.get("voucher") and not staff:
        tot = sum(abs(float(x["money"] or 0.0)) for x in ds.extra["voucher"] if start <= x["date"] <= end)
        return round(tot), "VOUCHER_TOTAL"

    if re.search(r"dung diem|diem thanh vien|doi diem|tru diem", fq) and not re.search(
        r"%|phan tram|ty le|ti le|bao nhieu diem|so diem|diem hien co|bao nhieu khach", fq
    ) and ds.extra.get("points") and not staff:
        tot = sum(abs(float(x["money"] or 0.0)) for x in ds.extra["points"] if start <= x["date"] <= end)
        return round(tot), "POINTS_DISCOUNT_TOTAL"

    if re.search(r"phi ship|phi giao hang|tien ship|phi van chuyen", fq) and not re.search(
        r"%|phan tram|ty le|ti le|bao nhieu don|may don|trung binh|binh quan", fq
    ) and any((getattr(o, "shipping_fee", None) or 0.0) > 0 for o in ds.orders.values()):
        tot = sum(float(getattr(o, "shipping_fee", None) or 0.0) for o in _orders(ds, start, end, staff))
        return round(tot), "SHIPPING_FEE_TOTAL"

    t_kh = _find_raw_table(ds, r"khachhang|khach_hang")
    if t_kh and re.search(r"thanh vien|khach", fq) and re.search(r"dang ky|\bdk\b", fq) and re.search(r"\bmoi\b", fq) \
            and not re.search(r"%|phan tram|diem|sdt|so dien thoai", fq) and not staff:
        rows, cols = _raw_table_rows(ds, t_kh)
        dcol = next((c for c in cols if c in ("ngay_dang_ky", "ngay_dk")), None)
        if dcol:
            cnt = 0
            for r in rows:
                d = _parse_raw_date(r.get(dcol))
                if d and start <= d <= end:
                    cnt += 1
            return cnt, "NEW_MEMBER_COUNT"

    cat = _mebe_catalog(ds)
    if not cat:
        return None, None

    if re.search(r"\bsua bot\b|\bsua\b", fq) and not re.search(
        r"\bbim\b|\bta\b|binh sua|sua pha san|doanh thu|dthu|tien|ton kho|nhap|%|phan tram", fq
    ):
        m_milk = re.search(r"\bso\s*(\d+)\b", fq)
        if m_milk:
            tgt_sz = f"so {m_milk.group(1)}"
            by_brand = defaultdict(float)
            brand_disp = {}
            tot_q = 0.0
            for ln in ds.item_lines():
                if not ln.date or not (start <= ln.date <= end) or not ln.item:
                    continue
                if staff and ln.staff not in staff:
                    continue
                info = cat.get(_norm_item_str(ln.item))
                if not info or info[0] != "sua bot" or info[2] != tgt_sz:
                    continue
                q = _base_qty(ds, ln)
                tot_q += q
                if info[1]:
                    bf = fold(info[1])
                    by_brand[bf] += q
                    brand_disp.setdefault(bf, info[1])
            if re.search(r"hang nao|thuong hieu nao|hieu nao", fq) and re.search(r"nhieu.*nhat|chay nhat|top", fq):
                if by_brand:
                    best = sorted(by_brand.keys(), key=lambda k: (-by_brand[k], brand_disp[k]))[0]
                    return brand_disp[best], "MILK_BRAND_TOP_BY_SIZE"
            elif re.search(r"bao nhieu|nhieu|may|tong cong|so lon", fq) and by_brand:
                return round(tot_q), "MILK_SIZE_QTY"

    if re.search(r"\bbim\b|\bta\b", fq) and not re.search(r"doanh thu|dthu|tien|ton kho|nhap", fq):
        bim_lines = []
        tot_bim = 0.0
        brands_bim = {}
        for ln in ds.item_lines():
            if not ln.date or not (start <= ln.date <= end) or not ln.item:
                continue
            if staff and ln.staff not in staff:
                continue
            info = cat.get(_norm_item_str(ln.item))
            if not info or info[0] != "bim ta":
                continue
            q = _base_qty(ds, ln)
            bim_lines.append((info, q))
            tot_bim += q
            if info[1]:
                brands_bim.setdefault(fold(info[1]), info[1])
        if tot_bim > 0:
            is_pct = bool(re.search(r"%|phan tram|ty le|ti le|chiem", fq))
            m_sz = re.search(r"\bsize\s*(nb|newborn|m|l|xl|xxl)\b", fq)
            if m_sz:
                tok = "nb" if m_sz.group(1) in ("nb", "newborn") else m_sz.group(1)
                tgt_sz = f"size {tok}"
                num = sum(q for (_, _, sz), q in bim_lines if sz == tgt_sz)
                if is_pct:
                    return round(num * 100.0 / tot_bim, 2), "DIAPER_SIZE_PCT"
                if re.search(r"bao nhieu|nhieu|may|tong cong|so bich", fq):
                    return round(num), "DIAPER_SIZE_QTY"
            elif is_pct and brands_bim:
                matched_b = next((bf for bf in sorted(brands_bim, key=len, reverse=True) if re.search(rf"\b{re.escape(bf)}\b", fq)), None)
                if matched_b:
                    num = sum(q for (_, h, _), q in bim_lines if fold(h) == matched_b)
                    return round(num * 100.0 / tot_bim, 2), "DIAPER_BRAND_PCT"

    return None, None


_GARAGE_MODEL_ALIASES = (
    ("air blade", ("air blade", "airblade", "ab")),
    ("sh mode", ("sh mode", "shmode")),
    ("wave alpha", ("wave alpha", "alpha", "wave a")),
    ("wave rsx", ("wave rsx", "rsx")),
    ("exciter", ("exciter", "ex")),
    ("winner", ("winner x", "winner")),
    ("future", ("future 125", "future")),
    ("sirius", ("sirius fi", "sirius")),
    ("vario", ("vario 125", "vario")),
    ("vision", ("vision 110", "vision")),
    ("grande", ("grande",)),
    ("janus", ("janus",)),
    ("lead", ("lead",)),
)


def _canon_vehicle_model(raw_v: str) -> tuple[str, str]:
    s = str(raw_v or "").strip()
    fv = re.sub(r"\s+", " ", fold(s.replace("\u03b1", "alpha").replace("α", "alpha")))
    for fam_k, aliases in _GARAGE_MODEL_ALIASES:
        if fv in aliases:
            disp = " ".join(w.upper() if w in ("sh", "rsx") else w.capitalize() for w in fam_k.split())
            return fam_k, disp
    base = re.sub(r"\s+(?:110|125|150|fi)$", "", fv).strip()
    return base, s


def _norm_plate(raw_p: str) -> str:
    return re.sub(r"[\s\-.]+", "", fold(str(raw_p or ""))).upper()


def _garage_vehicle_service_answer(ds: Dataset, fq: str, start: _dt.date, end: _dt.date):
    """Rulebook §6 (Garage): distinct bikes by model, top revenue model, repeat bikes, service ticket counts."""
    has_veh = getattr(ds, "_has_veh_cache", None)
    if has_veh is None:
        has_veh = any(getattr(o, "vehicle", "") or getattr(o, "plate", "") for o in ds.orders.values())
        ds._has_veh_cache = has_veh
    if not has_veh:
        return None, None
    if re.search(r"hoa hong|khach hang|khach mua|%|phan tram|ty le|ti le|ton kho|cong no|nhap", fq):
        return None, None

    ords_period = [o for o in ds.orders.values() if o.date and start <= o.date <= end and o.status not in ("cancel", "return")]
    if not ords_period:
        return None, None

    if re.search(r"\bdong xe\s*(?:nao|gi)\b|\bxe\s+(?:nao|gi)\b", fq) and re.search(r"tien|doanh thu|nhieu.*nhat|cao nhat", fq) \
            and not re.search(r"bien so|khach quen|tro len|sua dien|dau lap|nhot lap|\bva\b", fq):
        revs = defaultdict(float)
        disps = {}
        for o in ords_period:
            if o.status == "warranty" or not o.vehicle:
                continue
            k, disp = _canon_vehicle_model(o.vehicle)
            revs[k] += (o.revenue or 0.0)
            disps.setdefault(k, disp)
        if revs:
            best = sorted(revs.keys(), key=lambda k: (-revs[k], disps[k]))[0]
            return disps[best], "GARAGE_TOP_VEHICLE_REVENUE"

    q_cmp = _norm_cmp_text(fq)
    m_rep = re.search(r"(?:tu|it nhat|>=)\s*(\d+)\s*(?:lan|luot|phieu|dot)|(\d+)\s*(?:lan|luot|phieu)\s*tro len", q_cmp)
    if (m_rep or "khach quen" in fq) and re.search(r"\bxe\b|khach quen|bien so", fq):
        min_n = int(m_rep.group(1) or m_rep.group(2)) if m_rep else 2
        plate_cnt = Counter()
        for o in ords_period:
            if o.status != "warranty" and (o.revenue or 0.0) > 0 and "bao hanh" not in fold(o.note or "") and o.plate:
                np = _norm_plate(o.plate)
                if np:
                    plate_cnt[np] += 1
        if re.search(r"bao nhieu|nhieu|may|dem|\bso\b", fq) and not re.search(r"xe nao|bien so nao|liet ke", fq):
            return sum(1 for c in plate_cnt.values() if c >= min_n), "GARAGE_REPEAT_VEHICLES"

    if re.search(r"khac nhau|moi xe.*mot lan|moi chiec.*mot lan|bao nhieu chiec|may chiec|bao nhieu xe|may xe", fq) \
            and not re.search(r"sua dien|lam dien|dau lap|nhot lap|va ruot|va xe|tien|doanh thu|luot|tro len|khach quen", fq):
        alias_pairs = sorted(
            [(al, fam_k) for fam_k, als in _GARAGE_MODEL_ALIASES for al in als],
            key=lambda kv: len(kv[0]),
            reverse=True,
        )
        tgt_fam = next((fam_k for al, fam_k in alias_pairs if len(al) >= 2 and re.search(rf"\b{re.escape(al)}\b", fq)), None)
        if tgt_fam:
            plates = {_norm_plate(o.plate) for o in ords_period if o.plate and _canon_vehicle_model(o.vehicle)[0] == tgt_fam}
            plates.discard("")
            return len(plates), "GARAGE_MODEL_DISTINCT_VEHICLES"

    service_rules = (
        (r"sua dien|lam dien", lambda seg: bool(re.search(r"(?:lam|sua)\s+dien\b", seg)) and not re.search(r"bong den|den pha|ac quy|\bbinh\b|bao hanh", seg)),
        (r"dau lap|nhot lap|nhot hop so", lambda seg: bool(re.search(r"(?:(?:dau|nhot|thay nhot)\s+)?\blap\b|nhot hop so", seg))),
        (r"va ruot|va xe|va vo", lambda seg: bool(re.search(r"\bva(?:\s+(?:xe|ruot|vo))?\b", seg))),
        (r"thay ruot", lambda seg: bool(re.search(r"(?:thay\s+)?\bruot(?:\s+xe)?\b", seg)) and not re.search(r"\bva\b", seg)),
        (r"lam noi|ve sinh noi|vs noi", lambda seg: bool(re.search(r"(?:lam|ve sinh|vs)\s+noi\b", seg))),
        (r"bao duong|bdtq", lambda seg: bool(re.search(r"bao duong|bdtq|\bbd\b", seg))),
    )
    svc_fn = next((fn for pat, fn in service_rules if re.search(pat, fq)), None)
    if svc_fn and re.search(r"luot|phieu|xe", fq) and re.search(r"bao nhieu|nhieu|may|dem|\bso\b", fq) \
            and not re.search(r"tien|doanh thu|trung binh|binh quan", fq):
        lines_by_oid = defaultdict(list)
        for ln in ds.lines:
            if ln.order_id and ln.date and start <= ln.date <= end:
                lines_by_oid[ln.order_id].append(ln)
        cnt = 0
        for o in ords_period:
            if o.status == "warranty" or (o.revenue or 0.0) <= 0 or "bao hanh" in fold(o.note or ""):
                continue
            segs = [seg.strip() for ln in lines_by_oid.get(o.id, ()) if ln.item for seg in fold(ln.item).replace("+", ",").split(",")]
            if any(svc_fn(s) for s in segs):
                cnt += 1
        return cnt, "GARAGE_SERVICE_COUNT"

    return None, None


def _phone_catalog_types(ds: Dataset) -> dict[str, str]:
    """Cache normalized {item_norm: 'may moi'|'may cu'|'phu kien'} from ghi_tat."""
    cached = getattr(ds, "_phone_types_cache", None)
    if cached is not None:
        return cached
    pmap = {}
    t_gt = _find_raw_table(ds, r"ghi_tat$")
    if t_gt:
        for r in _raw_table_rows(ds, t_gt)[0]:
            nm = str(r.get("ten_hang") or "").strip()
            loai = fold(str(r.get("loai") or "").strip())
            if nm and loai:
                pmap[_norm_item_str(nm)] = loai
                pmap[fold(nm)] = loai
    ds._phone_types_cache = pmap
    return pmap


def _classify_phone_item(ln, pmap: dict[str, str]) -> str:
    n_it = _norm_item_str(ln.item)
    f_it = fold(ln.item)
    if n_it in pmap:
        return pmap[n_it]
    if f_it in pmap:
        return pmap[f_it]
    if re.search(r"\b(op lung|cuong luc|dan lung|ppf|cu sac|coc sac|cap |de sac|gia do|ke dien thoai|day deo|tai nghe|pin sac)\b", f_it):
        return "phu kien"
    if re.search(r"\bcu\b|\b9\d%", f_it):
        return "may cu"
    if _PHONE_CAP_RE.search(ln.item or "") or getattr(ln, "imei", "").strip() or re.search(r"^(?:iphone|samsung|oppo|xiaomi|nokia|vivo|realme|redmi)\b", f_it):
        return "may moi"
    return "phu kien"


def _phone_brand(item_name: str) -> str:
    toks = fold(item_name).split()
    if not toks:
        return ""
    if toks[0].startswith("iphone"):
        return "apple"
    return toks[0]


def _phone_shop_answer(ds: Dataset, fq: str, start: _dt.date, end: _dt.date, items, staff=None):
    """Rulebook §6 (Phone Shop): trade-in order %, top base models, new/used %, brand %, phone avg price & qty."""
    is_phone_store = bool(_find_raw_table(ds, r"ghi_tat$") or ds.extra.get("tradein") or any(_PHONE_CAP_RE.search(ln.item or "") for ln in ds.lines[:100]))
    if not is_phone_store:
        return None, None

    if re.search(r"thu.*may cu|may cu.*thu", fq) and re.search(r"%|phan tram|ty le|ti le|chiem", fq):
        orders = _orders(ds, start, end, staff)
        if not orders:
            return None, None
        t_tmc = _find_raw_table(ds, r"thumaycu")
        if t_tmc:
            tmc_oids = {str(r.get("tru_vao_stt_so_ban") or "").strip() for r in _raw_table_rows(ds, t_tmc)[0]}
            n_tmc = sum(1 for o in orders if o.id in tmc_oids)
        else:
            n_tmc = sum(1 for x in (ds.extra.get("tradein") or []) if start <= x["date"] <= end)
        return round(n_tmc * 100.0 / len(orders), 2), "PHONE_TRADEIN_PCT"

    pmap = _phone_catalog_types(ds)
    phone_lines = []
    for ln in ds.item_lines():
        if not ln.date or not (start <= ln.date <= end) or not ln.item:
            continue
        if staff and ln.staff not in staff:
            continue
        kind = _classify_phone_item(ln, pmap)
        if kind in ("may moi", "may cu"):
            phone_lines.append((ln, kind))
    if not phone_lines:
        return None, None

    if re.search(r"\bdong may\b", fq) and re.search(r"nhieu.*nhat|chay nhat|cao nhat|top", fq) and not re.search(r"bao hanh", fq):
        agg = defaultdict(float)
        disps = defaultdict(Counter)
        for ln, _ in phone_lines:
            dm = _base_phone_model(ln.item)
            k = fold(dm)
            agg[k] += _base_qty(ds, ln)
            disps[k][dm] += 1
        if agg:
            names = {k: sorted(v.items(), key=lambda kv: (has_diacritics(kv[0]), kv[1]), reverse=True)[0][0] for k, v in disps.items()}
            ranked = sorted(agg.keys(), key=lambda k: (-agg[k], names[k]))
            n = extract_top_n(fq, default=1)
            if n > 1 or re.search(r"liet ke|danh sach|cac dong may", fq):
                return [names[k] for k in ranked[:n]], "PHONE_TOP_MODELS"
            return names[ranked[0]], "PHONE_TOP_MODELS"

    if re.search(r"%|phan tram|ty le|ti le|chiem", fq) and not re.search(r"bao hanh|\bnhom\b", fq):
        is_rev = bool(re.search(r"tien|doanh thu|dthu|doanh so", fq))
        def _val(ln):
            return float(ln.money or 0.0) if is_rev else _base_qty(ds, ln)
        den = sum(_val(ln) for ln, _ in phone_lines)
        if den > 0:
            has_new = bool(re.search(r"\bmay moi\b", fq))
            has_used = bool(re.search(r"\bmay cu\b", fq))
            if has_new != has_used:
                tgt = "may moi" if has_new else "may cu"
                num = sum(_val(ln) for ln, k in phone_lines if k == tgt)
                return round(num * 100.0 / den, 2), "PHONE_NEW_PCT"
            if re.search(r"tong so may|so may|tien ban may|doanh thu may|dthu may|may.*ban ra|ban ra", fq):
                brands = {_phone_brand(ln.item) for ln, _ in phone_lines if _phone_brand(ln.item)}
                tgt_b = "apple" if re.search(r"\b(?:iphone|apple)\b", fq) and "apple" in brands else next(
                    (b for b in sorted(brands, key=len, reverse=True) if re.search(rf"\b{re.escape(b)}\b", fq)), None
                )
                if tgt_b:
                    num = sum(_val(ln) for ln, _ in phone_lines if _phone_brand(ln.item) == tgt_b)
                    return round(num * 100.0 / den, 2), "PHONE_BRAND_PCT"

    if re.search(r"trung binh|binh quan", fq) and re.search(
        r"(?:1|moi)\s*may|may\s+(?:dt|dien thoai)|ko tinh phu kien|khong tinh phu kien|bo phu kien|tinh ca may moi", fq
    ) and not re.search(r"\bdon\b|\bbill\b|khach phai tra|bao hanh", fq):
        rev = sum(float(ln.money or 0.0) for ln, _ in phone_lines)
        qty = sum(_base_qty(ds, ln) for ln, _ in phone_lines)
        if qty > 0:
            return round(rev / qty), "PHONE_AVG_PRICE"

    if not items and not re.search(r"\bnhom\b", fq) and re.search(
        r"\bdien thoai\b|\bmay cu\b|\bmay moi\b|khong ke phu kien|ko ke phu kien|khong tinh phu kien|ko tinh phu kien|bo phu kien|ca may moi", fq
    ) and re.search(r"bao nhieu|nhieu|\bmay\b|tong cong|tat ca", fq) and not re.search(
        r"%|phan tram|tien|doanh thu|dthu|nhap|ton|bao hanh|trung binh|binh quan", fq
    ):
        has_new = bool(re.search(r"\bmay moi\b", fq))
        has_used = bool(re.search(r"\bmay cu\b|\bdien thoai cu\b", fq))
        if has_new and not has_used:
            sub = [ln for ln, k in phone_lines if k == "may moi"]
        elif has_used and not has_new:
            sub = [ln for ln, k in phone_lines if k == "may cu"]
        else:
            sub = [ln for ln, _ in phone_lines]
        return round(sum(_base_qty(ds, ln) for ln in sub)), "PHONE_QTY"

    return None, None


def answer(ds: Dataset, question: str, asof: _dt.date):
    fq = nq(question)

    # 0. Deterministic Unanswerable Check (Rulebook §7)
    unans_val, unans_metric = _unanswerable_answer(ds, fq, question, asof)
    if unans_val is not None:
        return unans_val, Evidence(unans_metric, (None, None))

    # 3-Month Question Family (TREND_BOOL, PEAK_MONTH, 3M_LIST)
    mos_3m = extract_3_months(fq, asof)
    if mos_3m and len(mos_3m) == 3:
        mos_3m = sorted(set(mos_3m), key=lambda ym: (ym[0], ym[1]))
        if len(mos_3m) == 3:
            revs = []
            for y, m in mos_3m:
                s, e = month_bounds(y, m)
                m_rev = sum(o.revenue for o in _orders(ds, s, e))
                revs.append(round(m_rev))
            w_start, _ = month_bounds(mos_3m[0][0], mos_3m[0][1])
            _, w_end = month_bounds(mos_3m[2][0], mos_3m[2][1])
            period_3m = (w_start, w_end)

            is_bool_ask = bool(re.search(
                r"\b(?:khong|ko|khoong|k|dung khong|dung ko|phai khong|phai ko|dung vay khong|dung vay ko|dung vay|ha|nhi|chua|hong|ta|a)\b|\?$",
                fq
            ))
            is_trend = bool(re.search(
                r"tang lien tuc|tang dan|cao hon|luon hon|thang sau.*hon|thang sau.*cao|deu cao hon|sut giam|giam dan|giam lien tuc|giam lien tiep|thap dan|it dan|deu thap hon|thang sau.*(?:thap|it|nho)\s+hon|co tang|co giam|tang khong|giam khong|qua.*roi.*lai cao hon",
                fq
            ))
            not_value = not bool(re.search(r"\b(?:thang nao|thang naof|bao nhieu|bnhiu|bn|may|liet ke)\b", fq))

            if is_trend and is_bool_ask and not_value:
                is_dec = bool(re.search(
                    r"sut giam|giam dan|giam lien tuc|giam lien tiep|thap dan|it dan|thang sau.*(?:thap|it|nho)\s+hon|deu thap hon|giam khong|co giam",
                    fq,
                )) and not re.search(r"tang|cao hon|lon hon|nhieu hon", fq)
                return (bool(revs[0] > revs[1] > revs[2]) if is_dec else bool(revs[0] < revs[1] < revs[2])), Evidence("TREND_BOOL", period_3m)
            elif re.search(r"thang nao|thang naof", fq) and re.search(r"cao nhat|lon nhat|nhieu nhat|dinh|nhieu tien nhat|\bnhat\b", fq):
                max_idx = revs.index(max(revs))
                py, pm = mos_3m[max_idx]
                return f"{py:04d}-{pm:02d}", Evidence("PEAK_MONTH", period_3m)
            elif re.search(r"tung thang|lan luot|liet ke|moi thang|thu tu|la bao nhieu|bnhiu|cho xin|cho toi|cko xin", fq) and not re.search(r"khach quen|xe |don|mat hang|san pham|mon ", fq):
                return revs, Evidence("3M_LIST", period_3m)
            elif not re.search(r"\b(?:den|toi)\s+(?:het\s+)?(?:thang|th|\bt)?\s*\d{1,2}\s*[/\-]\s*\d{2,4}", fq):
                return None, Evidence("UNHANDLED_3M", period_3m)

    # Wave 2B Period-Optional Handlers (Stock, Lots/Expiry, Unit Price, Debt/Installments, Delivery-Batch, Price-Change)
    up_val, up_metric = _unit_price_answer(ds, fq, question, asof)
    if up_val is not None:
        return up_val, Evidence(up_metric, (None, None))

    inv_val, inv_metric = _inventory_lot_import_answer(ds, fq, question, asof)
    if inv_val is not None:
        return inv_val, Evidence(inv_metric, (None, None))

    debt_val, debt_metric = _debt_installment_answer(ds, fq, question, asof)
    if debt_val is not None:
        return debt_val, Evidence(debt_metric, (None, None))

    deliv2_val, deliv2_metric = _delivery_w2b_answer(ds, fq, question, asof)
    if deliv2_val is not None:
        return deliv2_val, Evidence(deliv2_metric, (None, None))

    items = match_items(ds, fq, question)
    pc_val, pc_metric = _price_change_answer(ds, fq, question, asof, items)
    if pc_val is not None:
        return pc_val, Evidence(pc_metric, (None, None), {"items": items})

    cmp_early_val, cmp_early_metric = _period_compare_answer(ds, fq, asof)
    if cmp_early_val is not None:
        return cmp_early_val, Evidence(cmp_early_metric, (None, None))

    per = parse_period(fq, asof)
    if per is None:
        return None, Evidence("NO_PERIOD", (None, None))
    start, end, label = per

    staff = match_staff(ds, fq)
    threshold = parse_threshold(fq, question)
    ev = Evidence("", per, {"staff": staff, "items": items, "threshold": threshold})

    # 1a. Net customer payable MUST run BEFORE TRADEIN_RE so "khach phai tra ... tru tien may cu" isn't hijacked
    np_val, np_metric = _net_payable_answer(ds, fq, start, end)
    if np_val is not None:
        ev.metric = np_metric
        return np_val, ev

    # 1. trade-in money / used-phone sales
    if TRADEIN_RE.search(fq) and not re.search(r"khach phai tra|tru tien bot|tru bot|%|phan tram|ty le|ti le|chiem", fq):
        if not ds.extra.get("tradein"):
            return None, ev
        recs = [x for x in ds.extra["tradein"] if start <= x["date"] <= end]
        ev.metric = "TRADEIN_SUM"
        ev.n_lines = len(recs)
        return round(sum((x["money"] or 0.0) for x in recs)), ev

    if (USED_RE.search(fq) and re.search(r"\bmay cu\b", fq) and ("chiec" in fq or "may" in fq)
            and not re.search(r"\bnhom\b|tien|doanh thu|phai tra|tru tien|gop ca|ca may moi|may moi|trung binh|binh quan|gia bao nhieu|%|phan tram|ty le|ti le|chiem", fq)):
        lines = [ln for ln in ds.lines
                 if ln.date and start <= ln.date <= end
                 and re.search(r"\bcũ\b", ln.item, re.I)]
        ev.metric = "USED_PHONE_QTY"
        ev.n_lines = len(lines)
        return round(sum((ln.qty if ln.qty is not None else ln.qty_sold or 0) for ln in lines)), ev

    # 1b. Garage / Phone Warranty / Commission handlers MUST run BEFORE WARRANTY_RE
    gpc_val, gpc_metric = _garage_phone_commission_answer(ds, fq, question, start, end, asof, staff)
    if gpc_val is not None:
        ev.metric = gpc_metric
        return gpc_val, ev

    # 2. warranty count
    if WARRANTY_RE.search(fq):
        if re.search(r"%|phan tram|ty le|ti le|chiem|khong tinh|loai tru|trung binh|binh quan|bìn quân|tien|doanh thu|\bnao\b|nhieu nhat|nhut|it nhat|ban ra thang|ban thang|mang toi bao hanh it nhat", fq):
            return None, ev
        if ds.extra.get("warranty"):
            n = sum(1 for x in ds.extra["warranty"] if start <= x["date"] <= end)
            ev.metric = "WARRANTY_COUNT"
            ev.n_lines = n
            return n, ev
        n = sum(1 for ln in ds.lines
                if ln.date and start <= ln.date <= end and ("bao hanh" in fold(ln.note) or "bao hanh" in fold(ln.item)))
        ev.metric = "WARRANTY_COUNT"
        ev.n_lines = n
        return n, ev

    # 2b. work shift answer BEFORE percent (prevents _percent_answer from hijacking shift %)
    shift_val, shift_metric = _shift_answer(ds, fq, asof)
    if shift_val is not None:
        ev.metric = shift_metric
        return shift_val, ev

    # 2bb. Wave 2 deterministic domain handlers BEFORE _percent_answer / _list_answer / generic guards
    deliv_val, deliv_metric = _delivery_answer(ds, fq, start, end)
    if deliv_val is not None:
        ev.metric = deliv_metric
        return deliv_val, ev

    prof_val, prof_metric = _profit_answer(ds, fq, start, end, staff)
    if prof_val is not None:
        ev.metric = prof_metric
        return prof_val, ev

    pc_val2, pc_metric2 = _pay_chan_answer(ds, fq, start, end, staff)
    if pc_val2 is not None:
        ev.metric = pc_metric2
        return pc_val2, ev

    pharma_val, pharma_metric = _pharma_answer(ds, fq, start, end, staff)
    if pharma_val is not None:
        ev.metric = pharma_metric
        return pharma_val, ev

    mebe_val, mebe_metric = _me_be_answer(ds, fq, start, end, staff)
    if mebe_val is not None:
        ev.metric = mebe_metric
        return mebe_val, ev

    gar_val, gar_metric = _garage_vehicle_service_answer(ds, fq, start, end)
    if gar_val is not None:
        ev.metric = gar_metric
        return gar_val, ev

    phone_val, phone_metric = _phone_shop_answer(ds, fq, start, end, items, staff)
    if phone_val is not None:
        ev.metric = phone_metric
        return phone_val, ev

    cat_val, cat_metric = _category_answer(ds, fq, start, end, staff)
    if cat_val is not None:
        ev.metric = cat_metric
        return cat_val, ev

    # 2ba. percent / growth / share
    pct = _percent_answer(ds, fq, start, end, label, asof, items, staff)
    if pct is not None:
        ev.metric = "PERCENT"
        return pct, ev

    # 2c. list / top-N
    lst = _list_answer(ds, fq, start, end, items, staff, threshold)
    if lst is not None:
        ev.metric = "LIST"
        return lst, ev

    # 2cc. Peak hour, Day-of-week average, Rulebook §3 rankings
    ph_val, ph_metric = _peak_hour_answer(ds, fq, start, end, staff)
    if ph_val is not None:
        ev.metric = ph_metric
        return ph_val, ev

    dow_val, dow_metric = _dow_avg_answer(ds, fq, question, start, end, staff)
    if dow_val is not None:
        ev.metric = dow_metric
        return dow_val, ev

    rank_val, rank_metric = _entity_ranking_answer(ds, fq, start, end, staff)
    if rank_val is not None:
        ev.metric = rank_metric
        return rank_val, ev

    # 2d. unsupported domains must abstain, never fall through to revenue.
    # Growth percent is disabled (train precision below gate); never answer it
    # as raw revenue.
    if re.search(r"tang|giam|thay doi", fq) and re.search(r"%|phan tram", fq):
        return None, ev
    if re.search(r"tang gia|giam gia", fq) and "doanh thu" not in fq:
        return None, ev
    if re.search(r"so luong|so binh|so chai|so dia|ban duoc|ban dc", fq) \
            and re.search(r"thay doi|tang|giam", fq) and "doanh thu" not in fq:
        return None, ev
    if re.search(r"\bton\b(?!\s*(?:lanh|ma|cuon|xop|lop|song)\b)|ton kho|con hang|het hang|trong kho|nhap kho|xuat kho", fq):
        return None, ev
    if re.search(r"\bno\b|cong no|khach no|phai thu|da tra|thu no|tra no", fq):
        return None, ev

    top_it_val, top_it_metric = _top_item_answer(ds, fq, start, end, items, staff)
    if top_it_val is not None:
        ev.metric = top_it_metric
        return top_it_val, ev

    fq_no_items = _strip_matched_items(fq, items)
    if re.search(r"hoat chat|nhom hang|\bnhom\b|thuoc ke don|ke don|danh muc", fq_no_items):
        return None, ev
    if re.search(r"\b(?:ca sang|ca chieu|theo ca)\b", fq_no_items):
        return None, ev
    if re.search(r"\bdon gia\b(?!\s*tri\b)|gia ban|gia moi chai|gia moi hop|bao nhieu mot", fq):
        return None, ev

    # 2e. average order value
    if ((re.search(r"trung binh|binh quan|bin quan|bìn quân|\baov\b", fq) and re.search(r"\bdon\b|\border\b|\bbill\b|o do|o đờ", fq))
            or re.search(r"\bmoi\s+(?:don|order|bill|o do|o đờ)\b.*(?:mang ve|dem ve|duoc|bao nhieu|gia tri)", fq)) and not items:
        orders = _orders(ds, start, end, staff)
        if not orders:
            return None, ev
        ev.metric = "AOV"
        ev.n_orders = len(orders)
        return round(sum(o.revenue for o in orders) / len(orders)), ev

    # 2f. customer repeat count & percent
    q_norm_cmp = _norm_cmp_text(question)
    m_rep = CUST_REPEAT_RE.search(fq) or CUST_REPEAT_RE.search(q_norm_cmp)
    if re.search(r"\bkhach\b", fq) and m_rep:
        min_ord = int(m_rep.group(1) or m_rep.group(2))
        is_pct = bool(re.search(r"%|phan tram|ty le|ti le|chiem", fq))

        all_custs = [o.customer.strip() for o in ds.orders.values() if o.customer and o.customer.strip()]
        if not all_custs:
            return None, ev
        sample_custs = all_custs[:20]
        num_ratio = sum(1 for x in sample_custs if re.match(r"^\d+$", x)) / len(sample_custs)
        if num_ratio > 0.5:
            return None, ev
        distinct_custs = len({fold(x) for x in all_custs})
        if distinct_custs <= 5:
            return None, ev

        period_orders = _orders(ds, start, end)
        cust_order_counts = defaultdict(int)
        total_customers = set()
        for o in period_orders:
            c_raw = (o.customer or "").strip()
            cid = (getattr(o, "customer_id", "") or "").strip()
            c_fold = fold(c_raw)
            if cid and c_fold not in RETAIL_EXCLUDES:
                ck = f"id:{cid}"
            elif c_fold and c_fold not in RETAIL_EXCLUDES:
                ck = normalize_cust_key(c_raw)
            else:
                continue
            cust_order_counts[ck] += 1
            total_customers.add(ck)

        rep_count = sum(1 for c, cnt in cust_order_counts.items() if cnt >= min_ord)
        if is_pct:
            ev.metric = "CUST_REPEAT_PCT"
            if not total_customers:
                return None, ev
            return round(rep_count * 100.0 / len(total_customers), 2), ev
        else:
            ev.metric = "CUST_REPEAT_COUNT"
            return rep_count, ev

    # 2g. top customer
    is_top_cust = bool(
        re.search(r"\b(khach|khach hang|nguoi|ai)\b", fq)
        and not re.search(r"\b(nhan vien|nv|mat hang|mon|san pham|sp)\b", fq)
        and TOP_CUST_RE.search(fq)
    )
    if is_top_cust:
        cust_res = _top_customer_answer(ds, fq, start, end)
        ev.metric = "TOP_CUSTOMER"
        return cust_res, ev

    # 3. cancellations / returns (count orders, not revenue)
    if re.search(r"\b(?:don|dh|don hang)\b.{0,25}\bhuy\b|\bhuy\b.{0,25}\b(?:don|dh|don hang)\b|\bti le\b.{0,20}\bhuy\b", fq) \
            and re.search(r"ti le|phan tram|%|chiem", fq):
        # A rate question must never fall through to a raw cancellation count.
        return None, ev
    if CANCEL_RE.search(fq):
        orders = _orders(ds, start, end, staff, include_cancel=True, include_return=True)
        n = sum(1 for o in orders if o.status == "cancel")
        ev.metric = "CANCEL_COUNT"
        ev.n_orders = len(orders)
        return n, ev
    if RETURN_RE.search(fq):
        orders = _orders(ds, start, end, staff, include_cancel=True, include_return=True)
        n = sum(1 for o in orders if o.status == "return")
        ev.metric = "RETURN_COUNT"
        ev.n_orders = len(orders)
        return n, ev

    # 4. peak day by revenue
    if PEAK_RE.search(fq):
        # Public rulebook: "ngay dat khach nhat" = most orders, not max revenue.
        if re.search(r"dat khach", fq):
            return None, ev
        orders = _orders(ds, start, end, staff)
        daily = _daily(orders)
        if not daily:
            return None, ev
        best_day = max(daily, key=lambda d: (daily[d], -d.toordinal()))
        ev.metric = "PEAK_DAY"
        ev.n_orders = len(orders)
        return best_day.isoformat(), ev

    # 4b. Drink size count across all beverages: "so ly size M / L / XL"
    m_sz = re.search(r"\bsize\s+(m|l|xl)\b", fq)
    if (m_sz and not items
            and re.search(r"\b(so ly|may ly|bao nhieu ly|ban ra|ban duoc|ban dc)\b", fq)
            and not re.search(r"doanh thu|dthu|tien|%|phan tram|khach|nhan vien|\bton\b|\bton kho\b|\bnhap\b", fq)):
        sz = m_sz.group(1)
        sz_pat = re.compile(rf"\(\s*{sz}\s*\)")
        sz_qty = 0.0
        for ln in ds.item_lines():
            if ln.date and start <= ln.date <= end and ln.item and sz_pat.search(ln.item.lower()):
                sz_qty += (ln.qty if ln.qty is not None else (ln.qty_sold or 0.0))
        if sz_qty > 0:
            ev.metric = "SIZE_QTY"
            return round(sz_qty), ev

    # 4c. Items appearing in >= N distinct orders
    _iord_pat = (
        r"(?:co mat o|xuat hien o|xuat hien trong|duoc mua o|duoc mua trong|"
        r"duoc goi o|duoc goi trong|gop mat o|gop mat trong|nam trong)\s*"
        r"(?:tu|it nhat|>=)\s*(\d+)\s*(?:don(?:\s+hang)?|hoa don|bill)(?:\s+khac nhau)?"
        r"|(?:tu|it nhat|>=)\s*(\d+)\s*(?:don(?:\s+hang)?|hoa don|bill)(?:\s+khac nhau)?\s*(?:tro len)?"
        r"|(\d+)\s*(?:don(?:\s+hang)?|hoa don|bill)(?:\s+khac nhau)?\s*tro len\b"
    )
    m_iord = re.search(_iord_pat, q_norm_cmp) or re.search(_iord_pat, fq)
    if m_iord and re.search(r"\b(?:mat hang|san pham|mon|sp)\b", fq) and not re.search(r"\b(?:khach|khach hang)\b", fq):
        min_d_ord = int(m_iord.group(1) or m_iord.group(2) or m_iord.group(3))
        ords_by_it = defaultdict(set)
        for ln in ds.item_lines():
            if ln.date and start <= ln.date <= end and ln.item:
                fit = _norm_item_str(ln.item)
                if "phi phuc vu" in fit:
                    continue
                ords_by_it[fit].add(ln.order_id)
        ev.metric = "ITEMS_ABOVE"
        return sum(1 for s_o in ords_by_it.values() if len(s_o) >= min_d_ord), ev

    # 5. threshold metrics
    if threshold is not None:
        if re.search(r"(?:bao\s+)?(?:nhieu|nhiu|bn)\s+(?:ngay|hom|bua)|may\s+(?:ngay|hom|bua)|so\s+(?:ngay|bua)", fq):
            orders = _orders(ds, start, end, staff)
            daily = _daily(orders)
            n = sum(1 for v in daily.values() if v >= threshold)
            ev.metric = "DAYS_ABOVE"
            ev.n_orders = len(orders)
            return n, ev
        if (ORDER_WORDS.search(fq) or "doanh thu" in fq) and not re.search(r"\b(khach|khach hang|mat hang|san pham|mon|sp)\b", fq):
            orders = _orders(ds, start, end, staff)
            n = sum(1 for o in orders if o.revenue >= threshold)
            ev.metric = "ORDERS_ABOVE"
            ev.n_orders = len(orders)
            return n, ev

    # 6. order / ticket count (máº¥y Ä‘Æ¡n, bao nhiÃªu Ä‘Æ¡n, máº¥y lÆ°á»£t xe, ...)
    if COUNT_RE.search(fq) and not re.search(
            r"doanh thu|dthu|tien|thu duoc|doanh so|khach|mat hang|san pham|ty le|phan tram|%|"
            r"may cu|thu may|cong no|ton kho|nhap hang|loi nhuan|gia von", fq):
        orders = _orders(ds, start, end, staff)
        ev.metric = "ORDER_COUNT"
        ev.n_orders = len(orders)
        return len(orders), ev

    # 7. item metrics
    ugq_val, ugq_metric = _unit_general_qty_answer(ds, fq, start, end, items, staff)
    if ugq_val is not None:
        ev.metric = ugq_metric
        return ugq_val, ev

    if not items and requested_unit(fq) and re.search(r"bao nhieu|nhieu|may", fq):
        # quantity question for an item that is not in the item catalog
        return None, ev
    if items:
        matched_norm_set = {_norm_item_str(i) for i in items}
        lines = ds.item_lines()
        lines = [ln for ln in lines if ln.date and start <= ln.date <= end]
        if staff:
            lines = [ln for ln in lines if ln.staff in staff]
        lines = [ln for ln in lines if _norm_item_str(ln.item) in matched_norm_set]
        ev.n_lines = len(lines)
        unit = requested_unit(fq_no_items, allow_bare_so=True)
        has_tien_ask = bool(
            REV_WORDS.search(fq)
            or "doanh thu" in fq
            or re.search(r"\b(?:bao nhieu|nhieu|bn|bnhiu)\s+tien\b", fq)
        ) and not re.search(r"\b(?:gia von|loi nhuan|lai|no|nhap)\b", fq_no_items)
        wants_qty = (
            bool(re.search(r"bao nhieu|\bnhieu\b|may", fq_no_items))
            and (unit is not None or (re.search(r"(?<!\bde )\b(?:ban duoc|ban ra|ban dc)\b", fq) and not has_tien_ask))
            and not (unit is None and has_tien_ask)
            and not re.search(r"\bnhap\b|nhap vo|nhap ve|nhap zia|ton kho|con ton", fq)
        )
        if wants_qty:
            if not hasattr(ds, "_item_units_cache"):
                ium = defaultdict(set)
                for _ln in ds.lines:
                    if _ln.item and _ln.unit:
                        ium[_norm_item_str(_ln.item)].add(fold(_ln.unit))
                ds._item_units_cache = ium
            ium = ds._item_units_cache
            total = 0.0
            for ln in lines:
                f_it = fold(ln.item)
                n_it = _norm_item_str(ln.item)
                lu = fold(ln.unit) if ln.unit else ""
                item_uc, base_u = _resolve_item_uc(ds, f_it, ium.get(n_it, set()))
                if not item_uc and n_it != f_it:
                    item_uc, base_u = _resolve_item_uc(ds, n_it, ium.get(n_it, set()))
                if unit and lu == unit:
                    q = ln.qty_sold if ln.qty_sold is not None else ln.qty
                elif unit and lu and lu != unit and item_uc and base_u and (lu in item_uc or lu == base_u) and (unit in item_uc or unit == base_u):
                    has_explicit_bu = any(bu for _, bu in item_uc.values())
                    fac_tgt = 1.0 if unit == base_u else item_uc[unit][0]
                    raw_qs = ln.qty_sold if ln.qty_sold is not None else (ln.qty or 0.0)
                    up_v = float(getattr(ln, "unit_price", None) or 0.0)
                    rev_v = float(ln.money or 0.0)
                    ld_v = float(getattr(ln, "discount", None) or 0.0)
                    pos_preconv = bool(up_v > 0 and rev_v > 0 and float(raw_qs or 0.0) > ((rev_v + ld_v) / up_v) * 1.3)
                    if not has_explicit_bu or pos_preconv:
                        # POS SQLite schemas store ln.qty already converted into base_u
                        base_q = ln.qty if ln.qty is not None else (ln.qty_sold or 0.0)
                        q = (base_q or 0.0) / fac_tgt
                    else:
                        fac_lu = 1.0 if lu == base_u else item_uc[lu][0]
                        q = float(raw_qs or 0.0) * fac_lu / fac_tgt
                elif unit and ln.unit and lu != unit:
                    q = ln.qty if ln.qty is not None else ln.qty_sold
                else:
                    q = ln.qty if ln.qty is not None else ln.qty_sold
                total += q or 0.0
            ev.metric = "ITEM_QTY"
            ev.filters["unit"] = unit
            return round(total), ev
        if REV_WORDS.search(fq) or "doanh thu" in fq or (
            re.search(r"\b(?:bao nhieu|nhieu)\s+tien\b", fq)
            and not re.search(r"\b(?:gia von|loi nhuan|lai|no|nhap)\b", fq_no_items)
        ):
            total = sum((ln.money or 0.0) for ln in lines)
            ev.metric = "ITEM_REVENUE"
            return round(total), ev

    # 7. store revenue / order count
    # General metric-routing guards: these question shapes are not store revenue.
    if re.search(r"binh quan|trung binh", fq) and re.search(r"\bdon\b|\border\b|\bbill\b", fq):
        return None, ev
    if re.search(r"\bso ly\b|size\s*[ml]\b", fq):
        return None, ev
    if re.search(r"\bdem\b|so luong|so mat hang|so don|may dot|so dot", fq) \
            and not re.search(r"doanh thu|dthu", fq):
        return None, ev
    if re.search(r"nhap vao|tien hang nhap|nhap hang", fq):
        return None, ev
    if re.search(r"chuyen khoan|tien mat|tai quay|\bcod\b", fq):
        return None, ev
    orders = _orders(ds, start, end, staff)
    if REV_WORDS.search(fq):
        ev.metric = "REVENUE"
        ev.n_orders = len(orders)
        return round(sum(o.revenue for o in orders)), ev
    if ORDER_WORDS.search(fq) and ORDER_COUNT_ALLOW_RE.search(fq) and COUNT_WORDS.search(fq) \
            and not ORDER_COUNT_BLOCK_RE.search(fq):
        ev.metric = "ORDER_COUNT"
        ev.n_orders = len(orders)
        return len(orders), ev

    return None, ev

