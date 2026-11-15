import sys, openpyxl

wb = openpyxl.load_workbook("public_test/public_test/data/dev_001/So_chi_tiet_ban_hang.xlsx", data_only=True, read_only=True)
ws = wb.active
count_nov = 0
sum_nov = 0
for i, row in enumerate(ws.iter_rows(values_only=True)):
    if i > 4 and row[0]:
        parts = str(row[0]).split("/")
        if len(parts) == 3:
            d, m, y = int(parts[0]), int(parts[1]), int(parts[2])
            if m == 11 and y == 2025:
                st = row[7]
                if st and str(st).strip() in ["Huỷ", "hủy", "Đã hủy", "trả hàng"]:
                    continue
                count_nov += 1
                tt = row[6]
                if tt:
                    sum_nov += float(str(tt).replace(",", "").strip())

print(f"Excel Month 11/2025: count={count_nov}, sum={sum_nov:,.0f}")
