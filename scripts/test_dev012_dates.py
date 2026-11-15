import os
import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

excel_path = 'data/public_test/data/dev_012/SoSuaXe.xlsx'

# Check T10-2025
df_oct = pd.read_excel(excel_path, sheet_name='T10-2025')
header = df_oct.iloc[0]
df_oct = df_oct.iloc[1:].copy()
df_oct.columns = header
print("T10-2025 columns:", list(df_oct.columns))

# Inspect dates in T10-2025
print("Unique raw dates in T10-2025 sample:", df_oct['Ngày'].unique()[:15])

# Find rows corresponding to 4/10 and 17/10
rows_oct4 = df_oct[df_oct['Ngày'].astype(str).str.contains('4.*10|04/10', regex=True, na=False)]
print("\nRows matching 4/10/2025:")
print(rows_oct4[['Ngày', 'Xe', 'Tiền']])
# Clean Tiền
def clean_m(v):
    if pd.isna(v): return 0
    s = str(v).replace('đ', '').replace('.', '').replace(',', '').strip()
    try: return int(s)
    except: return 0

rows_oct4['tien_num'] = rows_oct4['Tiền'].apply(clean_m)
print(f"Sum for 4/10/2025: {rows_oct4['tien_num'].sum():,}")

rows_oct17 = df_oct[df_oct['Ngày'].astype(str).str.contains('17.*10|17/10', regex=True, na=False)]
print("\nRows matching 17/10/2025:")
print(rows_oct17[['Ngày', 'Xe', 'Tiền']])
rows_oct17['tien_num'] = rows_oct17['Tiền'].apply(clean_m)
print(f"Sum for 17/10/2025: {rows_oct17['tien_num'].sum():,}")

# Check T11-2025 for 5/11/2025
df_nov = pd.read_excel(excel_path, sheet_name='T11-2025')
df_nov.columns = df_nov.iloc[0]
df_nov = df_nov.iloc[1:].copy()
rows_nov5 = df_nov[df_nov['Ngày'].astype(str).str.contains('5.*11|05/11', regex=True, na=False)]
rows_nov5['tien_num'] = rows_nov5['Tiền'].apply(clean_m)
print(f"\nSum for 5/11/2025: {rows_nov5['tien_num'].sum():,}")
