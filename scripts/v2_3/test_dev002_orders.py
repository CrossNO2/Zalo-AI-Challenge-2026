# -*- coding: utf-8 -*-
import sys
import sqlite3
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()

# Silver count for 2025-11-01
cur.execute("""
    SELECT COUNT(DISTINCT [Mã đơn hàng])
    FROM slv_dev_002_orders_all
    WHERE [Ngày đặt hàng] = '2025-11-01'
      AND [Trạng thái đơn hàng] = 'Đã hoàn thành'
      AND [Mã đơn hàng] LIKE 'ORD%'
""")
slv_orders = cur.fetchone()[0]
print(f"Silver distinct orders on 2025-11-01: {slv_orders}")

# Raw Excel count for 2025-11-01
raw_file = "public_test/public_test/data/dev_002/BanHang_T11_2025.xlsx"
wb = openpyxl.load_workbook(raw_file, data_only=True)
ws = wb["DonHang_ChiTiet"]
raw_orders = set()
for r in ws.iter_rows(min_row=5, values_only=True):
    oid, dt, status = r[0], r[1], r[2]
    # Check date: could be datetime or str
    dt_str = ""
    if hasattr(dt, "strftime"):
        dt_str = dt.strftime("%Y-%m-%d")
    elif dt:
        parts = str(dt).split("/")
        if len(parts) == 3:
            dt_str = f"{parts[2]}-{parts[1].zfill(2)}-{parts[0].zfill(2)}"
    if dt_str == "2025-11-01" and status == "Đã hoàn thành" and str(oid).startswith("ORD"):
        raw_orders.add(str(oid))

print(f"Raw Excel distinct orders on 2025-11-01: {len(raw_orders)}")
print(f"Agreement: {slv_orders == len(raw_orders)}")
