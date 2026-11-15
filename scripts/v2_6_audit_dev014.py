import sys
import openpyxl
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

print("=== DEV_014 DEEP AUDIT ===")

# 1. SoBanHang.xlsx - Sheet Ghi tắt
df_gt = pd.read_excel("public_test/public_test/data/dev_014/SoBanHang.xlsx", sheet_name="Ghi tắt")
print("Ghi tắt head 5:\n", df_gt.head(5))
print("Ghi tắt types:", df_gt['Loại'].value_counts())

# 2. SoBanHang.xlsx - Sample monthly sheet
df_bh = pd.read_excel("public_test/public_test/data/dev_014/SoBanHang.xlsx", sheet_name="T7-2025", header=1)
print("\nSoBanHang T7-2025 columns:", list(df_bh.columns))
print("SoBanHang T7-2025 head 5:\n", df_bh.head(5))

# 3. ThuMayCu.xlsx
df_tmc = pd.read_excel("public_test/public_test/data/dev_014/ThuMayCu.xlsx")
print("\nThuMayCu columns:", list(df_tmc.columns))
print("ThuMayCu head 3:\n", df_tmc.head(3))

# 4. SoNo.xlsx sheets
wb_no = openpyxl.load_workbook("public_test/public_test/data/dev_014/SoNo.xlsx", read_only=True)
for sname in wb_no.sheetnames:
    df_s = pd.read_excel("public_test/public_test/data/dev_014/SoNo.xlsx", sheet_name=sname)
    print(f"\nSoNo sheet '{sname}' columns: {list(df_s.columns)}")
    print(f"Sample row:\n", df_s.head(1))
wb_no.close()

