# -*- coding: utf-8 -*-
import sys
import openpyxl
import re

sys.stdout.reconfigure(encoding="utf-8")

raw_file = "public_test/public_test/data/dev_004/SoBanHang.xlsx"
wb = openpyxl.load_workbook(raw_file, data_only=True)

# 1. T05-2026 for D50
ws_05 = wb["T05-2026"]
raw_pvc50 = 0
curr_status = None
for idx, r in enumerate(ws_05.iter_rows(values_only=True), start=1):
    if idx <= 2: continue
    status = r[7]
    if status is not None and str(status).strip():
        curr_status = str(status).strip()
    
    pname = r[6]
    qty_raw = r[4]
    if pname and "ống pvc bình minh d50 cây 4m" in str(pname).lower():
        if curr_status in ("Hoàn thành", "Đã hoàn thành", "đã xong"):
            q_num = re.sub(r"[^\d\.]", "", str(qty_raw))
            if q_num:
                raw_pvc50 += float(q_num)

print(f"Raw SoBanHang with forward-fill PVC D50 (2026-05): {raw_pvc50}")

# 2. T03-2026 for D32
ws_03 = wb["T03-2026"]
raw_pvc32 = 0
curr_status = None
for idx, r in enumerate(ws_03.iter_rows(values_only=True), start=1):
    if idx <= 2: continue
    status = r[7]
    if status is not None and str(status).strip():
        curr_status = str(status).strip()
    
    pname = r[6]
    qty_raw = r[4]
    if pname and "ống pvc bình minh d32 cây 4m" in str(pname).lower():
        if curr_status in ("Hoàn thành", "Đã hoàn thành", "đã xong"):
            q_num = re.sub(r"[^\d\.]", "", str(qty_raw))
            if q_num:
                raw_pvc32 += float(q_num)

print(f"Raw SoBanHang with forward-fill PVC D32 (2026-03): {raw_pvc32}")
