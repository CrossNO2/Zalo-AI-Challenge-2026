# -*- coding: utf-8 -*-
import sys
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")

raw_file = "public_test/public_test/data/dev_002/BanHang_T5_2025.xlsx"
wb = openpyxl.load_workbook(raw_file, data_only=True)
ws = wb["DonHang_ChiTiet"]
rows = list(ws.iter_rows(values_only=True))

sum_rows = [r for r in rows if any("tổng" in str(c).lower() or "cộng" in str(c).lower() for c in r if c is not None)]
print(f"Total rows with tong/cong: {len(sum_rows)}")
for r in sum_rows[:15]:
    print(" ", [str(c)[:25] for c in r if c is not None])
