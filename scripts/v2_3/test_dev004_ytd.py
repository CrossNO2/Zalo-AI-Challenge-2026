# -*- coding: utf-8 -*-
import sys
import sqlite3
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()

# dev_004 from 2025-01-01 to 2025-05-12
cur.execute("""
    SELECT COUNT(DISTINCT order_id)
    FROM slv_dev_004_sales_order_items
    WHERE order_date >= '2025-01-01' AND order_date <= '2025-05-12'
      AND order_status IN ('Hoàn thành', 'Đã hoàn thành', 'đã xong')
""")
slv_orders = cur.fetchone()[0]
print(f"Silver dev_004 YTD completed orders (2025-01-01 to 2025-05-12): {slv_orders}")

# Raw Excel
wb = openpyxl.load_workbook("public_test/public_test/data/dev_004/SoBanHang.xlsx", data_only=True)
raw_orders = set()
for sname in ["T01-2025", "T02-2025", "T03-2025", "T04-2025", "T05-2025"]:
    ws = wb[sname]
    curr_oid = None
    curr_status = None
    for idx, r in enumerate(ws.iter_rows(values_only=True), start=1):
        if idx <= 2: continue
        if r[3]: curr_oid = str(r[3])
        if r[7]: curr_status = str(r[7]).strip()
        dt_val = r[2]
        dt_str = ""
        if hasattr(dt_val, "strftime"):
            dt_str = dt_val.strftime("%Y-%m-%d")
        elif dt_val:
            parts = str(dt_val).split("/")
            if len(parts) == 3:
                dt_str = f"{parts[2]}-{parts[1].zfill(2)}-{parts[0].zfill(2)}"
            else:
                dt_str = str(dt_val)[:10]
        if "2025-01-01" <= dt_str <= "2025-05-12":
            if curr_status in ("Hoàn thành", "Đã hoàn thành", "đã xong") and curr_oid:
                raw_orders.add(curr_oid)

print(f"Raw dev_004 YTD completed orders: {len(raw_orders)}")
print(f"Agreement: {slv_orders == len(raw_orders)}")
