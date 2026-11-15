import pandas as pd
import sys
sys.stdout.reconfigure(encoding="utf-8")

df_item = pd.read_csv("public_test/public_test/data/dev_010/chi_tiet_don.csv")
print(df_item[df_item["Mã bill"] == "ORD000001"])
print("Sum of Cộng for ORD000001:", df_item[df_item["Mã bill"] == "ORD000001"]["Cộng"].sum())
