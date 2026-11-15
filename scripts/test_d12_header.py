import openpyxl
import sys
sys.stdout.reconfigure(encoding="utf-8")

wb = openpyxl.load_workbook("public_test/public_test/data/dev_012/SoSuaXe.xlsx", read_only=True)
ws = wb['T7-2025']
for row in list(ws.iter_rows(values_only=True))[:5]:
    print(row)
