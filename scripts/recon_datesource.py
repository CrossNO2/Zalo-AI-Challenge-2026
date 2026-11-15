# scripts/recon_datesource.py - CHI DOC. So sanh Ngay giao dich vs Gio ban, xem rulebook va 3 bill chenh lech.
import csv, datetime, re, collections

P  = r"D:\Github\Zalo AI Challenge\public_test\public_test\data\dev_007\chi_tiet_hoa_don.csv"
RB = r"D:\Github\Zalo AI Challenge\public_test\public_test\rulebook.md"
TARGET = datetime.date(2026, 4, 10)

print("== RULEBOOK: dong lien quan den ngay / gio / hom nay ==")
pat = re.compile(r"ng[aà]y|gi[oờ]|giao d[iị]ch|h[oô]m nay|b[uữ]a nay|h[oô]m qua|as.of|t[aạ]i th[oờ]i", re.I)
with open(RB, encoding="utf-8") as f:
    hits = [(i + 1, l.rstrip()) for i, l in enumerate(f) if pat.search(l)]
for ln, txt in hits[:60]:
    print(f"  L{ln}: {txt}")
print(f"  (tong {len(hits)} dong khop)")

with open(P, encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

def d_ngay(s):
    try: return datetime.datetime.strptime(s.strip(), "%d/%m/%Y").date()
    except Exception: return None

def d_gio(s):
    try: return datetime.datetime.strptime(s.strip()[:10], "%Y-%m-%d").date()
    except Exception: return None

both_ok = mismatch = nd_only = ng_only = 0
for r in rows:
    dn, dg = d_ngay(r["Ngày giao dịch"]), d_gio(r["Giờ bán"])
    if dn and dg:
        both_ok += 1
        if dn != dg: mismatch += 1
    elif dn is None and dg: ng_only += 1
    elif dg is None and dn: nd_only += 1
print(f"\n== TOAN BO FILE ==")
print(f"  dong co ca hai ngay: {both_ok} | ngay khac nhau: {mismatch} ({mismatch/both_ok*100:.2f}%)")
print(f"  chi co Ngay giao dich: {nd_only} | chi co Gio ban: {ng_only}")

bills_ngay = collections.defaultdict(set)
bills_gio  = collections.defaultdict(set)
bill_rows  = collections.defaultdict(list)
for r in rows:
    b = r["Mã bill"].strip()
    if not b: continue
    bill_rows[b].append(r)
    if d_ngay(r["Ngày giao dịch"]) == TARGET: bills_ngay[b].add(r["Tiến độ"])
    if d_gio(r["Giờ bán"]) == TARGET:         bills_gio[b].add(r["Tiến độ"])

A, B = set(bills_ngay), set(bills_gio)
print(f"\n== BILL 10/04/2026: NgayGiaoDich={len(A)} | GioBan={len(B)} ==")
print("  chi co trong GioBan (engine dem):", sorted(B - A))
print("  chi co trong NgayGiaoDich (baseline dem):", sorted(A - B))

for b in sorted(B - A):
    print(f"\n-- bill {b} --")
    for r in bill_rows[b][:6]:
        print(f"   Ngay giao dich={r['Ngày giao dịch']!r:14} Gio ban={r['Giờ bán']!r:21} Tien do={r['Tiến độ']!r:12} Mat hang={r['Mặt hàng'][:30]!r}")