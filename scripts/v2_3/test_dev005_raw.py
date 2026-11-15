# -*- coding: utf-8 -*-
"""
Independent Raw Verification for dev_005 from raw Excel workbooks
"""
import sys
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")

# 1. q_6cd986ac9717: cancelled Feb 2025
wb_feb = openpyxl.load_workbook("public_test/public_test/data/dev_005/BanHang_Thang02_2025.xlsx", data_only=True)
ws_feb = wb_feb["DonHang_ChiTiet"]
raw_feb_cancel = set()
for r in ws_feb.iter_rows(min_row=5, values_only=True):
    oid, dt, status = r[0], r[1], r[2]
    if status in ("hủy", "Đã huỷ") and oid and str(oid).startswith("ORD"):
        raw_feb_cancel.add(str(oid))

print(f"Raw dev_005 Feb 2025 cancelled orders: {len(raw_feb_cancel)}")

# 2. q_cc69cb411f24: cancelled Oct 2025
wb_oct = openpyxl.load_workbook("public_test/public_test/data/dev_005/BanHang_Thang10_2025.xlsx", data_only=True)
ws_oct = wb_oct["DonHang_ChiTiet"]
raw_oct_cancel = set()
for r in ws_oct.iter_rows(min_row=5, values_only=True):
    oid, dt, status = r[0], r[1], r[2]
    if status in ("hủy", "Đã huỷ") and oid and str(oid).startswith("ORD"):
        raw_oct_cancel.add(str(oid))

print(f"Raw dev_005 Oct 2025 cancelled orders: {len(raw_oct_cancel)}")
