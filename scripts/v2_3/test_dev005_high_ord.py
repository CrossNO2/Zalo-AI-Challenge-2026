# -*- coding: utf-8 -*-
import sys
import sqlite3
import openpyxl
from collections import defaultdict
import re

sys.stdout.reconfigure(encoding="utf-8")

# 1. Silver
conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()

cur.execute("""
    SELECT COUNT(*) FROM (
        SELECT [Mã đơn hàng], SUM(CAST([Tổng tiền] AS REAL)) as ord_tot
        FROM slv_dev_005_orders_all
        WHERE [Ngày đặt hàng] LIKE '2025-08%'
          AND [Trạng thái đơn hàng] IN ('ok', 'Đã giao')
          AND [Mã đơn hàng] LIKE 'ORD%'
        GROUP BY [Mã đơn hàng]
        HAVING ord_tot >= 40000
    )
""")
slv_high_aug = cur.fetchone()[0]
print(f"Silver dev_005 2025-08 orders >= 40k: {slv_high_aug}")

# 2. Raw Excel
wb = openpyxl.load_workbook("public_test/public_test/data/dev_005/BanHang_Thang08_2025.xlsx", data_only=True)
ws = wb["DonHang_ChiTiet"]
raw_order_totals = defaultdict(float)
for r in ws.iter_rows(min_row=5, values_only=True):
    oid, dt, status, cust, pname, qty, price, total = r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]
    if status in ("ok", "Đã giao") and oid and str(oid).startswith("ORD"):
        if total is not None:
            if isinstance(total, (int, float)):
                raw_order_totals[str(oid)] += float(total)
            else:
                s = re.sub(r"[^\d\.]", "", str(total).replace(",", ""))
                if s: raw_order_totals[str(oid)] += float(s)

raw_high_aug = sum(1 for oid, tot in raw_order_totals.items() if tot >= 40000)
print(f"Raw dev_005 2025-08 orders >= 40k: {raw_high_aug}")
print(f"Agreement: {slv_high_aug == raw_high_aug}")
