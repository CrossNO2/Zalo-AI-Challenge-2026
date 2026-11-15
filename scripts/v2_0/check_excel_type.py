import sys, openpyxl

wb = openpyxl.load_workbook("public_test/public_test/data/dev_001/So_chi_tiet_ban_hang.xlsx", data_only=True, read_only=True)
ws = wb.active
for i, row in enumerate(ws.iter_rows(values_only=True)):
    if 4 < i < 10:
        print("Excel row[0]:", repr(row[0]), type(row[0]))
