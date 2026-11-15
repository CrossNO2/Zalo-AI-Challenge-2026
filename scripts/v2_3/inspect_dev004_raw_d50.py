# -*- coding: utf-8 -*-
import sys
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")

wb = openpyxl.load_workbook("public_test/public_test/data/dev_004/SoBanHang.xlsx", data_only=True)
ws = wb["T05-2026"]
curr_status = None
curr_oid = None
for idx, r in enumerate(ws.iter_rows(values_only=True), start=1):
    if idx <= 2: continue
    if r[3]: curr_oid = r[3]
    if r[7]: curr_status = r[7]
    pname = r[6]
    qty = r[4]
    if pname and "ống pvc bình minh d50 cây 4m" in str(pname).lower():
        print(f"Row {idx}: oid={curr_oid}, status={curr_status}, qty={qty}")
