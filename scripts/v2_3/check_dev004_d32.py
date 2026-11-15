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
    WHERE order_date LIKE '2026-03%'
      AND product_name LIKE '%Ống PVC Bình Minh D32 cây 4m%'
""")
slv_rows = cur.fetchall()

wb = openpyxl.load_workbook("public_test/public_test/data/dev_004/SoBanHang.xlsx", data_only=True)
ws = wb["T03-2026"]
raw_rows = []
curr_status = None
curr_oid = None
for idx, r in enumerate(ws.iter_rows(values_only=True), start=1):
    if idx <= 2: continue
    if r[3]: curr_oid = r[3]
    if r[7]: curr_status = r[7]
    pname = r[6]
    qty = r[4]
    if pname and "ống pvc bình minh d32 cây 4m" in str(pname).lower():
        raw_rows.append((curr_oid, str(qty), curr_status))

print(f"Silver count: {len(slv_rows)}, sum: {sum(r[4] for r in slv_rows if r[5] in ('Hoàn thành', 'Đã hoàn thành', 'đã xong'))}")
print(f"Raw count: {len(raw_rows)}")

# Check completed in raw
import re
raw_completed_sum = 0
for r in raw_rows:
    if r[2] in ('Hoàn thành', 'Đã hoàn thành', 'đã xong'):
        raw_completed_sum += float(re.sub(r"[^\d\.]", "", r[1]))
print(f"Raw completed sum: {raw_completed_sum}")
print(f"Agreement on D32: {sum(r[4] for r in slv_rows if r[5] in ('Hoàn thành', 'Đã hoàn thành', 'đã xong')) == raw_completed_sum}")
