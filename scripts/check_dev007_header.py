# scripts/check_dev007_header.py - CHI DOC. Doi chieu tong Thanh tien theo bill voi Tong tien hang (header lap lai).
import csv, re, collections, os

ROOT = r"D:\Github\Zalo AI Challenge"
PT = os.path.join(ROOT, "public_test", "public_test")
P  = os.path.join(PT, "data", "dev_007", "chi_tiet_hoa_don.csv")
RB = os.path.join(PT, "rulebook.md")

def money(s):
    s = (s or "").strip().lower().replace("vnd", "").replace("đ", "").replace("\u0111", "").replace(" ", "")
    if not s: return None
    m = re.fullmatch(r"(\d+)(?:[.,](\d+))?tr(\d{1,3})?", s)
    if m:
        whole, frac, sub = m.group(1), m.group(2), m.group(3)
        if frac: return int(round(float(whole + "." + frac) * 1000000))
        return int(whole) * 1000000 + (int(sub) * 1000 if sub else 0)
    m = re.fullmatch(r"(\d+(?:[.,]\d+)?)k", s)
    if m: return int(round(float(m.group(1).replace(",", ".")) * 1000))
    d = re.sub(r"\D", "", s)
    return int(d) if d else None

print("== 1. RULEBOOK muc 8 (day du) ==")
with open(RB, encoding="utf-8") as f:
    lines = f.read().splitlines()
start = next((i for i, l in enumerate(lines) if l.startswith("## 8.")), None)
if start is None:
    print("  khong tim thay '## 8.'")
else:
    for i in range(start, min(start + 40, len(lines))):
        if lines[i].startswith("## ") and i > start:
            break
        print(f"  L{i+1}: {lines[i]}")

with open(P, encoding="utf-8-sig", newline="") as f:
    rd = csv.reader(f); header = next(rd); rows = [dict(zip(header, r)) for r in rd]

bills = collections.defaultdict(list)
for r in rows:
    b = r["Mã bill"].strip()
    if b: bills[b].append(r)

# 2. Header co nhat quan trong bill khong
incons = 0
hdr = {}
for b, rs in bills.items():
    vals = {money(r["Tổng tiền hàng"]) for r in rs if money(r["Tổng tiền hàng"]) is not None}
    if len(vals) == 1: hdr[b] = vals.pop()
    elif len(vals) > 1: incons += 1
print(f"\n== 2. Header 'Tong tien hang' ==")
print(f"  bill co header: {len(hdr)} | bill header khong nhat quan: {incons}")

# 3. So tong Thanh tien voi header: giu dong trung va bo dong trung
def stats(keep_dups):
    cnt = collections.Counter()
    for b, rs in bills.items():
        if b not in hdr: continue
        if keep_dups:
            use = rs
        else:
            seen, use = set(), []
            for r in rs:
                k = tuple(r.values())
                if k in seen: continue
                seen.add(k); use.append(r)
        raw = sum(money(r["Thành tiền"]) or 0 for r in use)
        ok = abs(raw - hdr[b]) <= 1
        cnt["ok" if ok else "lech"] += 1
    return cnt

# bill co dong trung
dup_bills = set()
for b, rs in bills.items():
    if len(rs) != len({tuple(r.values()) for r in rs}): dup_bills.add(b)

def stats_subset(keep_dups, subset):
    cnt = collections.Counter()
    for b in subset:
        if b not in hdr: continue
        rs = bills[b]
        if keep_dups: use = rs
        else:
            seen, use = set(), []
            for r in rs:
                k = tuple(r.values())
                if k in seen: continue
                seen.add(k); use.append(r)
        raw = sum(money(r["Thành tiền"]) or 0 for r in use)
        cnt["ok" if abs(raw - hdr[b]) <= 1 else "lech"] += 1
    return cnt

print(f"\n== 3. Tong Thanh tien theo bill so voi header ==")
nodup = [b for b in bills if b not in dup_bills]
print(f"  bill KHONG co dong trung ({len(nodup)}): giu nguyen -> {dict(stats_subset(True, nodup))}  (ky vong: gan het ok)")
print(f"  bill CO dong trung ({len(dup_bills)}):")
print(f"    giu dong trung : {dict(stats_subset(True, dup_bills))}")
print(f"    bo dong trung  : {dict(stats_subset(False, dup_bills))}")

# 4. Mau bill lech
print("\n== 4. Mau 3 bill co dong trung va lech ca hai cach ==")
shown = 0
for b in sorted(dup_bills):
    if b not in hdr: continue
    rs = bills[b]
    raw = sum(money(r["Thành tiền"]) or 0 for r in rs)
    seen, dd = set(), 0
    for r in rs:
        k = tuple(r.values())
        if k in seen: continue
        seen.add(k); dd += money(r["Thành tiền"]) or 0
    if abs(raw - hdr[b]) > 1 and abs(dd - hdr[b]) > 1:
        print(f"  {b}: header={hdr[b]:,} giu_trung={raw:,} bo_trung={dd:,}")
        shown += 1
        if shown >= 3: break
if shown == 0:
    print("  khong co bill nao lech ca hai cach")