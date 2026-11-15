# -*- coding: utf-8 -*-
"""
Test WP2 Candidate Queries against dev_006 pos.sqlite and dev_010 CSVs
"""
import sys
import sqlite3
import csv
import re
from pathlib import Path
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
DATA_DIR = REPO_ROOT / "public_test" / "public_test" / "data"

# 1. dev_006 connection
conn6 = sqlite3.connect(f"file:{(DATA_DIR / 'dev_006' / 'pos.sqlite').as_posix()}?mode=ro", uri=True)
cur6 = conn6.cursor()

print("--- TESTING dev_006 CANDIDATES (using ThoiGianLap) ---")

# q_4b2f4e1688fa: T4/2026 có mấy đơn bị huỷ ha?
cur6.execute("""
    SELECT COUNT(DISTINCT MaHoaDon)
    FROM don_hang
    WHERE ThoiGianLap LIKE '2026-04%'
      AND TinhTrang = 'cancelled'
""")
d6_cancel_apr26 = cur6.fetchone()[0]
print(f"q_4b2f4e1688fa (cancelled Apr 2026): {d6_cancel_apr26}")

# q_9329bc0195eb: Hôm nay doanh thu bao nhiêu vậy? (as_of=2025-06-21)
cur6.execute("""
    SELECT SUM(TongThanhToan)
    FROM don_hang
    WHERE ThoiGianLap LIKE '2025-06-21%'
      AND TinhTrang = 'completed'
""")
d6_rev_today1 = cur6.fetchone()[0]
print(f"q_9329bc0195eb (rev 2025-06-21): {d6_rev_today1}")

# q_924ebf4ad1c5: Hôm nay doanh thu cửa hàng là bao nhiêu? (as_of=2025-05-18)
cur6.execute("""
    SELECT SUM(TongThanhToan)
    FROM don_hang
    WHERE ThoiGianLap LIKE '2025-05-18%'
      AND TinhTrang = 'completed'
""")
d6_rev_today2 = cur6.fetchone()[0]
print(f"q_924ebf4ad1c5 (rev 2025-05-18): {d6_rev_today2}")

# q_763bf45d2822: Th11/2025 có mấy đh dthu từ 210.000đ trở lên?
cur6.execute("""
    SELECT COUNT(DISTINCT MaHoaDon)
    FROM don_hang
    WHERE ThoiGianLap LIKE '2025-11%'
      AND TinhTrang = 'completed'
      AND TongThanhToan >= 210000
""")
d6_high_nov25 = cur6.fetchone()[0]
print(f"q_763bf45d2822 (orders >= 210k Nov 2025): {d6_high_nov25}")

# q_a727c62bb1e1: T3/2026 có mấy đh dthu từ 170.000đ trở lên?
cur6.execute("""
    SELECT COUNT(DISTINCT MaHoaDon)
    FROM don_hang
    WHERE ThoiGianLap LIKE '2026-03%'
      AND TinhTrang = 'completed'
      AND TongThanhToan >= 170000
""")
d6_high_mar26 = cur6.fetchone()[0]
print(f"q_a727c62bb1e1 (orders >= 170k Mar 2026): {d6_high_mar26}")

# q_815340ce98b7: 11/2025 ban duoc bn chai Dung dich ve sinh phu nu Lactacyd Odor Fresh 250ml?
cur6.execute("""
    SELECT SUM(c.SL)
    FROM chi_tiet_don c
    JOIN don_hang d ON c.MaHoaDon = d.MaHoaDon
    JOIN san_pham s ON c.MaHangHoa = s.MaHangHoa
    WHERE d.ThoiGianLap LIKE '2025-11%'
      AND d.TinhTrang = 'completed'
      AND s.TenGoi LIKE '%Lactacyd Odor Fresh 250ml%'
""")
d6_lactacyd = cur6.fetchone()[0]
print(f"q_815340ce98b7 (Lactacyd Nov 2025): {d6_lactacyd}")

# q_3b70619cf8cc: cko e coi tổng tiền hàng kác đơn nv Từ Hùng Hằng bán trog th4/2025 jùm mik nha
cur6.execute("""
    SELECT SUM(d.TongThanhToan)
    FROM don_hang d
    JOIN nhan_vien n ON d.MaNhanVien = n.MaNhanVien
    WHERE d.ThoiGianLap LIKE '2025-04%'
      AND d.TinhTrang = 'completed'
      AND n.TenGoi LIKE '%Từ Hùng Hằng%'
""")
d6_staff_rev = cur6.fetchone()[0]
print(f"q_3b70619cf8cc (Từ Hùng Hằng Apr 2025): {d6_staff_rev}")

print("\n--- TESTING dev_010 CANDIDATES ---")

