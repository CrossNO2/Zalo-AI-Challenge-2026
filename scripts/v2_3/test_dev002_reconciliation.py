# -*- coding: utf-8 -*-
import sys
import openpyxl
import sqlite3

sys.stdout.reconfigure(encoding="utf-8")

raw_file = "public_test/public_test/data/dev_002/BanHang_T5_2025.xlsx"
wb = openpyxl.load_workbook(raw_file, data_only=True)
ws = wb["DonHang_ChiTiet"]

raw_tong_ngay_sum = 0
for idx, r in enumerate(ws.iter_rows(values_only=True), start=1):
    str_cells = [str(c) for c in r if c is not None]
    if any("tổng ngày" in c.lower() for c in str_cells):
        val = r[7]
        if isinstance(val, (int, float)):
            raw_tong_ngay_sum += val
        elif isinstance(val, str):
            import re
            num = re.sub(r"[^\d]", "", val)
            if num: raw_tong_ngay_sum += float(num)

print(f"BanHang_T5_2025.xlsx raw TỔNG NGÀY sum: {raw_tong_ngay_sum:,.0f}")

conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()
cur.execute("""
    SELECT ROUND(SUM(CAST([Tổng tiền] AS REAL)), 0)
    FROM slv_dev_002_orders_all
    WHERE [Ngày đặt hàng] LIKE '2025-05%'
      AND [Trạng thái đơn hàng] = 'Đã hoàn thành'
""")
silver_completed = cur.fetchone()[0]
print(f"Silver completed sum 2025-05: {silver_completed:,.0f}")

cur.execute("""
    SELECT ROUND(SUM(CAST([Tổng tiền] AS REAL)), 0)
    FROM slv_dev_002_orders_all
    WHERE [Ngày đặt hàng] LIKE '2025-05%'
""")
silver_all = cur.fetchone()[0]
print(f"Silver all sum 2025-05: {silver_all:,.0f}")
