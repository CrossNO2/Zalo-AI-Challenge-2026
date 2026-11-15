import os
import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

df_t3 = pd.read_excel("data/public_test/data/dev_004/SoBanHang.xlsx", sheet_name="T03-2025", header=1)
canc = df_t3[df_t3['Trạng thái xử lý'] == 'Huỷ đơn']
print(canc.iloc[:, :6])
print("Distinct order codes:", canc.iloc[:, 3].unique())
print("Count of distinct order codes:", len(canc.iloc[:, 3].unique()))
