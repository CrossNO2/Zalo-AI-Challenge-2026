# scripts/recon_dev007_dates.py - CHI DOC. Kiem tra serial date, dem lai bill 10/04/2026, doanh thu 2 cau T06.
import csv, datetime, re, unicodedata, collections

P = r"D:\Github\Zalo AI Challenge\public_test\public_test\data\dev_007\chi_tiet_hoa_don.csv"
EPOCH = datetime.datetime(1899, 12, 30)

def norm(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", s.replace("\u0111", "d")).strip()

def d_ngay(s):
    s = (s or "").strip()
    if re.fullmatch(r"\d{5}", s):
        return (EPOCH + datetime.timedelta(days=int(s))).date(), "serial"
    try:
        return datetime.datetime.strptime(s, "%d/%m/%Y").date(), "dmy"
    except Exception:
        return None, "none"

def d_gio(s):
    try:
        return datetime.datetime.strptime((s or "").strip()[:10], "%Y-%m-%d").date()
    except Exception:
        return None

def money(s):
    s = (s or "").strip().lower().replace("vnd", "").replace("\u0111", "").strip()
    if not s:
        return 0
    if s.endswith("k"):
        return int(float(s[:-1].replace(",", ".").replace(" ", "")) * 1000)
    digits = re.sub(r"\D", "", s)
    return int(digits) if digits else 0

with open(P, encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

# 1. Kiem tra serial co khop Gio ban khong
kinds = collections.Counter()
mis = agree = 0
for r in rows:
    dn, kind = d_ngay(r["Ngày giao dịch"])
    kinds[kind] += 1
    dg = d_gio(r["Giờ bán"])
    if dn and dg:
        if dn == dg: agree += 1
        else: mis += 1
print("== 1. Dang ngay Ngay giao dich:", dict(kinds))
print(f"   Dong co ca hai nguon: khop={agree} lech={mis}")

# Ngay ket hop: uu tien Gio ban, fallback Ngay giao dich
def combined(r):
    dg = d_gio(r["Giờ bán"])
    if dg: return dg
    return d_ngay(r["Ngày giao dịch"])[0]

# 2. Dem lai bill Xong ngay 10/04/2026
T = datetime.date(2026, 4, 10)
bills = collections.defaultdict(set)
for r in rows:
    b = r["Mã bill"].strip()
    if b and combined(r) == T:
        bills[b].add(r["Tiến độ"])
xong = [b for b, st in bills.items() if "Xong" in st and "Đã hủy đơn" not in st and "Đã trả hàng" not in st]
print(f"\n== 2. Bill 10/04/2026 (ngay ket hop): tong={len(bills)} | Xong thuan={len(xong)} (baseline 58, engine 61)")

# 3. Doanh thu 2 cau T06 theo thang, ngay ket hop, bo bill huy/tra
excluded = {r["Mã bill"].strip() for r in rows if r["Tiến độ"] in ("Đã hủy đơn", "Đã trả hàng")}
def revenue(name_norm, y, m):
    tot, n = 0, 0
    for r in rows:
        if r["Mã bill"].strip() in excluded: continue
        d = combined(r)
        if not d or d.year != y or d.month != m: continue
        if norm(r["Mặt hàng"]) != name_norm: continue
        tot += money(r["Thành tiền"]); n += 1
    return tot, n

print("\n== 3. Doanh thu T06 (ten chuan hoa khop nguyen, bo bill huy/tra) ==")
t1, n1 = revenue("sun ga rang muoi", 2026, 8)
print(f"   q_6a52cddced60 Sun ga rang muoi thang 8/2026: {t1:,} ({n1} dong) | baseline 14,240,000 | engine 22,161,000")
t2, n2 = revenue("trung chien thit bam", 2025, 7)
print(f"   q_6b6025944b9d Trung chien thit bam thang 7/2025: {t2:,} ({n2} dong) | baseline 3,870,000 | engine 9,225,000")

# 4. Kiem tra ten mat hang co bien the chinh ta
for key in ["sun ga", "trung chien"]:
    variants = collections.Counter(r["Mặt hàng"].strip() for r in rows if key in norm(r["Mặt hàng"]))
    print(f"\n   Bien the ten chua '{key}':", dict(variants.most_common(6)))