def parse_num(v):
    if v is None: return 0.0
    if isinstance(v, (int, float)): return float(v)
    s = str(v).replace("đ", "").strip()
    # Check if ends with 'tr' e.g. '22,734tr'
    if "tr" in s:
        # e.g. '22,734tr' or '20tr239'
        parts = s.split("tr")
        p0 = parts[0].replace(",", ".").strip()
        base = float(p0) if p0 else 0.0
        p1 = parts[1].replace(",", "").strip() if len(parts) > 1 else ""
        rest = float(p1) if p1 else 0.0
        # If p0 had decimals e.g. 22.734 -> base * 1M
        if "." in p0:
            return round(base * 1000000)
        else:
            return base * 1000000 + rest
    s = s.replace(".", "").replace(",", "").strip()
    s = re.sub(r"[^\d]", "", s)
    return float(s) if s else 0.0

# Load dev_010 don_hang
orders_d10 = []
with open(DATA_DIR / "dev_010" / "don_hang.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if str(r["Số CT"]).startswith("ORD"):
            orders_d10.append(r)

# q_17743de8e260: 6-2026 bị huỷ mấy đơn nhỉ?
d10_cancel_jun26 = sum(1 for r in orders_d10 if r["Date"].startswith("2026-06") and r["Xử lý"] == "cancelled")
print(f"q_17743de8e260 (cancelled Jun 2026): {d10_cancel_jun26}")

# q_57942b4c8feb: Th11/2025 đếm đh huỷ được bnhiu?
d10_cancel_nov25 = sum(1 for r in orders_d10 if r["Date"].startswith("2025-11") and r["Xử lý"] == "cancelled")
print(f"q_57942b4c8feb (cancelled Nov 2025): {d10_cancel_nov25}")

# q_be87e078ba19: Hồi 10-2025 quán bị huỷ mấy đơn vậy?
d10_cancel_oct25 = sum(1 for r in orders_d10 if r["Date"].startswith("2025-10") and r["Xử lý"] == "cancelled")
print(f"q_be87e078ba19 (cancelled Oct 2025): {d10_cancel_oct25}")

# q_4647d2db74e4: Quý 3/2025 tiệm có bao nhiêu đơn hàng nhỉ?
d10_q3_orders = sum(1 for r in orders_d10 if r["Xử lý"] == "completed" and any(r["Date"].startswith(f"2025-0{m}") for m in (7, 8, 9)))
print(f"q_4647d2db74e4 (completed orders Q3 2025): {d10_q3_orders}")

# q_beeb549dd43e: T9/2025 có mấy đơn mua từ 127.000 đồng trở lên z?
d10_high_sep25 = sum(1 for r in orders_d10 if r["Xử lý"] == "completed" and r["Date"].startswith("2025-09") and parse_num(r["Thành tiền"]) >= 127000)
print(f"q_beeb549dd43e (orders >= 127k Sep 2025): {d10_high_sep25}")

# q_ddcbf026a7f8: Tháng 8/2025 có bao nhiêu đơn có doanh thu từ 72.000 đồng trở lên?
d10_high_aug25 = sum(1 for r in orders_d10 if r["Xử lý"] == "completed" and r["Date"].startswith("2025-08") and parse_num(r["Thành tiền"]) >= 72000)
print(f"q_ddcbf026a7f8 (orders >= 72k Aug 2025): {d10_high_aug25}")

# q_4b0def80878e: Hôm qua bán được nhiêu tiền vậy? (as_of=2026-06-25 -> yesterday=2026-06-24)
d10_rev_yest1 = sum(parse_num(r["Thành tiền"]) for r in orders_d10 if r["Xử lý"] == "completed" and r["Date"] == "2026-06-24")
print(f"q_4b0def80878e (rev 2026-06-24): {round(d10_rev_yest1)}")

# q_7e293cd1013a: Doanh thu hôm qua của cửa hàng là bao nhiêu? (as_of=2026-04-28 -> yesterday=2026-04-27)
d10_rev_yest2 = sum(parse_num(r["Thành tiền"]) for r in orders_d10 if r["Xử lý"] == "completed" and r["Date"] == "2026-04-27")
print(f"q_7e293cd1013a (rev 2026-04-27): {round(d10_rev_yest2)}")

# q_8422709eeb7b: Doanh thu hôm nay của cửa hàng là bao nhiêu? (as_of=2025-12-19)
d10_rev_today = sum(parse_num(r["Thành tiền"]) for r in orders_d10 if r["Xử lý"] == "completed" and r["Date"] == "2025-12-19")
print(f"q_8422709eeb7b (rev 2025-12-19): {round(d10_rev_today)}")

# q_f0896eb97914: 5/25 cửa hàng thu về bao nhiêu doanh thu?
d10_rev_may25 = sum(parse_num(r["Thành tiền"]) for r in orders_d10 if r["Xử lý"] == "completed" and r["Date"].startswith("2025-05"))
print(f"q_f0896eb97914 (rev May 2025): {round(d10_rev_may25)}")
