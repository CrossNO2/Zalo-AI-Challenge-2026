import sys, openpyxl

wb = openpyxl.load_workbook("public_test/public_test/data/dev_001/So_chi_tiet_ban_hang.xlsx", data_only=True, read_only=True)
ws = wb.active
c_0111 = 0
s_0111 = 0
c_1101 = 0
s_1101 = 0

for i, row in enumerate(ws.iter_rows(values_only=True)):
    if i > 4 and row[0]:
        st = row[7]
        if st and str(st).strip() in ["Huỷ", "hủy", "Đã hủy", "trả hàng"]:
            continue
        tt = float(str(row[6]).replace(",", "").strip()) if row[6] else 0.0
        if row[0] == "01/11/2025":
            c_0111 += 1
            s_0111 += tt
        elif row[0] == "11/01/2025":
            c_1101 += 1
            s_1101 += tt

print(f"Excel 01/11/2025: count={c_0111}, sum={s_0111:,.0f}")
print(f"Excel 11/01/2025: count={c_1101}, sum={s_1101:,.0f}")
print(f"Combined: count={c_0111 + c_1101}, sum={s_0111 + s_1101:,.0f}")
