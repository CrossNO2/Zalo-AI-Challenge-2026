# scripts/recon_dev007_grid.py - CHI DOC. Sua parser tien (tr/k), thu luoi to hop de tim co che cua baseline.
import csv, datetime, re, unicodedata, os

ROOT = r"D:\Github\Zalo AI Challenge"
P = os.path.join(ROOT, "public_test", "public_test", "data", "dev_007", "chi_tiet_hoa_don.csv")
EPOCH = datetime.datetime(1899, 12, 30)
CANCEL = {"Đã hủy đơn", "Đã trả hàng"}

def collapse(s):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", s or "")).strip().lower()

def strip_marks(s):
    s = unicodedata.normalize("NFD", s or "")
    return "".join(c for c in s if unicodedata.category(c) != "Mn").replace("\u0111", "d").replace("\u0110", "D")

def name_norm(s):
    return collapse(strip_marks(s))

def has_marks(s):
    return any(unicodedata.category(c) == "Mn" for c in unicodedata.normalize("NFD", s or ""))

def money(s):
    s = (s or "").strip().lower().replace("vnd", "").replace("đ", "").replace("\u0111", "").replace(" ", "")
    if not s:
        return 0
    m = re.fullmatch(r"(\d+)(?:[.,](\d+))?tr(\d{1,3})?", s)
    if m:
        whole, frac, sub = m.group(1), m.group(2), m.group(3)
        if frac:
            return int(round(float(whole + "." + frac) * 1000000))
        return int(whole) * 1000000 + (int(sub) * 1000 if sub else 0)
    m = re.fullmatch(r"(\d+(?:[.,]\d+)?)k", s)
    if m:
        return int(round(float(m.group(1).replace(",", ".")) * 1000))
    d = re.sub(r"\D", "", s)
    return int(d) if d else 0

def day_dmy(s):
    try:
        return datetime.datetime.strptime((s or "").strip(), "%d/%m/%Y").date()
    except Exception:
        return None

def day_serial(s):
    s = (s or "").strip()
    if re.fullmatch(r"\d{5}", s):
        return (EPOCH + datetime.timedelta(days=int(s))).date()
    return None

def day_gio(s):
    try:
        return datetime.datetime.strptime((s or "").strip()[:10], "%Y-%m-%d").date()
    except Exception:
        return None

def day_comb(r):
    return day_gio(r["Giờ bán"]) or day_dmy(r["Ngày giao dịch"]) or day_serial(r["Ngày giao dịch"])

with open(P, encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

# A. Kiem tra Thanh tien = Sluong*Don gia - Tien giam voi parser da sua
def num(s):
    try:
        return float((s or "").strip().replace(",", "."))
    except Exception:
        return None
ok = bad = skip = 0
ex = []
for r in rows:
    q = num(r["Sluong"])
    tt = r["Thành tiền"].strip()
    if q is None or not tt:
        skip += 1
        continue
    diff = q * money(r["Đơn giá (đ)"]) - money(r["Tiền giảm"]) - money(tt)
    if abs(diff) <= 1:
        ok += 1
    else:
        bad += 1
        if len(ex) < 5:
            ex.append((r["Mặt hàng"][:25], r["Sluong"], r["Đơn giá (đ)"], r["Tiền giảm"], tt))
print(f"== A. Thanh tien = Sluong*Don gia - Tien giam (parser da sua): khop={ok} lech={bad} bo_qua={skip}")
for e in ex:
    print("   ", e)

excluded_bills = {r["Mã bill"].strip() for r in rows if r["Tiến độ"].strip() in CANCEL}

TARGETS = [
    ("q_6a52cddced60", "Sụn gà rang muối", 2026, 8, 14240000, 22161000),
    ("q_6b6025944b9d", "Trứng chiên thịt bằm", 2025, 7, 3870000, 9225000),
]

def name_ok(raw, mode, tnorm, tacc):
    if name_norm(raw) != tnorm:
        return False
    if mode == "all":
        return True
    if mode == "acc":
        return collapse(raw) == tacc
    if mode == "unacc":
        return not has_marks(raw)
    return False

def revenue(tname, y, m, dmode, nmode, smode):
    tnorm = name_norm(tname)
    tacc = collapse(tname)
    tot = n = 0
    for r in rows:
        bid = r["Mã bill"].strip()
        if not bid:
            continue
        st = r["Tiến độ"].strip()
        if smode == "row_excl" and st in CANCEL:
            continue
        if smode == "xong" and st != "Xong":
            continue
        if smode == "bill_excl" and bid in excluded_bills:
            continue
        d = day_comb(r) if dmode == "comb" else day_dmy(r["Ngày giao dịch"])
        if not d or d.year != y or d.month != m:
            continue
        if not name_ok(r["Mặt hàng"], nmode, tnorm, tacc):
            continue
        tot += money(r["Thành tiền"])
        n += 1
    return tot, n

print("\n== B. Luoi to hop: (ngay x ten x trang thai) ==")
hits = {}
for qid, tname, y, m, base, eng in TARGETS:
    print(f"\n{qid} | baseline={base:,} | engine={eng:,}")
    for dmode in ["dmy", "comb"]:
        for nmode in ["all", "acc", "unacc"]:
            for smode in ["all", "row_excl", "xong", "bill_excl"]:
                v, n = revenue(tname, y, m, dmode, nmode, smode)
                tag = ""
                if v == base:
                    tag = "  <== BASELINE"
                    hits.setdefault(qid, []).append(("base", dmode, nmode, smode))
                elif v == eng:
                    tag = "  <== ENGINE"
                    hits.setdefault(qid, []).append(("eng", dmode, nmode, smode))
                print(f"  ngay={dmode:4s} ten={nmode:5s} trangthai={smode:9s} -> {v:>14,} ({n} dong){tag}")

print("\n== C. Tom tat ==")
for qid, *_ in TARGETS:
    hs = hits.get(qid, [])
    base_hits = [h for h in hs if h[0] == "base"]
    eng_hits = [h for h in hs if h[0] == "eng"]
    print(f"  {qid}: to hop khop baseline={len(base_hits)} | khop engine={len(eng_hits)}")
    if not base_hits:
        print("     -> Baseline KHONG tai tao duoc bang to hop nao. Co che chua ro, khong doi cau nay.")