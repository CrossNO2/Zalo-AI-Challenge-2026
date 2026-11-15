import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

print("--- dev_012 SoSuaXe.xlsx (T7-2025) head 5 ---")
df_sx = pd.read_excel("public_test/public_test/data/dev_012/SoSuaXe.xlsx", sheet_name="T7-2025", header=None)
print(df_sx.head(5))

print("\n--- dev_014 SoBanHang.xlsx (T7-2025) head 5 ---")
df_bh = pd.read_excel("public_test/public_test/data/dev_014/SoBanHang.xlsx", sheet_name="T7-2025", header=None)
print(df_bh.head(5))

