import sys, openpyxl

wb = openpyxl.load_workbook("public_test/public_test/data/dev_001/So_chi_tiet_ban_hang.xlsx", data_only=True, read_only=True)
ws = wb.active
for i, row in enumerate(ws.iter_rows(values_only=True)):
    if i > 4 and row[0]:
        parts = str(row[0]).split("/")
        if len(parts) == 3:
            p0, p1, p2 = int(parts[0]), int(parts[1]), int(parts[2])
            if p0 > 12 or p1 > 12:
                print(f"Row {i}: {row[0]} -> p0={p0}, p1={p1}")
                break
