# -*- coding: utf-8 -*-
import sys
import openpyxl
import re

sys.stdout.reconfigure(encoding="utf-8")

wb = openpyxl.load_workbook("public_test/public_test/data/dev_005/BanHang_Thang02_2025.xlsx", data_only=True)
ws = wb["DonHang_ChiTiet"]

raw_losartan_tot = 0.0
raw_rows = []
for idx, r in enumerate(ws.iter_rows(min_row=5, values_only=True), start=5):
    oid, dt, status, cust, pname, qty, price, total = r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]
    if status in ("ok", "Đã giao") and pname and "savi losartan 50mg" in str(pname).lower():
        raw_rows.append((oid, pname, qty, price, total))
        if total is not None:
            if isinstance(total, (int, float)):
                raw_losartan_tot += float(total)
            else:
                s = re.sub(r"[^\d\.]", "", str(total).replace(",", ""))
                if s: raw_losartan_tot += float(s)

print(f"Raw dev_005 Savi Losartan Feb 2025 rows ({len(raw_rows)}): sum = {raw_losartan_tot}")
for r in raw_rows[:5]:
    print(" ", r)
