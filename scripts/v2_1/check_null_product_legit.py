import sys, openpyxl
sys.stdout.reconfigure(encoding="utf-8")

wb = openpyxl.load_workbook("public_test/public_test/data/dev_001/So_chi_tiet_ban_hang.xlsx", data_only=True, read_only=True)
ws = wb.active

null_product_legit = []
for i, row in enumerate(ws.iter_rows(values_only=True), start=1):
    if i <= 4:
        continue
    th = row[2]
    kh = str(row[9]) if row[9] else ""
    if (th is None or str(th).strip() == "") and not ("cộng ngày" in kh.lower() or "tổng" in kh.lower()):
        null_product_legit.append((i, row))

print(f"Rows with null product that are NOT summary: {len(null_product_legit)}")
if null_product_legit:
    print("Sample:", null_product_legit[:3])
