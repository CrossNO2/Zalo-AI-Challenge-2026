# -*- coding: utf-8 -*-
"""
Test dev_001 candidates: Silver vs Raw So_chi_tiet_ban_hang.xlsx
"""
import sys
import sqlite3
import openpyxl
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()

# 1. q_8fef6f1e6ff0: Hôm nay bán đc mấy đơn rồi ta? (as_of=2026-02-20)
cur.execute("""
    SELECT COUNT(DISTINCT order_id)
    FROM slv_dev_001_sales
    WHERE order_date = '2026-02-20'
      AND order_status IN ('Hoàn thành', 'đã xong')
""")
slv_orders_today = cur.fetchone()[0]

# 2. q_625ec1abde64: Hnay tiệm bán đc bnhiu tiền rồi? (as_of=2026-06-26)
cur.execute("""
    SELECT SUM(line_total)
    FROM slv_dev_001_sales
    WHERE order_date = '2026-06-26'
      AND order_status IN ('Hoàn thành', 'đã xong')
""")
slv_rev_today = cur.fetchone()[0]

# 3. q_b3c5bd56d757: 5-2026 huỷ mất mấy đơn z?
cur.execute("""
    SELECT COUNT(DISTINCT order_id)
    FROM slv_dev_001_sales
    WHERE order_date LIKE '2026-05%'
      AND order_status IN ('khách hủy', 'Đã hủy đơn')
""")
slv_cancel_may26 = cur.fetchone()[0]

# 4. q_b963dcade0d3: 4/26 có mấy đh bị huỷ hả?
cur.execute("""
    SELECT COUNT(DISTINCT order_id)
    FROM slv_dev_001_sales
    WHERE order_date LIKE '2026-04%'
      AND order_status IN ('khách hủy', 'Đã hủy đơn')
""")
slv_cancel_apr26 = cur.fetchone()[0]

# 5. q_d95266d008e5: Tiền bán Sữa đặc Ông Thọ 380g tháng 5/2025 là bao nhiêu?
cur.execute("""
    SELECT SUM(line_total)
    FROM slv_dev_001_sales
    WHERE order_date LIKE '2025-05%'
      AND order_status IN ('Hoàn thành', 'đã xong')
      AND product_name LIKE '%Sữa đặc Ông Thọ 380g%'
""")
slv_milk_may25 = cur.fetchone()[0]

# 6. q_4f77d67fdf9c: T11/2025 bao nhieu ngay doanh thu tu 9.500.000d tro lne?
cur.execute("""
    SELECT COUNT(*) FROM (
        SELECT order_date, SUM(line_total) as daily_rev
        FROM slv_dev_001_sales
        WHERE order_date LIKE '2025-11%'
          AND order_status IN ('Hoàn thành', 'đã xong')
        GROUP BY order_date
        HAVING daily_rev >= 9500000
    )
""")
slv_days_nov25 = cur.fetchone()[0]

print("Silver dev_001 results:")
print(f"  q_8fef6f1e6ff0 (orders on 2026-02-20)     : {slv_orders_today}")
print(f"  q_625ec1abde64 (rev on 2026-06-26)        : {slv_rev_today}")
print(f"  q_b3c5bd56d757 (cancelled in 2026-05)     : {slv_cancel_may26}")
print(f"  q_b963dcade0d3 (cancelled in 2026-04)     : {slv_cancel_apr26}")
print(f"  q_d95266d008e5 (Sữa đặc Ông Thọ 2025-05)  : {slv_milk_may25}")
print(f"  q_4f77d67fdf9c (days >= 9.5M in 2025-11)  : {slv_days_nov25}")
