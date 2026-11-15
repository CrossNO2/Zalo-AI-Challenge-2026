# scripts/recon_dev007_mechanism.py - CHI DOC. Kiem tra co che baseline, cong thuc dong, pham vi serial.
import csv, datetime, re, unicodedata, collections, glob, os

ROOT = r"D:\Github\Zalo AI Challenge"
DATA = os.path.join(ROOT, "public_test", "public_test", "data")
P = os.path.join(DATA, "dev_007", "chi_tiet_hoa_don.csv")
EPOCH = datetime.datetime(1899, 12, 30)
T = datetime.date(2026, 4, 10)

def norm(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", s.replace("\u0111", "d")).strip()

def d_dmy(s):
    try: return datetime.datetime.strptime((s or "").strip(), "%d/%m/%Y").date()
    except Exception: return None

def d_serial(s):
    s = (s or "").strip()
    if re.fullmatch(r"\d{5}", s):
        return (EPOCH + datetime.timedelta(days=int(s))).date()
    return None

def d_gio(s):
    try: return datetime.datetime.strptime((s or "").strip()[:10], "%Y-%m-%d").date()
    except Exception: return None

def money(s):
    s = (s or "").strip().lower().replace("vnd", "").replace("\u0111", "").strip()
    if not s: return 0
    if s.endswith("k"):
        try: return int(round(float(s[:-1].replace(",", ".").replace(" ", "")) * 1000))
        except Exception: return 0
    d = re.sub(r"\D", "", s)
    return int(d) if d else 0

def num(s):
    try: return float((s or "").strip().replace(",", "."))
    except Exception: return None

with open(P, encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

excluded = {r["Mã bill"].strip() for r in rows if r["Tiến độ"] in ("Đã hủy đơn", "Đã trả hàng")}

# A. Thanh tien co bang Sluong * Don gia - Tien giam khong (xac nhan Thanh tien la tien dong sau giam gia dong)
ok = bad = skip = 0
ex = []
for r in rows:
    q = num(r["Sluong"]); tt = r["Thành tiền"].strip()
    if q is None or not tt: skip += 1; continue
    if abs(q * money(r["Đơn giá (đ)"]) - money(r["Tiền giảm"]) - money(tt)) <= 1: ok += 1
    else:
        bad += 1
        if len(ex) < 5: ex.append((r["Mặt hàng"][:25], r["Sluong"], r["Đơn giá (đ)"], r["Tiền giảm"], tt))
print(f"== A. Thanh tien == Sluong*Don gia - Tien giam: khop={ok} lech={bad} bo_qua={skip}")
for e in ex: print("   ", e)

# B. Dem bill Xong ngay 10/04/2026: chi dd/mm/yyyy vs ngay ket hop
def bills_on(day_fn):
    b = collections.defaultdict(set)
    for r in rows:
        bid = r["Mã bill"].strip()
        if bid and day_fn(r) == T: b[bid].add(r["Tiến độ"])
    return b

def pure_xong(b):
    return [k for k, st in b.items() if "Xong" in st and not (st & {"Đã hủy đơn", "Đã trả hàng"})]

DMY = lambda r: d_dmy(r["Ngày giao dịch"])
COMB = lambda r: d_gio(r["Giờ bán"]) or d_dmy(r["Ngày giao dịch"]) or d_serial(r["Ngày giao dịch"])
print(f"\n== B. Bill Xong 10/04/2026: chi dd/mm/yyyy={len(pure_xong(bills_on(DMY)))} (baseline 58) | ket hop={len(pure_xong(bills_on(COMB)))} (engine 61)")

# C. Doanh thu 2 cau T06: chi dd/mm/yyyy vs ngay ket hop
def revenue(name, y, m, day_fn):
    tot = n = 0
    for r in rows:
        bid = r["Mã bill"].strip()
        if not bid or bid in excluded: continue
        d = day_fn(r)
        if not d or d.year != y or d.month != m: continue
        if norm(r["Mặt hàng"]) != name: continue
        tot += money(r["Thành tiền"]); n += 1
    return tot, n

print("\n== C. Doanh thu T06 ==")
for label, name, y, m, base, eng in [
    ("q_6a52cddced60", "sun ga rang muoi", 2026, 8, 14240000, 22161000),
    ("q_6b6025944b9d", "trung chien thit bam", 2025, 7, 3870000, 9225000)]:
    a = revenue(name, y, m, DMY); b = revenue(name, y, m, COMB)
    print(f"  {label}: chi dd/mm/yyyy={a[0]:,} ({a[1]} dong) | ket hop={b[0]:,} ({b[1]} dong) | baseline={base:,} | engine={eng:,}")

# D. Pham vi: cot ngay co gia tri serial o cac file khac
print("\n== D. Pham vi cot ngay chua serial (5 chu so) ==")
for path in sorted(glob.glob(os.path.join(DATA, "**", "*.csv"), recursive=True)):
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            rd = csv.reader(f); header = next(rd)
            cols = [i for i, h in enumerate(header) if re.search(r"ngay|date|gio", norm(h))]
            if not cols: continue
            cnt = total = 0
            for row in rd:
                for i in cols:
                    if i < len(row):
                        total += 1
                        if re.fullmatch(r"\d{5}", row[i].strip()): cnt += 1
            if total: print(f"  {os.path.relpath(path, DATA)}: serial={cnt}/{total}")
    except Exception as e:
        print("  LOI", path, e)