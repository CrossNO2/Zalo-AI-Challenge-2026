import sys, openpyxl
from datetime import datetime

wb = openpyxl.load_workbook("public_test/public_test/data/dev_001/So_chi_tiet_ban_hang.xlsx", data_only=True, read_only=True)
ws = wb.active
dates_seen = []
count_2025_11 = 0
sum_2025_11 = 0

for row_idx, row in enumerate(ws.iter_rows(values_only=True), start=1):
    if row_idx <= 4:
        continue
    ng = row[0]
    tt = row[6]
    st = row[7]
    if st and str(st).strip() in ["Huỷ", "hủy", "Đã hủy", "trả hàng"]:
        continue
    if ng:
        # Check raw ng
        ng_raw = str(ng)
        if "2025-11" in ng_raw or "/11/2025" in ng_raw:
            count_2025_11 += 1
            if tt:
                try:
                    sum_2025_11 += float(str(tt).replace(",", "").strip())
                except:
                    pass

print("Raw Excel 2025-11 count:", count_2025_11, "sum:", sum_2025_11)
