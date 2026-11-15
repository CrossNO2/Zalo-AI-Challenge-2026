# -*- coding: utf-8 -*-
import sys
import openpyxl
from collections import defaultdict
import re

sys.stdout.reconfigure(encoding="utf-8")

wb = openpyxl.load_workbook("public_test/public_test/data/dev_004/SoBanHang.xlsx", data_only=True)
ws = wb["T05-2026"]

raw_order_totals = defaultdict(float)
raw_order_status = {}
curr_oid = None
for idx, r in enumerate(ws.iter_rows(values_only=True), start=1):
    if idx <= 2: continue
    if r[3]:
        curr_oid = r[3]
    if r[7]:
        raw_order_status[curr_oid] = r[7]
    amount = r[9]
    if amount is not None and curr_oid:
        # clean amount
        if isinstance(amount, (int, float)):
            raw_order_totals[curr_oid] += float(amount)
        else:
            clean_s = re.sub(r"[^\d]", "", str(amount))
            if clean_s: raw_order_totals[curr_oid] += float(clean_s)

completed_high_val = 0
for oid, tot in raw_order_totals.items():
    if raw_order_status.get(oid) in ("Hoàn thành", "Đã hoàn thành", "đã xong"):
        if tot >= 1800000:
            completed_high_val += 1

print(f"Raw dev_004 May 2026 completed orders >= 1.8M: {completed_high_val}")
