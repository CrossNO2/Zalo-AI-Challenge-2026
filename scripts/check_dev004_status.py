import os
import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

df_t3 = pd.read_excel("data/public_test/data/dev_004/SoBanHang.xlsx", sheet_name="T03-2025", header=1)
print("Unique 'Trạng thái xử lý':")
print(df_t3['Trạng thái xử lý'].value_counts())

cancelled_orders = df_t3[df_t3['Trạng thái xử lý'].astype(str).str.lower().str.contains("hủy|huy")]
print("Cancelled unique Ma don count:", cancelled_orders['Ma don'].nunique())
