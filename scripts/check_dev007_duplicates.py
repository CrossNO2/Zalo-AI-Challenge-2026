# scripts/check_dev007_duplicates.py - CHI DOC. Kiem tra trung dong, nhat quan ngay theo bill, va tac dong len 5 dap an.
import csv, datetime, re, unicodedata, os, collections

ROOT = r"D:\Github\Zalo AI Challenge"
PT = os.path.join(ROOT, "public_test", "public_test")
P  = os.path.join(PT, "data", "dev_007", "chi_tiet_hoa_don.csv")
DM = os.path.join(PT, "data", "dev_007", "danh_muc_hang.csv")
RB = os.path.join(PT, "rulebook.md")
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

print("== 1. Rulebook: quy dinh ve dong trung / muc 8 ==")
with open(RB, encoding="utf-8") as f:
    for i, l in enumerate(f, 1):
        if re.search(r"tr[uù]ng|m[uụ]c 8|^#+ *8|^8\.|kh[oô]ng t[ií]nh 2 l[aầ]n|nh[aâ]n [dđ][oô]i", l, re.I):
            print(f"  L{i}: {l.rstrip()[:260]}")

with open(P, encoding="utf-8-sig", newline="") as f:
    rd = csv.reader(f); header = next(rd); rows = [dict(zip(header, r)) for r in rd]
with open(DM, encoding="utf-8-sig", newline="") as f:
    dm = list(csv.DictReader(f))

# 2. Phan loai dong trung
print("\n== 2. Dong trung nguyen ban ==")
seen = collections.Counter(tuple(r.values()) for r in rows)
extra = sum(c - 1 for c in seen.values() if c > 1)
dup_rows = [k for k, c in seen.items() if c > 1]
blank_bill = sum(c - 1 for k, c in seen.items() if c > 1 and not dict(zip(header, k))["Mã bill"].strip())
print(f"  dong thua: {extra} | trong do bill trong: {blank_bill}")
affected = {dict(zip(header, k))["Mã bill"].strip() for k in dup_rows} - {""}
print(f"  so bill bi anh huong: {len(affected)}")
print("  mau 3 nhom trung (bill, mat hang, gio ban, so luong):")
for k in dup_rows[:3]:
    d = dict(zip(header, k))
    print(f"    {d['Mã bill']!r} | {d['Mặt hàng']!r} | {d['Giờ bán']!r} | sl={d['Sluong']!r} | so lan={seen[k]}")

# 3. Nhat quan ngay theo bill
print("\n== 3. Nhat quan ngay trong tung bill (sau quy doi) ==")
bill_days = collections.defaultdict(set)
for r in rows:
    b = r["Mã bill"].strip()
    if b:
        d = d_comb(r)
        if d: bill_days[b].add(d)
multi = {b: ds for b, ds in bill_days.items() if len(ds) > 1}
print(f"  bill co nhieu hon 1 ngay: {len(multi)} / {len(bill_days)}")
for b, ds in list(multi.items())[:3]:
    print(f"    {b}: {sorted(str(x) for x in ds)}")

# 4. Tac dong len 5 dap an
EXC = {r["Mã bill"].strip() for r in rows if r["Tiến độ"].strip() in CANCEL}
SUN   = {r["Mã SKU"].strip() for r in dm if fold(r["Hàng bán"]) == "sun ga rang muoi"}
TRUNG = {r["Mã SKU"].strip() for r in dm if fold(r["Hàng bán"]) == "trung chien thit bam"}

def run(rowset):
    out = {}
    A = {r["Mã bill"].strip() for r in rowset if d_comb(r) == datetime.date(2026, 4, 10)} - EXC - {""}
    out["don 10/04/2026"] = len(A)
    B = {r["Mã bill"].strip() for r in rowset if r["Mã bill"].strip() and datetime.date(2025,7,1) <= (d_comb(r) or datetime.date(1,1,1)) <= datetime.date(2025,9,30)} - EXC - {""}
    out["don Q3/2025"] = len(B)
    daily = collections.Counter()
    for r in rowset:
        b = r["Mã bill"].strip()
        if not b or b in EXC: continue
        d = d_comb(r)
        if d and d.year == 2026 and d.month == 1: daily[d] += money(r["Thành tiền"])
    out["ngay dinh T1/2026"] = str(daily.most_common(1)[0][0])
    out["SUN SP0015 T8/2026"] = sum(money(r["Thành tiền"]) for r in rowset
        if r["Mã bill"].strip() and r["Mã bill"].strip() not in EXC and r["Mã vạch"].strip() in SUN
        and d_comb(r) and d_comb(r).year == 2026 and d_comb(r).month == 8)
    out["TRUNG SP0035 T7/2025"] = sum(money(r["Thành tiền"]) for r in rowset
        if r["Mã bill"].strip() and r["Mã bill"].strip() not in EXC and r["Mã vạch"].strip() in TRUNG
        and d_comb(r) and d_comb(r).year == 2025 and d_comb(r).month == 7)
    return out

raw = run(rows)
dedup_rows, seen2 = [], set()
for r in rows:
    k = tuple(r.values())
    if k in seen2: continue
    seen2.add(k); dedup_rows.append(r)
dd = run(dedup_rows)

print("\n== 4. Gia tri: nguyen ban vs loai trung ==")
print(f"  {'chi tieu':24s} {'nguyen ban':>16s} {'loai trung':>16s}  baseline / engine")
ref = {"don 10/04/2026": "58 / 61", "don Q3/2025": "4658 / 4917", "ngay dinh T1/2026": "2026-01-31 / 2026-01-10",
       "SUN SP0015 T8/2026": "14240000 / 22161000", "TRUNG SP0035 T7/2025": "3870000 / 9225000"}
for k in raw:
    print(f"  {k:24s} {str(raw[k]):>16s} {str(dd[k]):>16s}  {ref[k]}")