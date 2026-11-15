import sys
import time
import pandas as pd
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

start = time.time()
test_file = REPO_ROOT / "public_test" / "public_test" / "data" / "dev_001" / "So_chi_tiet_ban_hang.xlsx"
print(f"Reading {test_file.name} ({test_file.stat().st_size} bytes)...")
excel_file = pd.ExcelFile(test_file)
print(f"Sheets: {excel_file.sheet_names}, took {time.time() - start:.2f}s")
df = pd.read_excel(excel_file, sheet_name=excel_file.sheet_names[0])
print(f"Rows: {len(df)}, Cols: {len(df.columns)}, took {time.time() - start:.2f}s")
print("Columns:", list(df.columns)[:5])
