# scripts/build_dev007_candidates.py - CHI GHI VAO reports/, khong dong vao submissions/
import csv, datetime, re, unicodedata, os, collections, json

ROOT = r"D:\Github\Zalo AI Challenge"
PT = os.path.join(ROOT, "public_test", "public_test", "data", "dev_007")
P  = os.path.join(PT, "chi_tiet_hoa_don.csv")
DM = os.path.join(PT, "danh_muc_hang.csv")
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
    rows = list(csv.DictReader(f))
with open(DM, encoding="utf-8-sig", newline="") as f:
    dm = list(csv.DictReader(f))

# ---- Cong (gates) ----
seen = collections.Counter(tuple(sorted(r.items())) for r in rows)
g1 = sum(c - 1 for c in seen.values() if c > 1)
fmt = collections.defaultdict(set)
for r in rows:
    b = r["Mã bill"].strip()
    if not b: continue
    k = "serial" if d_serial(r["Ngày giao dịch"]) else ("dmy" if d_dmy(r["Ngày giao dịch"]) else "none")
    fmt[b].add(k)
g2 = sum(1 for s in fmt.values() if len(s) > 1)
agree = dis = 0
for r in rows:
    dn = d_serial(r["Ngày giao dịch"]) or d_dmy(r["Ngày giao dịch"])
    dg = d_gio(r["Giờ bán"])
    if dn and dg:
        if dn == dg: agree += 1
        else: dis += 1
print(f"G1 dong trung nguyen ban (so dong thua): {g1}")
print(f"G2 bill co ca hai dinh dang ngay: {g2}")
print(f"G3 Gio ban vs Ngay giao dich: khop={agree} lech={dis}")
gates_ok = (g1 == 0 and dis == 0)
print("=> Gates:", "DAT" if gates_ok else "KHONG DAT - xem lai truoc khi nop")

bill_st = collections.defaultdict(set)
for r in rows:
    b = r["Mã bill"].strip()
    if b: bill_st[b].add(r["Tiến độ"].strip())
excl = {b for b, st in bill_st.items() if st & CANCEL}

def sku_for(key):
    return {r["Mã SKU"].strip() for r in dm if fold(r["Hàng bán"]) == key}
SUN = sku_for("sun ga rang muoi")
TRUNG = sku_for("trung chien thit bam")

def rev_sku(skus, y, m):
    tot = n = 0
    for r in rows:
        b = r["Mã bill"].strip()
        if not b or b in excl: continue
        if r["Mã vạch"].strip() not in skus: continue
        d = d_comb(r)
        if d and d.year == y and d.month == m:
            tot += money(r["Thành tiền"]); n += 1
    return tot, n

def live_bills(pred):
    per = collections.defaultdict(set)
    for r in rows:
        b = r["Mã bill"].strip()
        if not b: continue
        d = d_comb(r)
        if d and pred(d): per[b].add(r["Tiến độ"].strip())
    return sum(1 for st in per.values() if not (st & CANCEL))

def peak_day(y, m):
    daily = collections.Counter()
    for r in rows:
        b = r["Mã bill"].strip()
        if not b or b in excl: continue
        d = d_comb(r)
        if d and d.year == y and d.month == m: daily[d] += money(r["Thành tiền"])
    return daily.most_common(1)[0]

A = live_bills(lambda d: d == datetime.date(2026, 4, 10))
B = live_bills(lambda d: datetime.date(2025, 7, 1) <= d <= datetime.date(2025, 9, 30))
Cday, Cval = peak_day(2026, 1)
D, Dn = rev_sku(SUN, 2026, 8)
E, En = rev_sku(TRUNG, 2025, 7)

print("\n== Gia tri tinh lai ==")
checks = [("q_3d519482d665 don 10/04/2026", A, 61),
          ("q_0f7d15097a8c don Q3/2025", B, 4917),
          ("q_e6ccb4744594 ngay dinh T1/2026", str(Cday), "2026-01-10"),
          ("q_6a52cddced60 T06 SP0015 T8/2026", D, 22161000),
          ("q_6b6025944b9d T06 SP0035 T7/2025", E, 9225000)]
for name, got, exp in checks:
    print(f"  {name}: {got}  (ky vong {exp}) {'OK' if got == exp else 'LECH'}")

base_lines = [l for l in open(BASE, encoding="utf-8").read().splitlines() if l.strip()]
print(f"\nBaseline so dong: {len(base_lines)}")
assert len(base_lines) == 1000, "Baseline phai co 1000 dong"
base_map = {json.loads(l)["id"]: json.loads(l) for l in base_lines}

DATE_CH = {"q_3d519482d665": ("number", A),
           "q_0f7d15097a8c": ("number", B),
           "q_e6ccb4744594": ("date", str(Cday))}
NAME_CH = {"q_6a52cddced60": ("number", D),
           "q_6b6025944b9d": ("number", E)}

def build(ch):
    out = []
    for l in base_lines:
        r = json.loads(l)
        if r["id"] in ch:
            typ, val = ch[r["id"]]
            print(f"   {r['id']}: {r.get('type')} {r.get('answer')} -> {typ} {val}")
            r["type"] = typ; r["answer"] = val
        out.append(json.dumps(r, ensure_ascii=False))
    return out

os.makedirs(OUT, exist_ok=True)
for name, ch in [("cand_dev007_DATE", DATE_CH), ("cand_dev007_NAME", NAME_CH)]:
    print(f"\n== {name} ==")
    lines = build(ch)
    path = os.path.join(OUT, name + ".jsonl")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print("   Ghi:", path)
print("\nChua nop. Chi nop khi Gates = DAT.")