import sys
import time
from openpyxl import load_workbook
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

test_file = REPO_ROOT / "public_test" / "public_test" / "data" / "dev_001" / "So_chi_tiet_ban_hang.xlsx"
t0 = time.time()
wb = load_workbook(test_file, read_only=True, data_only=True)
sheet_names = wb.sheetnames
sheet = wb[sheet_names[0]]
rows = 0
for row in sheet.iter_rows(values_only=True):
    rows += 1
wb.close()
print(f"openpyxl read_only: {rows} rows in {time.time() - t0:.2f}s")
