import sys, openpyxl

wb = openpyxl.load_workbook("public_test/public_test/data/dev_001/So_chi_tiet_ban_hang.xlsx", data_only=True, read_only=True)
ws = wb.active
for row in ws.iter_rows(values_only=True):
    if len(row) > 1:
        if row[1] == 'ORD018344':
            print("Excel ORD018344:", row)
        elif row[1] == 'ORD018345':
            print("Excel ORD018345:", row)
        elif row[1] == 'ORD018346':
            print("Excel ORD018346:", row)
