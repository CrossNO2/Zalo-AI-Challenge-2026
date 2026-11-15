# -*- coding: utf-8 -*-
import sys
import sqlite3
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()

# Silver count for 2025-01-01 to 2025-09-12
cur.execute("""
    SELECT COUNT(DISTINCT order_id)
    FROM slv_dev_001_sales
    WHERE order_date >= '2025-01-01' AND order_date <= '2025-09-12'
      AND order_status IN ('Hoàn thành', 'đã xong')
""")
slv_ytd = cur.fetchone()[0]
print(f"Silver dev_001 YTD orders (2025-01-01 to 2025-09-12): {slv_ytd}")

# Raw Excel
wb = openpyxl.load_workbook("public_test/public_test/data/dev_001/So_chi_tiet_ban_hang.xlsx", data_only=True)
ws = wb.active
raw_ytd_orders = set()
for idx, r in enumerate(ws.iter_rows(min_row=5, values_only=True), start=5):
    dt_val, oid, pname, unit, qty, price, amount, status = r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]
    if pname and "cộng ngày" in str(pname).lower(): continue
    if status in ("Hoàn thành", "đã xong"):
        dt_str = ""
        if hasattr(dt_val, "strftime"):
            dt_str = dt_val.strftime("%Y-%m-%d")
        elif dt_val:
            parts = str(dt_val).split("/")
            if len(parts) == 3:
                dt_str = f"{parts[2]}-{parts[1].zfill(2)}-{parts[0].zfill(2)}"
            else:
                dt_str = str(dt_val)[:10]
        if "2025-01-01" <= dt_str <= "2025-09-12":
            raw_ytd_orders.add(str(oid))

print(f"Raw dev_001 YTD orders: {len(raw_ytd_orders)}")
print(f"Agreement: {slv_ytd == len(raw_ytd_orders)}")
