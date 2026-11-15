# -*- coding: utf-8 -*-
import sys
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")

raw_file = "public_test/public_test/data/dev_002/BanHang_T5_2025.xlsx"
wb = openpyxl.load_workbook(raw_file, data_only=True)
ws = wb["DonHang_ChiTiet"]

for idx, r in enumerate(ws.iter_rows(values_only=True), start=1):
    if idx <= 20:
        print(f"Row {idx}: {r}")
