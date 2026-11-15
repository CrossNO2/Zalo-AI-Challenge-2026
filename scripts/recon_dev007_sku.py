# scripts/recon_dev007_sku.py - CHI DOC. Doi chieu theo Ma SKU, ngay ket hop, va 9 cau baseline dev_007.
import csv, datetime, re, unicodedata, os, collections, json

ROOT = r"D:\Github\Zalo AI Challenge"
PT = os.path.join(ROOT, "public_test", "public_test")
P = os.path.join(PT, "data", "dev_007", "chi_tiet_hoa_don.csv")
DM = os.path.join(PT, "data", "dev_007", "danh_muc_hang.csv")
QS = os.path.join(PT, "questions.jsonl")
BASE = os.path.join(ROOT, "submissions", "BASELINE_PORTAL_061.jsonl")
OUT = os.path.join(ROOT, "reports", "recon_dev007")
EPOCH = datetime.datetime(1899, 12, 30)
CANCEL = {"Đã hủy đơn", "Đã trả hàng"}
log = []
def out(s=""):
    print(s); log.append(s)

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
DATE = {"dmy": lambda r: d_dmy(r["Ngày giao dịch"]), "comb": d_comb}

with open(P, encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))
with open(DM, encoding="utf-8-sig", newline="") as f:
    dm = list(csv.DictReader(f))

# 0. SKU cua 2 mat hang
out("== 0. SKU cua mat hang muc tieu ==")
TARGETS = {"sun ga rang muoi": "Sụn gà rang muối", "trung chien thit bam": "Trứng chiên thịt bằm"}
sku_of = {}
for key in TARGETS:
    hits = [(r.get("Mã SKU", "").strip(), r.get("Hàng bán", "").strip()) for r in dm if fold(r.get("Hàng bán", "")) == key]
    sku_of[key] = [h[0] for h in hits]
    out(f"  {key}: {hits}")

out("\n== 0b. Cac cach viet ten trong giao dich -> Ma vach ==")
variants = collections.Counter()
for r in rows:
    f_ = fold(r["Mặt hàng"])
    for key in TARGETS:
        if f_ == key:
            variants[(r["Mặt hàng"].strip(), r["Mã vạch"].strip())] += 1
for (nm, sku), n in variants.most_common():
    out(f"  {n:5d}  {nm!r:28s} -> {sku!r}")
blank = sum(n for (nm, sku), n in variants.items() if not sku)
out(f"  dong thieu ma vach: {blank}")

# bill-level: bill co bat ky dong huy/tra thi loai ca bill (rulebook: don tra hang bo ca don)
bill_status = collections.defaultdict(set)
for r in rows:
    b = r["Mã bill"].strip()
    if b: bill_status[b].add(r["Tiến độ"].strip())
excl_bills = {b for b, st in bill_status.items() if st & CANCEL}

def revenue(match, y, m, dmode):
    tot = n = 0
    for r in rows:
        b = r["Mã bill"].strip()
        if not b or b in excl_bills: continue
        d = DATE[dmode](r)
        if not d or d.year != y or d.month != m: continue
        if not match(r): continue
        tot += money(r["Thành tiền"]); n += 1
    return tot, n

def bills_count(period, dmode, need):
    per = collections.defaultdict(set)
    for r in rows:
        b = r["Mã bill"].strip()
        if not b: continue
        d = DATE[dmode](r)
        if d and period(d): per[b].add(r["Tiến độ"].strip())
    if need == "cancel": return sum(1 for st in per.values() if "Đã hủy đơn" in st)
    if need == "live":   return sum(1 for st in per.values() if not (st & CANCEL))
    if need == "xong":   return sum(1 for st in per.values() if st == {"Xong"})

def peak(y, m, dmode):
    daily = collections.Counter()
    for r in rows:
        b = r["Mã bill"].strip()
        if not b or b in excl_bills: continue
        d = DATE[dmode](r)
        if d and d.year == y and d.month == m: daily[d] += money(r["Thành tiền"])
    return daily.most_common(2)

out("\n== 1. Cau T06 (doanh thu theo SKU) ==")
for key, qid, y, m, base, eng in [
    ("sun ga rang muoi", "q_6a52cddced60", 2026, 8, 14240000, 22161000),
    ("trung chien thit bam", "q_6b6025944b9d", 2025, 7, 3870000, 9225000)]:
    skus = set(sku_of[key])
    for dmode in ["dmy", "comb"]:
        v, n = revenue(lambda r, s=skus: r["Mã vạch"].strip() in s, y, m, dmode)
        tag = "  <== khop BASELINE" if v == base else ("  <== khop ENGINE" if v == eng else "")
        out(f"  {qid} ngay={dmode:4s} theo SKU {sorted(skus)}: {v:,} ({n} dong){tag}")
    out(f"  {qid} baseline={base:,} | engine={eng:,}")

out("\n== 2. Cau dem don / huy / ngay dinh (ca 9 cau baseline dev_007) ==")
T = datetime.date(2026, 4, 10)
for dmode in ["dmy", "comb"]:
    out(f"  q_3d519482d665 ngay 10/04/2026 ({dmode}): xong={bills_count(lambda d: d == T, dmode, 'xong')} live={bills_count(lambda d: d == T, dmode, 'live')} | baseline=58 engine=61")
    q3 = lambda d: datetime.date(2025, 7, 1) <= d <= datetime.date(2025, 9, 30)
    out(f"  q_0f7d15097a8c Q3/2025 ({dmode}): live={bills_count(q3, dmode, 'live')} xong={bills_count(q3, dmode, 'xong')} | baseline=4658")
    for qid, y, m, base in [("q_39f9f14db2a0", 2026, 2, 25), ("q_3cd196c4dc4d", 2026, 7, 29), ("q_4bb10819b3a3", 2025, 3, 33)]:
        p = lambda d, y=y, m=m: d.year == y and d.month == m
        out(f"  {qid} huy thang {m}/{y} ({dmode}): {bills_count(p, dmode, 'cancel')} | baseline={base}")
    for qid, y, m, base in [("q_e6ccb4744594", 2026, 1, "2026-01-31"), ("q_99e67ed05dd8", 2026, 7, "2026-07-05")]:
        out(f"  {qid} ngay dinh thang {m}/{y} ({dmode}): {[(str(d), v) for d, v in peak(y, m, dmode)]} | baseline={base}")

out(f"\nDong khong co ngay (bo qua): {sum(1 for r in rows if r['Mã bill'].strip() and d_comb(r) is None)}")

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "SKU_CHECK.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(log))
print("\nDa ghi:", os.path.join(OUT, "SKU_CHECK.txt"))