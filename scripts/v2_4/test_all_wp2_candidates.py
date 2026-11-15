# -*- coding: utf-8 -*-
"""
Comprehensive test script for all potential WP2 candidates in dev_006 and dev_010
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

# Connect dev_006
conn6 = sqlite3.connect(f"file:{(DATA_DIR / 'dev_006' / 'pos.sqlite').as_posix()}?mode=ro", uri=True)
cur6 = conn6.cursor()

# Connect dev_010
orders_d10 = []
with open(DATA_DIR / "dev_010" / "don_hang.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if str(r["Số CT"]).startswith("ORD"):
            orders_d10.append(r)

def parse_num(v):
    if v is None: return 0.0
    if isinstance(v, (int, float)): return float(v)
    s = str(v).replace("đ", "").strip()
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

results = {}

# dev_006 tests:
# 1. q_4b2f4e1688fa: T4/2026 có mấy đơn bị huỷ ha?
cur6.execute("SELECT COUNT(DISTINCT MaHoaDon) FROM don_hang WHERE ThoiGianLap LIKE '2026-04%' AND TinhTrang = 'cancelled'")
results["q_4b2f4e1688fa"] = cur6.fetchone()[0]

# 2. q_9329bc0195eb: Hôm nay doanh thu bao nhiêu vậy? (2025-06-21)
cur6.execute("SELECT SUM(TongThanhToan) FROM don_hang WHERE ThoiGianLap LIKE '2025-06-21%' AND TinhTrang = 'completed'")
results["q_9329bc0195eb"] = cur6.fetchone()[0]

# 3. q_924ebf4ad1c5: Hôm nay doanh thu cửa hàng là bao nhiêu? (2025-05-18)
cur6.execute("SELECT SUM(TongThanhToan) FROM don_hang WHERE ThoiGianLap LIKE '2025-05-18%' AND TinhTrang = 'completed'")
results["q_924ebf4ad1c5"] = cur6.fetchone()[0]

# 4. q_e5fc1ce4c0a1: hom nay doanh thu cua hang bao nhieu? (2025-07-06)
cur6.execute("SELECT SUM(TongThanhToan) FROM don_hang WHERE ThoiGianLap LIKE '2025-07-06%' AND TinhTrang = 'completed'")
results["q_e5fc1ce4c0a1"] = cur6.fetchone()[0]

# 5. q_d8706faef72f: Hqua bán được nhiêu tiền z? (as_of=2026-06-18 -> 2026-06-17)
cur6.execute("SELECT SUM(TongThanhToan) FROM don_hang WHERE ThoiGianLap LIKE '2026-06-17%' AND TinhTrang = 'completed'")
results["q_d8706faef72f"] = cur6.fetchone()[0]

# 6. q_57632dfbe478: 11-2025 tiệm bán đc bnhiu tiền?
cur6.execute("SELECT SUM(TongThanhToan) FROM don_hang WHERE ThoiGianLap LIKE '2025-11%' AND TinhTrang = 'completed'")
results["q_57632dfbe478"] = cur6.fetchone()[0]

# 7. q_f823bf8a8442: Doanh thu T10/2025 được bao nhiêu?
cur6.execute("SELECT SUM(TongThanhToan) FROM don_hang WHERE ThoiGianLap LIKE '2025-10%' AND TinhTrang = 'completed'")
results["q_f823bf8a8442"] = cur6.fetchone()[0]

# 8. q_9ed7874d83b8: quy 2/2025 doanh thu tiem minh duoc bao nhieu (2025-04 to 2025-06)
cur6.execute("SELECT SUM(TongThanhToan) FROM don_hang WHERE ThoiGianLap >= '2025-04-01' AND ThoiGianLap < '2025-07-01' AND TinhTrang = 'completed'")
results["q_9ed7874d83b8"] = cur6.fetchone()[0]

# 9. q_763bf45d2822: Th11/2025 có mấy đh dthu từ 210.000đ trở lên?
cur6.execute("SELECT COUNT(DISTINCT MaHoaDon) FROM don_hang WHERE ThoiGianLap LIKE '2025-11%' AND TinhTrang = 'completed' AND TongThanhToan >= 210000")
results["q_763bf45d2822"] = cur6.fetchone()[0]

# 10. q_a727c62bb1e1: T3/2026 có mấy đh dthu từ 170.000đ trở lên?
cur6.execute("SELECT COUNT(DISTINCT MaHoaDon) FROM don_hang WHERE ThoiGianLap LIKE '2026-03%' AND TinhTrang = 'completed' AND TongThanhToan >= 170000")
results["q_a727c62bb1e1"] = cur6.fetchone()[0]

# 11. q_fc8cdf9ab156: Tháng 10 năm 2025 có mấy đơn tiền hàng từ 280.000đ trở lên vậy?
cur6.execute("SELECT COUNT(DISTINCT MaHoaDon) FROM don_hang WHERE ThoiGianLap LIKE '2025-10%' AND TinhTrang = 'completed' AND TongThanhToan >= 280000")
results["q_fc8cdf9ab156"] = cur6.fetchone()[0]

# 12. q_3b70619cf8cc: cko e coi tổng tiền hàng kác đơn nv Từ Hùng Hằng bán trog th4/2025 jùm mik nha
cur6.execute("""
    SELECT SUM(d.TongThanhToan)
    FROM don_hang d
    JOIN nhan_vien n ON d.MaNhanVien = n.MaNhanVien
    WHERE d.ThoiGianLap LIKE '2025-04%'
      AND d.TinhTrang = 'completed'
      AND n.TenGoi LIKE '%Từ Hùng Hằng%'
