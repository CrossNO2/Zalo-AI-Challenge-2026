import sys, openpyxl

wb = openpyxl.load_workbook("public_test/public_test/data/dev_001/So_chi_tiet_ban_hang.xlsx", data_only=True, read_only=True)
ws = wb.active
vals = []
for i, row in enumerate(ws.iter_rows(values_only=True)):
    if len(row) > 1 and row[0] == "01/11/2025":
        raw = row[6]
        val = float(str(raw).replace(",", "").strip()) if raw else 0.0
        vals.append(val)

print("Excel 01/11/2025 items:", len(vals))
print("Excel sum:", sum(vals))
print("First 10 vals:", vals[:10])
print("Max val:", max(vals))
