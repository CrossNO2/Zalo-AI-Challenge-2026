# -*- coding: utf-8 -*-
"""
Deep investigation of dev_001: So_chi_tiet_ban_hang.xlsx
"""
import sys
import openpyxl
import json
import csv
from pathlib import Path
from collections import Counter
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
XLSX_PATH = REPO_ROOT / "public_test" / "public_test" / "data" / "dev_001" / "So_chi_tiet_ban_hang.xlsx"

print(f"Loading {XLSX_PATH}...")
wb = openpyxl.load_workbook(XLSX_PATH, data_only=True, read_only=True)
sheet_names = wb.sheetnames
print(f"Sheets in workbook: {sheet_names}")

ws = wb[sheet_names[0]]

# Inspect all rows
total_rows = 0
header_row_idx = None
headers = []
row_types = Counter()
khach_hang_patterns = Counter()
null_product_rows = []
summary_rows = []
transaction_rows = []
all_classified_rows = []

# For checking daily sums
daily_item_sums = {} # date -> sum of items
daily_summary_sums = {} # date -> sum of summary rows

for row_idx, row in enumerate(ws.iter_rows(values_only=True), start=1):
    total_rows += 1
    if row_idx < 4:
        # Title/metadata rows
        continue
    if row_idx == 4:
        headers = [str(c).strip() if c is not None else "" for c in row]
        header_row_idx = row_idx
        continue

    # Row 5 onwards
    ng = row[0]
    ma = row[1]
    th = row[2]
    dvt = row[3]
    sl = row[4]
    dg = row[5]
    tt = row[6]
    st = row[7]
    slqd = row[8]
    kh = row[9]

    # Parse numeric Thành tiền
    tt_val = 0.0
    if tt is not None:
        try:
            tt_val = float(str(tt).replace(",", "").strip())
        except Exception:
            tt_val = 0.0

    # Date string
    ng_str = str(ng).strip() if ng is not None else ""
    kh_str = str(kh).strip() if kh is not None else ""
    th_str = str(th).strip() if th is not None else ""
    ma_str = str(ma).strip() if ma is not None else ""

    # Classify row
    # Check signals:
    # 1. Product is None
    # 2. Khách hàng has "Cộng" or "Tổng"
    # 3. Unit price is None
    # 4. Quantity is None
    is_cong_ngay = "cộng ngày" in kh_str.lower()
    is_tong_cong = "tổng cộng" in kh_str.lower() or "tổng" in kh_str.lower()
    product_is_null = (th is None or th_str == "")
    price_is_null = (dg is None or str(dg).strip() == "")
    qty_is_null = (sl is None or str(sl).strip() == "")

    if is_cong_ngay:
        classification = "DAILY_SUMMARY_ROW"
        row_types["DAILY_SUMMARY_ROW"] += 1
        summary_rows.append({
            "row_idx": row_idx, "date": ng_str, "order_id": ma_str,
            "product": th_str, "amount": tt_val, "status": st, "customer": kh_str,
            "product_null": product_is_null, "price_null": price_is_null, "qty_null": qty_is_null
        })
        daily_summary_sums[ng_str] = daily_summary_sums.get(ng_str, 0.0) + tt_val
    elif is_tong_cong:
        classification = "GRAND_OR_SUBTOTAL_ROW"
        row_types["GRAND_OR_SUBTOTAL_ROW"] += 1
        summary_rows.append({
            "row_idx": row_idx, "date": ng_str, "order_id": ma_str,
            "product": th_str, "amount": tt_val, "status": st, "customer": kh_str,
            "product_null": product_is_null, "price_null": price_is_null, "qty_null": qty_is_null
        })
    elif product_is_null and price_is_null and qty_is_null and tt_val > 0:
        classification = "SUSPECTED_SUMMARY_WITHOUT_LABEL"
        row_types["SUSPECTED_SUMMARY_WITHOUT_LABEL"] += 1
        summary_rows.append({
            "row_idx": row_idx, "date": ng_str, "order_id": ma_str,
            "product": th_str, "amount": tt_val, "status": st, "customer": kh_str,
            "product_null": product_is_null, "price_null": price_is_null, "qty_null": qty_is_null
        })
    elif product_is_null and price_is_null and qty_is_null and tt_val == 0:
        classification = "BLANK_ROW"
        row_types["BLANK_ROW"] += 1
    else:
        classification = "TRANSACTION_ROW"
        row_types["TRANSACTION_ROW"] += 1
        transaction_rows.append(row_idx)
        # Check cancellation
        st_clean = str(st).strip() if st else ""
        if st_clean not in ["Huỷ", "hủy", "Đã hủy", "trả hàng"]:
            daily_item_sums[ng_str] = daily_item_sums.get(ng_str, 0.0) + tt_val

    if "cộng" in kh_str.lower() or "tổng" in kh_str.lower():
        khach_hang_patterns[kh_str[:30]] += 1

print(f"\n--- DEV_001 INVESTIGATION RESULTS ---")
print(f"Total rows in worksheet: {total_rows:,}")
print(f"Header row: {header_row_idx} -> {headers}")
print(f"Row classification breakdown:")
for k, v in row_types.items():
    print(f"  {k}: {v:,}")

print(f"\nKhách hàng patterns with 'cộng' or 'tổng':")
for pat, cnt in khach_hang_patterns.most_common(10):
    print(f"  '{pat}': {cnt} times")

# Check alignment between daily_item_sums and daily_summary_sums
mismatches = 0
matched_days = 0
for day, sum_summary in daily_summary_sums.items():
    sum_items = daily_item_sums.get(day, 0.0)
    if abs(sum_summary - sum_items) < 0.01:
        matched_days += 1
    else:
        mismatches += 1
        if mismatches <= 5:
            print(f"  Mismatch on {day}: Summary={sum_summary:,.0f} vs Items={sum_items:,.0f} (diff={sum_summary - sum_items:,.0f})")

print(f"\nDaily summary reconciliation:")
print(f"  Matched days (Summary == Sum of active items): {matched_days}")
print(f"  Mismatched days: {mismatches}")

# Save detailed dev_001 summary records
out_json = REPO_ROOT / "reports" / "v2_1" / "dev_001_summary_rows.json"
with open(out_json, "w", encoding="utf-8") as f:
    json.dump({
        "sheet_names": sheet_names,
        "total_rows": total_rows,
        "headers": headers,
        "row_types": dict(row_types),
        "total_summary_rows": len(summary_rows),
        "summary_rows_sample": summary_rows[:20],
        "matched_days": matched_days,
        "mismatched_days": mismatches
    }, f, indent=2)

print(f"Saved summary rows investigation to {out_json}")
