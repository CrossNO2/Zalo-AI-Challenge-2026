import os
import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

df_t3 = pd.read_excel("data/public_test/data/dev_004/SoBanHang.xlsx", sheet_name="T03-2025")
print("T03-2025 columns:", list(df_t3.columns))
print(df_t3.head(5))

# Check for cancellations
text_dump = df_t3.astype(str)
for col in text_dump.columns:
    matches = text_dump[text_dump[col].str.lower().str.contains("hủy|huy")]
    if len(matches) > 0:
        print(f"Col {col} has {len(matches)} cancel matches!")
        print("Sample:", matches[[col, 'Đơn']].head(3))
