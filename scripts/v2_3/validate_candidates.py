# -*- coding: utf-8 -*-
"""
Validate candidates: compute both from canonical Silver and raw sources
"""
import sys
import json
import sqlite3
import openpyxl
from datetime import datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8")

db_path = "data/v2_1/canonical_v2_1.db"
conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
cur = conn.cursor()

def test_monthly_rev_dev002(ym):
    # Silver
    cur.execute("""
        SELECT ROUND(SUM(CAST([Tổng tiền] AS REAL)), 0)
        FROM slv_dev_002_orders_all
        WHERE [Ngày đặt hàng] LIKE ?
          AND [Trạng thái đơn hàng] = 'Đã hoàn thành'
    """, (f"{ym}%",))
    slv_val = cur.fetchone()[0]
    
    # Raw source: BanHang_T{m}_{y}.xlsx
    y, m = ym.split("-")
    raw_file = f"public_test/public_test/data/dev_002/BanHang_T{int(m)}_{y}.xlsx"
    wb = openpyxl.load_workbook(raw_file, data_only=True)
    raw_val = 0
    # Let's inspect raw sheets
    for sname in wb.sheetnames:
        if "donhang" in sname.lower() or "chitiet" in sname.lower() or "banhang" in sname.lower():
            ws = wb[sname]
            for r in ws.iter_rows(min_row=2, values_only=True):
                # Check status and amount
                # let's see columns
                pass
    return slv_val

print("Testing monthly rev dev_002 2025-05:")
cur.execute("""
    SELECT ROUND(SUM(CAST([Tổng tiền] AS REAL)), 0)
    FROM slv_dev_002_orders_all
    WHERE [Ngày đặt hàng] LIKE '2025-05%'
      AND [Trạng thái đơn hàng] = 'Đã hoàn thành'
""")
print("  dev_002 2025-05:", cur.fetchone()[0])

cur.execute("""
    SELECT ROUND(SUM(CAST([Tổng tiền] AS REAL)), 0)
    FROM slv_dev_002_orders_all
    WHERE [Ngày đặt hàng] LIKE '2025-12%'
      AND [Trạng thái đơn hàng] = 'Đã hoàn thành'
""")
print("  dev_002 2025-12:", cur.fetchone()[0])

cur.execute("""
    SELECT ROUND(SUM(CAST([Tổng tiền] AS REAL)), 0)
    FROM slv_dev_002_orders_all
    WHERE [Ngày đặt hàng] LIKE '2026-01%'
      AND [Trạng thái đơn hàng] = 'Đã hoàn thành'
""")
print("  dev_002 2026-01:", cur.fetchone()[0])
