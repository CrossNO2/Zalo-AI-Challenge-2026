# -*- coding: utf-8 -*-
"""
Independent Raw Verification for dev_005 Daily Revenue Thresholds
"""
import sys
import openpyxl
from collections import defaultdict
import re

sys.stdout.reconfigure(encoding="utf-8")

def parse_num(v):
    if v is None: return 0.0
    if isinstance(v, (int, float)): return float(v)
    s = str(v).replace(",", "")
    s = re.sub(r"[^\d\.]", "", s)
    return float(s) if s else 0.0

# 1. Mar 2025 (>= 10M)
wb_25 = openpyxl.load_workbook("public_test/public_test/data/dev_005/BanHang_Thang03_2025.xlsx", data_only=True)
ws_25 = wb_25["DonHang_ChiTiet"]
raw_daily_25 = defaultdict(float)
for r in ws_25.iter_rows(min_row=5, values_only=True):
    oid, dt_val, status, cust, pname, qty, price, total = r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]
    if status in ("ok", "Đã giao") and oid and str(oid).startswith("ORD"):
        dt_str = ""
        if hasattr(dt_val, "strftime"):
            dt_str = dt_val.strftime("%Y-%m-%d")
        elif dt_val:
            parts = str(dt_val).split("/")
            if len(parts) == 3:
                dt_str = f"{parts[2]}-{parts[1].zfill(2)}-{parts[0].zfill(2)}"
            else:
                dt_str = str(dt_val)[:10]
        raw_daily_25[dt_str] += parse_num(total)

days_mar25_10m = sum(1 for d, tot in raw_daily_25.items() if tot >= 10000000)
print(f"Raw dev_005 Mar 2025 days >= 10M: {days_mar25_10m}")

# 2. Mar 2026 (>= 11M)
wb_26 = openpyxl.load_workbook("public_test/public_test/data/dev_005/BanHang_Thang03_2026.xlsx", data_only=True)
ws_26 = wb_26["DonHang_ChiTiet"]
raw_daily_26 = defaultdict(float)
for r in ws_26.iter_rows(min_row=5, values_only=True):
    oid, dt_val, status, cust, pname, qty, price, total = r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]
    if status in ("ok", "Đã giao") and oid and str(oid).startswith("ORD"):
        dt_str = ""
        if hasattr(dt_val, "strftime"):
            dt_str = dt_val.strftime("%Y-%m-%d")
        elif dt_val:
            parts = str(dt_val).split("/")
            if len(parts) == 3:
                dt_str = f"{parts[2]}-{parts[1].zfill(2)}-{parts[0].zfill(2)}"
            else:
                dt_str = str(dt_val)[:10]
        raw_daily_26[dt_str] += parse_num(total)

days_mar26_11m = sum(1 for d, tot in raw_daily_26.items() if tot >= 11000000)
print(f"Raw dev_005 Mar 2026 days >= 11M: {days_mar26_11m}")
