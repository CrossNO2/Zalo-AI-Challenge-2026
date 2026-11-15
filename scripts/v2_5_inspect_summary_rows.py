import sys
import pandas as pd
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

# 1. dev_007 summary rows
df_d7 = pd.read_csv("public_test/public_test/data/dev_007/chi_tiet_hoa_don.csv", low_memory=False)
mask_d7_summary = df_d7['Mã bill'].isna() | (df_d7['Mã bill'].astype(str).str.strip() == "")
sum_d7 = df_d7[mask_d7_summary]
print("dev_007 summary rows count:", len(sum_d7))

# Non-null columns in dev_007 summary rows:
non_null_cols_d7 = [col for col in sum_d7.columns if sum_d7[col].notna().sum() > 0]
print("dev_007 non-null cols in summary rows:", [(c, sum_d7[c].notna().sum()) for c in non_null_cols_d7])
print("dev_007 sample summary values:")
print(sum_d7[non_null_cols_d7].head(5))

# 2. dev_008 summary rows
df_d8_1 = pd.read_excel("public_test/public_test/data/dev_008/ChiTietHoaDon_1.xlsx")
mask_d8_1_summary = df_d8_1['Bill'].isna() | (df_d8_1['Bill'].astype(str).str.strip() == "") | (~df_d8_1['Bill'].astype(str).str.startswith("ORD"))
sum_d8_1 = df_d8_1[mask_d8_1_summary]
print("\ndev_008 H1 summary rows count:", len(sum_d8_1))
non_null_cols_d8_1 = [col for col in sum_d8_1.columns if sum_d8_1[col].notna().sum() > 0]
print("dev_008 H1 non-null cols in summary rows:", [(c, sum_d8_1[c].notna().sum()) for c in non_null_cols_d8_1])
print(sum_d8_1[non_null_cols_d8_1].head(5))

df_d8_2 = pd.read_excel("public_test/public_test/data/dev_008/ChiTietHoaDon_2.xlsx")
mask_d8_2_summary = df_d8_2['Bill'].isna() | (df_d8_2['Bill'].astype(str).str.strip() == "") | (~df_d8_2['Bill'].astype(str).str.startswith("ORD"))
sum_d8_2 = df_d8_2[mask_d8_2_summary]
print("\ndev_008 H2 summary rows count:", len(sum_d8_2))
non_null_cols_d8_2 = [col for col in sum_d8_2.columns if sum_d8_2[col].notna().sum() > 0]
print("dev_008 H2 non-null cols in summary rows:", [(c, sum_d8_2[c].notna().sum()) for c in non_null_cols_d8_2])
print(sum_d8_2[non_null_cols_d8_2].head(5))

