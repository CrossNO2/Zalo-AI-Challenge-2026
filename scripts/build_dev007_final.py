# scripts/build_dev007_final.py - CHI GHI reports/. Loai trung theo rulebook muc 8; kiem tra cac cau con lai.
import csv, datetime, re, unicodedata, os, collections, json

ROOT = r"D:\Github\Zalo AI Challenge"
PT = os.path.join(ROOT, "public_test", "public_test")
P  = os.path.join(PT, "data", "dev_007", "chi_tiet_hoa_don.csv")
DM = os.path.join(PT, "data", "dev_007", "danh_muc_hang.csv")
BASE = os.path.join(ROOT, "submissions", "BASELINE_PORTAL_061.jsonl")
OUT = os.path.join(ROOT, "reports", "candidates_review")
EPOCH = datetime.datetime(1899, 12, 30)
CANCEL = {"Đã hủy đơn", "Đã trả hàng"}

def fold(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").replace("\u0111", "d")
    return re.sub(r"\s+", " ", s).strip()

def money(s):
    s = (s or "").strip().lower().replace("vnd", "").replace("đ", "").replace("\u0111", "").replace(" ", "")
    if not s: return 0
    m = re.fullmatch(r"(\d+)(?:[.,](\d+))?tr(\d{1,3})?", s)
    if m:
        whole, frac, sub = m.group(1), m.group(2), m.group(3)
        if frac: return int(round(float(whole + "." + frac) * 1000000))
        return int(whole) * 1000000 + (int(sub) * 1000 if sub else 0)
    m = re.fullmatch(r"(\d+(?:[.,]\d+)?)k", s)
    if m: return int(round(float(m.group(1).replace(",", ".")) * 1000))
    d = re.sub(r"\D", "", s)
    return int(d) if d else 0

def d_dmy(s):
    try: return datetime.datetime.strptime((s or "").strip(), "%d/%m/%Y").date()
    except Exception: return None
def d_serial(s):
    s = (s or "").strip()
    return (EPOCH + datetime.timedelta(days=int(s))).date() if re.fullmatch(r"\d{5}", s) else None
def d_gio(s):
    try: return datetime.datetime.strptime((s or "").strip()[:10], "%Y-%m-%d").date()
    except Exception: return None
def d_comb(r):
    return d_gio(r["Giờ bán"]) or d_dmy(r["Ngày giao dịch"]) or d_serial(r["Ngày giao dịch"])

with open(P, encoding="utf-8-sig", newline="") as f:
    rd = csv.reader(f); header = next(rd); rows_raw = [dict(zip(header, r)) for r in rd]
with open(DM, encoding="utf-8-sig", newline="") as f:
    dm = list(csv.DictReader(f))

# Loai trung nguyen ban (ca dong) - rulebook muc 8
seen, rows_dd = set(), []
for r in rows_raw:
    k = tuple(r.values())
    if k in seen: continue
    seen.add(k); rows_dd.append(r)
print(f"Dong goc: {len(rows_raw)} | sau loai trung: {len(rows_dd)} | da bo: {len(rows_raw)-len(rows_dd)}")

# Dong trong: co Thanh tien khong
blank = [r for r in rows_dd if not r["Mã bill"].strip()]
blank_money = [r for r in blank if r["Thành tiền"].strip()]
print(f"Dong khong co Ma bill: {len(blank)} | trong do co Thanh tien: {len(blank_money)}")

def bill_status(rs):
    st = collections.defaultdict(set)
    for r in rs:
        b = r["Mã bill"].strip()
        if b: st[b].add(r["Tiến độ"].strip())
    return st

def excl(rs):
    return {b for b, s in bill_status(rs).items() if s & CANCEL}

def sku(key):
    return {r["Mã SKU"].strip() for r in dm if fold(r["Hàng bán"]) == key}

SUN, TRUNG = sku("sun ga rang muoi"), sku("trung chien thit bam")

def live_bills(rs, pred):
    per = collections.defaultdict(set)
    for r in rs:
        b = r["Mã bill"].strip(); d = d_comb(r)
        if b and d and pred(d): per[b].add(r["Tiến độ"].strip())
    return sum(1 for s in per.values() if not (s & CANCEL))

def cancel_bills(rs, pred):
    per = collections.defaultdict(set)
    for r in rs:
        b = r["Mã bill"].strip(); d = d_comb(r)
        if b and d and pred(d): per[b].add(r["Tiến độ"].strip())
    return sum(1 for s in per.values() if "Đã hủy đơn" in s)

def peak(rs, y, m):
    ex = excl(rs); daily = collections.Counter()
    for r in rs:
        b = r["Mã bill"].strip(); d = d_comb(r)
        if not b or b in ex or not d or d.year != y or d.month != m: continue
        daily[d] += money(r["Thành tiền"])
    return str(daily.most_common(1)[0][0])

def rev_sku(rs, skus, y, m):
    ex = excl(rs); tot = 0
    for r in rs:
        b = r["Mã bill"].strip(); d = d_comb(r)
        if not b or b in ex or r["Mã vạch"].strip() not in skus or not d: continue
        if d.year == y and d.month == m: tot += money(r["Thành tiền"])
    return tot

def check(name, raw_val, dd_val, expect):
    flag = "OK" if dd_val == expect else "DOI"
    print(f"  {name}: nguyen_ban={raw_val} | loai_trung={dd_val} | ky_vong={expect} -> {flag}")
    return dd_val == expect

print("\n== Kiem tra cac cau dev_007 (nguyen ban vs loai trung) ==")
ok_all = True
ok_all &= check("q_3d519482d665 don 10/04/2026",
    live_bills(rows_raw, lambda d: d == datetime.date(2026,4,10)),
    live_bills(rows_dd,  lambda d: d == datetime.date(2026,4,10)), 61)
ok_all &= check("q_0f7d15097a8c don Q3/2025",
    live_bills(rows_raw, lambda d: datetime.date(2025,7,1) <= d <= datetime.date(2025,9,30)),
    live_bills(rows_dd,  lambda d: datetime.date(2025,7,1) <= d <= datetime.date(2025,9,30)), 4917)
ok_all &= check("q_e6ccb4744594 ngay dinh T1/2026",
    peak(rows_raw, 2026, 1), peak(rows_dd, 2026, 1), "2026-01-10")
ok_all &= check("q_99e67ed05dd8 ngay dinh T7/2026",
    peak(rows_raw, 2026, 7), peak(rows_dd, 2026, 7), "2026-07-05")
ok_all &= check("q_39f9f14db2a0 huy T2/2026",
    cancel_bills(rows_raw, lambda d: d.year==2026 and d.month==2),
    cancel_bills(rows_dd,  lambda d: d.year==2026 and d.month==2), 25)
ok_all &= check("q_3cd196c4dc4d huy T7/2026",
    cancel_bills(rows_raw, lambda d: d.year==2026 and d.month==7),
    cancel_bills(rows_dd,  lambda d: d.year==2026 and d.month==7), 29)
ok_all &= check("q_4bb10819b3a3 huy T3/2025",
    cancel_bills(rows_raw, lambda d: d.year==2025 and d.month==3),
    cancel_bills(rows_dd,  lambda d: d.year==2025 and d.month==3), 33)
v_sun_raw = rev_sku(rows_raw, SUN, 2026, 8); v_sun_dd = rev_sku(rows_dd, SUN, 2026, 8)
ok_all &= check("q_6a52cddced60 SP0015 T8/2026", v_sun_raw, v_sun_dd, 21805000)
v_tr_raw = rev_sku(rows_raw, TRUNG, 2025, 7); v_tr_dd = rev_sku(rows_dd, TRUNG, 2025, 7)
ok_all &= check("q_6b6025944b9d SP0035 T7/2025", v_tr_raw, v_tr_dd, 9180000)

print("\nTat ca cau kiem tra khop ky vong:" , ok_all)

# Candidate
base_lines = [l for l in open(BASE, encoding="utf-8").read().splitlines() if l.strip()]
assert len(base_lines) == 1000, "Baseline phai co 1000 dong"

DATE_CH = {"q_3d519482d665": ("number", 61),
           "q_0f7d15097a8c": ("number", 4917),
           "q_e6ccb4744594": ("date", "2026-01-10")}
NAME_CH = {"q_6a52cddced60": ("number", 21805000),
           "q_6b6025944b9d": ("number", 9180000)}

def build(ch, path):
    changed = 0; out = []
    for l in base_lines:
        r = json.loads(l)
        if r["id"] in ch:
            typ, val = ch[r["id"]]
            if r.get("type") != typ or r.get("answer") != val:
                changed += 1
            r["type"] = typ; r["answer"] = val
        out.append(json.dumps(r, ensure_ascii=False))
    os.makedirs(OUT, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    print(f"  Ghi {path} | doi {changed} cau | {len(out)} dong")

print("\n== Candidate ==")
build(DATE_CH, os.path.join(OUT, "cand_dev007_DATE_final.jsonl"))
build(NAME_CH, os.path.join(OUT, "cand_dev007_NAME_dedup.jsonl"))
print("\nChua nop. Neu co cau DOI o muc tren, dung lai truoc khi nop.")