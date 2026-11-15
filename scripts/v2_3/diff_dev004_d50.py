# -*- coding: utf-8 -*-
import sys
import sqlite3
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()

cur.execute("""
    SELECT order_id, line_index, order_date, product_name, quantity, order_status
    FROM slv_dev_004_sales_order_items
    WHERE order_date LIKE '2026-05%'
      AND product_name LIKE '%Ống PVC Bình Minh D50 cây 4m%'
""")
slv_rows = cur.fetchall()
print(f"Silver rows ({len(slv_rows)}):")
for r in slv_rows:
    print(" ", r)
