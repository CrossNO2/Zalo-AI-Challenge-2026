# -*- coding: utf-8 -*-
"""
Inspect raw sheets and summary rows in dev_002 BanHang_T5_2025.xlsx
"""
import sys
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")

raw_file = "public_test/public_test/data/dev_002/BanHang_T5_2025.xlsx"
wb = openpyxl.load_workbook(raw_file, data_only=True)
print("Sheet names in BanHang_T5_2025.xlsx:", wb.sheetnames)

for sname in wb.sheetnames:
    ws = wb[sname]
    print(f"\nSheet: {sname} (max_row={ws.max_row})")
    rows = list(ws.iter_rows(values_only=True))
    if rows:
        print("  Header:", rows[0][:8])
        # Check if any row has 'Tổng' or 'Cộng'
        sum_rows = [r for r in rows if any("tổng" in str(c).lower() or "cộng" in str(c).lower() for c in r if c is not None)]
        print(f"  Rows with 'tổng' or 'cộng': {len(sum_rows)}")
        if sum_rows:
            print("  Sample summary row:", sum_rows[0][:6])
