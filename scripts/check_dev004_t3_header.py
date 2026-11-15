import os
import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

df_t3 = pd.read_excel("data/public_test/data/dev_004/SoBanHang.xlsx", sheet_name="T03-2025", header=0)
print("Row 0:", list(df_t3.iloc[0]))
df_t3.columns = df_t3.iloc[0]
df_t3 = df_t3.iloc[1:].copy()
print("Actual columns:", list(df_t3.columns))

# Find cancellation column
for col in df_t3.columns:
    s = df_t3[col].astype(str)
    if s.str.contains(r"(?i)hủy").any():
        print(f"Col '{col}' contains 'hủy':")
        print(s.value_counts().head(5))
