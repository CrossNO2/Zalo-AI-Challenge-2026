import sys, openpyxl
sys.stdout.reconfigure(encoding="utf-8")

wb = openpyxl.load_workbook("public_test/public_test/data/dev_001/So_chi_tiet_ban_hang.xlsx", read_only=True)
ws = wb.active
for i, row in enumerate(ws.iter_rows(values_only=True)):
    if i < 6:
        print(f"Row {i}:", [str(c) for c in row])
    else:
        break
