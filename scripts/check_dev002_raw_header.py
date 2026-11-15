import os
import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

p_feb25 = "data/public_test/data/dev_002/BanHang_T2_2025.xlsx"
df_f = pd.read_excel(p_feb25, header=None)
print("Top 5 rows of raw BanHang_T2_2025:")
print(df_f.head(5))
