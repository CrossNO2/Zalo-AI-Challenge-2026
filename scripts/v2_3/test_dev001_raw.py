# -*- coding: utf-8 -*-
"""
Independent Raw Verification for dev_001 Candidates directly from Excel
"""
import sys
import openpyxl
import re
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")

raw_file = "public_test/public_test/data/dev_001/So_chi_tiet_ban_hang.xlsx"
wb = openpyxl.load_workbook(raw_file, data_only=True)
ws = wb.active

def parse_num(v):
    if v is None: return 0.0
    if isinstance(v, (int, float)): return float(v)
    s = str(v).replace(",", "")
    s = re.sub(r"[^\d\.]", "", s)
    return float(s) if s else 0.0

raw_orders_today = set()
raw_rev_today = 0.0
raw_cancel_may26 = set()
raw_cancel_apr26 = set()
raw_milk_may25 = 0.0
raw_daily_nov25 = defaultdict(float)

for idx, r in enumerate(ws.iter_rows(min_row=5, values_only=True), start=5):
    dt_val, oid, pname, unit, qty, price, amount, status = r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]
    
    # Filter summary rows
    if pname and "cộng ngày" in str(pname).lower():
        continue
        
    dt_str = ""
    if hasattr(dt_val, "strftime"):
        dt_str = dt_val.strftime("%Y-%m-%d")
    elif dt_val:
        parts = str(dt_val).split("/")
        if len(parts) == 3:
            dt_str = f"{parts[2]}-{parts[1].zfill(2)}-{parts[0].zfill(2)}"
        else:
            dt_str = str(dt_val)[:10]

    # 1. 2026-02-20 completed orders
    if dt_str == "2026-02-20" and status in ("Hoàn thành", "đã xong"):
        raw_orders_today.add(str(oid))
        
    # 2. 2026-06-26 revenue
    if dt_str == "2026-06-26" and status in ("Hoàn thành", "đã xong"):
        raw_rev_today += parse_num(amount)
        
    # 3. 2026-05 cancelled
    if dt_str.startswith("2026-05") and status in ("khách hủy", "Đã hủy đơn"):
        raw_cancel_may26.add(str(oid))
        
    # 4. 2026-04 cancelled
    if dt_str.startswith("2026-04") and status in ("khách hủy", "Đã hủy đơn"):
        raw_cancel_apr26.add(str(oid))
        
    # 5. Sữa đặc Ông Thọ 2025-05
    if dt_str.startswith("2025-05") and status in ("Hoàn thành", "đã xong"):
        if pname and "sữa đặc ông thọ 380g" in str(pname).lower():
            raw_milk_may25 += parse_num(amount)
            
    # 6. Nov 2025 daily revenue
    if dt_str.startswith("2025-11") and status in ("Hoàn thành", "đã xong"):
        raw_daily_nov25[dt_str] += parse_num(amount)

raw_days_nov25 = sum(1 for d, amt in raw_daily_nov25.items() if amt >= 9500000)

print("Raw Excel dev_001 results:")
print(f"  q_8fef6f1e6ff0 (orders on 2026-02-20)     : {len(raw_orders_today)}")
print(f"  q_625ec1abde64 (rev on 2026-06-26)        : {round(raw_rev_today)}")
print(f"  q_b3c5bd56d757 (cancelled in 2026-05)     : {len(raw_cancel_may26)}")
print(f"  q_b963dcade0d3 (cancelled in 2026-04)     : {len(raw_cancel_apr26)}")
print(f"  q_d95266d008e5 (Sữa đặc Ông Thọ 2025-05)  : {round(raw_milk_may25)}")
print(f"  q_4f77d67fdf9c (days >= 9.5M in 2025-11)  : {raw_days_nov25}")
