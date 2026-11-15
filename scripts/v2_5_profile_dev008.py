import sys
import pandas as pd
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
DATA_DIR = Path(r"D:\Github\Zalo AI Challenge\public_test\public_test\data\dev_008")

print("=== DEV_008 FILE PROFILING ===")

# 1. DanhMucHang.xlsx
print("\n--- 1. DanhMucHang.xlsx ---")
df_dm = pd.read_excel(DATA_DIR / "DanhMucHang.xlsx")
print(f"Rows: {len(df_dm)}, Cols: {len(df_dm.columns)}")
print("Columns:", list(df_dm.columns))
print("Sample row:\n", df_dm.head(1).to_dict(orient="records"))

# 2. ChiTietNhapHang.xlsx
print("\n--- 2. ChiTietNhapHang.xlsx ---")
df_nh = pd.read_excel(DATA_DIR / "ChiTietNhapHang.xlsx")
print(f"Rows: {len(df_nh)}, Cols: {len(df_nh.columns)}")
print("Columns:", list(df_nh.columns))
print("Sample row:\n", df_nh.head(1).to_dict(orient="records"))

# 3. ChiTietHoaDon_1.xlsx
print("\n--- 3. ChiTietHoaDon_1.xlsx ---")
xl1 = pd.ExcelFile(DATA_DIR / "ChiTietHoaDon_1.xlsx")
print("Sheet names:", xl1.sheet_names)
df_h1 = xl1.parse(xl1.sheet_names[0])
print(f"Rows: {len(df_h1)}, Cols: {len(df_h1.columns)}")
print("Columns:", list(df_h1.columns))
print("Sample row:\n", df_h1.head(1).to_dict(orient="records"))

# 4. ChiTietHoaDon_2.xlsx
print("\n--- 4. ChiTietHoaDon_2.xlsx ---")
xl2 = pd.ExcelFile(DATA_DIR / "ChiTietHoaDon_2.xlsx")
print("Sheet names:", xl2.sheet_names)
df_h2 = xl2.parse(xl2.sheet_names[0])
print(f"Rows: {len(df_h2)}, Cols: {len(df_h2.columns)}")
print("Columns:", list(df_h2.columns))
print("Sample row:\n", df_h2.head(1).to_dict(orient="records"))
