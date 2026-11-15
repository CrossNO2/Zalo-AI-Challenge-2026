import sys
import openpyxl
import pandas as pd
import re

sys.stdout.reconfigure(encoding="utf-8")

print("=== DEV_012 DEEP AUDIT ===")

# 1. DanhSachTho
df_tho = pd.read_excel("public_test/public_test/data/dev_012/DanhSachTho.xlsx")
print("DanhSachTho:\n", df_tho)

# 2. Inspect SoSuaXe sheets
wb = openpyxl.load_workbook("public_test/public_test/data/dev_012/SoSuaXe.xlsx", read_only=True)
sheets = wb.sheetnames
print(f"\nSoSuaXe sheets ({len(sheets)}): {sheets}")

sample_sheet = pd.read_excel("public_test/public_test/data/dev_012/SoSuaXe.xlsx", sheet_name="T7-2025", header=1)
print("\nSample T7-2025 columns:", list(sample_sheet.columns))
print("Sample T7-2025 head 5:\n", sample_sheet.head(5))

# Check Thợ values across sheets
all_thos = set()
warranty_notes = set()
tiens = []

for s in sheets:
    df = pd.read_excel("public_test/public_test/data/dev_012/SoSuaXe.xlsx", sheet_name=s, header=1)
    if 'Thợ' in df.columns:
        all_thos.update(df['Thợ'].dropna().unique())
    if 'Ghi chú' in df.columns:
        for val in df['Ghi chú'].dropna().unique():
            if 'bảo hành' in str(val).lower():
                warranty_notes.add(str(val))
    if 'Tiền' in df.columns:
        tiens.extend(df['Tiền'].dropna().head(10).tolist())

print("\nDistinct Thợ names in SoSuaXe:", all_thos)
print("Warranty notes sample:", list(warranty_notes)[:5])
print("Sample Tiền values:", tiens[:10])

