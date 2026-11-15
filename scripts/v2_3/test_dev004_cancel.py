# -*- coding: utf-8 -*-
import sys
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")

wb = openpyxl.load_workbook("public_test/public_test/data/dev_004/SoBanHang.xlsx", data_only=True)
ws = wb["T03-2025"]

# Order level cancellation
raw_cancel_orders = set()
curr_oid = None
for idx, r in enumerate(ws.iter_rows(values_only=True), start=1):
    if idx <= 2: continue
    if r[3]: curr_oid = r[3]
    status = r[7]
    if status == "Huỷ đơn" and curr_oid:
        raw_cancel_orders.add(curr_oid)

print(f"Raw dev_004 March 2025 cancelled orders ('Huỷ đơn'): {len(raw_cancel_orders)}")
