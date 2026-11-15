# -*- coding: utf-8 -*-
import sys
import sqlite3
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()

# Silver count for Q2/2025 (months 04, 05, 06)
cur.execute("""
    SELECT COUNT(DISTINCT [Mã đơn hàng])
    FROM slv_dev_002_orders_all
    WHERE [Ngày đặt hàng] >= '2025-04-01' AND [Ngày đặt hàng] <= '2025-06-30'
      AND [Trạng thái đơn hàng] = 'Đã hoàn thành'
      AND [Mã đơn hàng] LIKE 'ORD%'
""")
slv_q2 = cur.fetchone()[0]
print(f"Silver Q2 2025 distinct completed orders: {slv_q2}")

# Raw check
raw_q2_orders = set()
for fn in ["BanHang_T4_2025.xlsx", "BanHang_T5_2025.xlsx", "BanHang_T6_2025.xlsx"]:
    wb = openpyxl.load_workbook(f"public_test/public_test/data/dev_002/{fn}", data_only=True)
    ws = wb["DonHang_ChiTiet"]
    for r in ws.iter_rows(min_row=5, values_only=True):
        oid, dt, status = r[0], r[1], r[2]
        if status == "Đã hoàn thành" and oid and str(oid).startswith("ORD"):
            raw_q2_orders.add(str(oid))

print(f"Raw Excel Q2 2025 distinct completed orders: {len(raw_q2_orders)}")
print(f"Agreement: {slv_q2 == len(raw_q2_orders)}")