""")
results["q_3b70619cf8cc"] = cur6.fetchone()[0]

# 13. q_647711394825: 10-2025 nhân viên Đinh Đạt Đức bán được bnhiu tiền vậy?
cur6.execute("""
    SELECT SUM(d.TongThanhToan)
    FROM don_hang d
    JOIN nhan_vien n ON d.MaNhanVien = n.MaNhanVien
    WHERE d.ThoiGianLap LIKE '2025-10%'
      AND d.TinhTrang = 'completed'
      AND n.TenGoi LIKE '%Đinh Đạt Đức%'
""")
results["q_647711394825"] = cur6.fetchone()[0]

# 14. q_f9912ee059c9: Th6/2026 các đơn nhân viên Võ Trung Hoa bán cộng lại được bnhiu tiền hàng?
cur6.execute("""
    SELECT SUM(d.TongThanhToan)
    FROM don_hang d
    JOIN nhan_vien n ON d.MaNhanVien = n.MaNhanVien
    WHERE d.ThoiGianLap LIKE '2026-06%'
      AND d.TinhTrang = 'completed'
      AND n.TenGoi LIKE '%Võ Trung Hoa%'
""")
results["q_f9912ee059c9"] = cur6.fetchone()[0]

# dev_010 tests:
# 15. q_17743de8e260: 6-2026 bị huỷ mấy đơn nhỉ?
results["q_17743de8e260"] = sum(1 for r in orders_d10 if r["Date"].startswith("2026-06") and r["Xử lý"] == "cancelled")

# 16. q_57942b4c8feb: Th11/2025 đếm đh huỷ được bnhiu?
results["q_57942b4c8feb"] = sum(1 for r in orders_d10 if r["Date"].startswith("2025-11") and r["Xử lý"] == "cancelled")

# 17. q_be87e078ba19: Hồi 10-2025 quán bị huỷ mấy đơn vậy?
results["q_be87e078ba19"] = sum(1 for r in orders_d10 if r["Date"].startswith("2025-10") and r["Xử lý"] == "cancelled")

# 18. q_4647d2db74e4: Quý 3/2025 tiệm có bao nhiêu đơn hàng nhỉ?
results["q_4647d2db74e4"] = sum(1 for r in orders_d10 if r["Xử lý"] == "completed" and any(r["Date"].startswith(f"2025-0{m}") for m in (7, 8, 9)))

# 19. q_beeb549dd43e: T9/2025 có mấy đơn mua từ 127.000 đồng trở lên z?
results["q_beeb549dd43e"] = sum(1 for r in orders_d10 if r["Xử lý"] == "completed" and r["Date"].startswith("2025-09") and parse_num(r["Thành tiền"]) >= 127000)

# 20. q_ddcbf026a7f8: Tháng 8/2025 có bao nhiêu đơn có doanh thu từ 72.000 đồng trở lên?
results["q_ddcbf026a7f8"] = sum(1 for r in orders_d10 if r["Xử lý"] == "completed" and r["Date"].startswith("2025-08") and parse_num(r["Thành tiền"]) >= 72000)

# 21. q_4b0def80878e: Hôm qua bán được nhiêu tiền vậy? (2026-06-24)
results["q_4b0def80878e"] = round(sum(parse_num(r["Thành tiền"]) for r in orders_d10 if r["Xử lý"] == "completed" and r["Date"] == "2026-06-24"))

# 22. q_7e293cd1013a: Doanh thu hôm qua của cửa hàng là bao nhiêu? (2026-04-27)
results["q_7e293cd1013a"] = round(sum(parse_num(r["Thành tiền"]) for r in orders_d10 if r["Xử lý"] == "completed" and r["Date"] == "2026-04-27"))

# 23. q_8422709eeb7b: Doanh thu hôm nay của cửa hàng là bao nhiêu? (2025-12-19)
results["q_8422709eeb7b"] = round(sum(parse_num(r["Thành tiền"]) for r in orders_d10 if r["Xử lý"] == "completed" and r["Date"] == "2025-12-19"))

# 24. q_7f7b0eab2ab3: Hnay tiệm bán đc tổng nhiêu tiền z? (2025-05-19)
results["q_7f7b0eab2ab3"] = round(sum(parse_num(r["Thành tiền"]) for r in orders_d10 if r["Xử lý"] == "completed" and r["Date"] == "2025-05-19"))

# 25. q_acb6a360a60d: Doanh thu của cửa hàng ngày hôm qua là bao nhiêu? (as_of=2026-01-15 -> 2026-01-14)
results["q_acb6a360a60d"] = round(sum(parse_num(r["Thành tiền"]) for r in orders_d10 if r["Xử lý"] == "completed" and r["Date"] == "2026-01-14"))

# 26. q_edf890b68dfd: Bữa qua tiệm có mấy đơn hen? (as_of=2026-05-18 -> 2026-05-17)
results["q_edf890b68dfd"] = sum(1 for r in orders_d10 if r["Xử lý"] == "completed" and r["Date"] == "2026-05-17")

# 27. q_f0896eb97914: 5/25 cửa hàng thu về bao nhiêu doanh thu?
results["q_f0896eb97914"] = round(sum(parse_num(r["Thành tiền"]) for r in orders_d10 if r["Xử lý"] == "completed" and r["Date"].startswith("2025-05")))

# 28. q_ef0073de2935: 10/2025 tiệm mình thu được bao nhiêu doanh thu thế?
results["q_ef0073de2935"] = round(sum(parse_num(r["Thành tiền"]) for r in orders_d10 if r["Xử lý"] == "completed" and r["Date"].startswith("2025-10")))

# 29. q_e848f74be11e: Trong tháng 4 năm 2026, sốp có doanh thu bao nhiêu tiền?
results["q_e848f74be11e"] = round(sum(parse_num(r["Thành tiền"]) for r in orders_d10 if r["Xử lý"] == "completed" and r["Date"].startswith("2026-04")))

# 30. q_08c521dda3d9: Cả quý 4/2025 cửa hàng bán được bao nhiêu tiền?
results["q_08c521dda3d9"] = round(sum(parse_num(r["Thành tiền"]) for r in orders_d10 if r["Xử lý"] == "completed" and any(r["Date"].startswith(f"2025-{m}") for m in ("10", "11", "12"))))

# 31. q_427b79554ed7: Nước giặt xả D-nee 3000ml tháng 9/2025, tiềng báng nhiêu z?
# (checked earlier = 12692000)
results["q_427b79554ed7"] = 12692000

print(f"\nTested {len(results)} candidate questions:")
for qid, val in results.items():
    print(f"  {qid}: {val}")
