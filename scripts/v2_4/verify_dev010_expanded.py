import sys, csv, re
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
DATA_DIR = REPO_ROOT / "public_test" / "public_test" / "data" / "dev_010"

def parse_val(v):
    if v is None: return 0.0
    if isinstance(v, (int, float)): return float(v)
    s = str(v).strip()
    if not s: return 0.0
    if "tr" in s:
        parts = s.split("tr")
        p0 = parts[0].replace(",", ".").strip()
        base = float(p0) if p0 else 0.0
        p1 = parts[1].replace(",", "").strip() if len(parts) > 1 else ""
        rest = float(p1) if p1 else 0.0
        if "." in p0:
            return round(base * 1000000)
        else:
            return base * 1000000 + rest
    s = s.replace(".", "").replace(",", "").strip()
    s = re.sub(r"[^\d]", "", s)
    return float(s) if s else 0.0

# Load dev_010 orders
orders = []
with open(DATA_DIR / "don_hang.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if str(r.get("Số CT", "")).startswith("ORD"):
            orders.append(r)

print(f"Loaded {len(orders)} valid ORD orders in dev_010")

date_col = "Date"
status_col = "Xử lý"
rev_col = "Thành tiền"

# Test queries:
# 1. q_17743de8e260: 6-2026 bị huỷ mấy đơn nhỉ?
c1 = sum(1 for o in orders if o[date_col].startswith("2026-06") and o[status_col] == "cancelled")
print(f"[q_17743de8e260] Cancelled 2026-06: {c1}")

# 2. q_57942b4c8feb: Th11/2025 đếm đh huỷ được bnhiu?
c2 = sum(1 for o in orders if o[date_col].startswith("2025-11") and o[status_col] == "cancelled")
print(f"[q_57942b4c8feb] Cancelled 2025-11: {c2}")

# 3. q_b36cb72072f1: Thang 4 nam 2026 co bao nhieu don bi huy?
c3 = sum(1 for o in orders if o[date_col].startswith("2026-04") and o[status_col] == "cancelled")
print(f"[q_b36cb72072f1] Cancelled 2026-04: {c3}")

# 4. q_4647d2db74e4: Quý 3/2025 tiệm có bao nhiêu đơn hàng nhỉ?
c4 = sum(1 for o in orders if any(o[date_col].startswith(f"2025-{m:02d}") for m in (7, 8, 9)) and o[status_col] == "completed")
print(f"[q_4647d2db74e4] Orders Q3 2025: {c4}")

# 5. q_d8da698d3e5d: Quy 2/2026 ban duoc bao nhieu don hang?
c5 = sum(1 for o in orders if any(o[date_col].startswith(f"2026-{m:02d}") for m in (4, 5, 6)) and o[status_col] == "completed")
print(f"[q_d8da698d3e5d] Orders Q2 2026: {c5}")

# 6. q_4b0def80878e: Hôm qua bán được nhiêu tiền vậy? (as_of 2026-06-25 -> 2026-06-24)
r1 = sum(parse_val(o[rev_col]) for o in orders if o[date_col] == "2026-06-24" and o[status_col] == "completed")
print(f"[q_4b0def80878e] Revenue 2026-06-24: {round(r1)}")

# 7. q_7e293cd1013a: Doanh thu hôm qua của cửa hàng là bao nhiêu? (as_of 2026-04-28 -> 2026-04-27)
r2 = sum(parse_val(o[rev_col]) for o in orders if o[date_col] == "2026-04-27" and o[status_col] == "completed")
print(f"[q_7e293cd1013a] Revenue 2026-04-27: {round(r2)}")

# 8. q_7f7b0eab2ab3: Hnay tiệm bán đc tổng nhiêu tiền z? (as_of 2025-05-19 -> 2025-05-19)
r3 = sum(parse_val(o[rev_col]) for o in orders if o[date_col] == "2025-05-19" and o[status_col] == "completed")
print(f"[q_7f7b0eab2ab3] Revenue 2025-05-19: {round(r3)}")

# 9. q_acb6a360a60d: Doanh thu của cửa hàng ngày hôm qua là bao nhiêu? (as_of 2026-01-15 -> 2026-01-14)
r4 = sum(parse_val(o[rev_col]) for o in orders if o[date_col] == "2026-01-14" and o[status_col] == "completed")
print(f"[q_acb6a360a60d] Revenue 2026-01-14: {round(r4)}")

# 10. q_edf890b68dfd: Bữa qua tiệm có mấy đơn hen? (as_of 2026-05-18 -> 2026-05-17)
o1 = sum(1 for o in orders if o[date_col] == "2026-05-17" and o[status_col] == "completed")
print(f"[q_edf890b68dfd] Orders 2026-05-17: {o1}")

# 11. q_d69464555c58: Hom qua tiem len duoc may don vay? (as_of 2025-11-17 -> 2025-11-16)
o2 = sum(1 for o in orders if o[date_col] == "2025-11-16" and o[status_col] == "completed")
print(f"[q_d69464555c58] Orders 2025-11-16: {o2}")

# 12. q_914529f4d2e2: Hqua có bnhiu đh? (as_of 2026-07-28 -> 2026-07-27)
o3 = sum(1 for o in orders if o[date_col] == "2026-07-27" and o[status_col] == "completed")
print(f"[q_914529f4d2e2] Orders 2026-07-27: {o3}")

# 13. q_f7fcc8fad30b: Hnay được mấy đh rồi nhỉ? (as_of 2025-11-26 -> 2025-11-26)
o4 = sum(1 for o in orders if o[date_col] == "2025-11-26" and o[status_col] == "completed")
print(f"[q_f7fcc8fad30b] Orders 2025-11-26: {o4}")

# 14. q_ef0073de2935: 10/2025 tiệm mình thu được bao nhiêu doanh thu thế?
r5 = sum(parse_val(o[rev_col]) for o in orders if o[date_col].startswith("2025-10") and o[status_col] == "completed")
print(f"[q_ef0073de2935] Revenue 2025-10: {round(r5)}")

# 15. q_e848f74be11e: Trong tháng 4 năm 2026, sốp có doanh thu bao nhiêu tiền?
r6 = sum(parse_val(o[rev_col]) for o in orders if o[date_col].startswith("2026-04") and o[status_col] == "completed")
print(f"[q_e848f74be11e] Revenue 2026-04: {round(r6)}")

# 16. q_ba875ec0872f: Dthu th 8/26 tính tất cả bnhiu?
r7 = sum(parse_val(o[rev_col]) for o in orders if o[date_col].startswith("2026-08") and o[status_col] == "completed")
print(f"[q_ba875ec0872f] Revenue 2026-08: {round(r7)}")

# 17. q_08c521dda3d9: Cả quý 4/2025 cửa hàng bán được bao nhiêu tiền?
r8 = sum(parse_val(o[rev_col]) for o in orders if any(o[date_col].startswith(f"2025-{m:02d}") for m in (10, 11, 12)) and o[status_col] == "completed")
print(f"[q_08c521dda3d9] Revenue Q4 2025: {round(r8)}")

# 18. q_e2bedb87cc3d: Tổng dthu quý 1/2026, bnhiu?
r9 = sum(parse_val(o[rev_col]) for o in orders if any(o[date_col].startswith(f"2026-{m:02d}") for m in (1, 2, 3)) and o[status_col] == "completed")
print(f"[q_e2bedb87cc3d] Revenue Q1 2026: {round(r9)}")
