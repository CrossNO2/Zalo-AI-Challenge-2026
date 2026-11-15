import os
import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
ROOT_DIR = r"D:\Github\Zalo AI Challenge"

d2_file = os.path.join(ROOT_DIR, "public_test", "public_test", "data", "dev_002", "BanHang_T1_2025.xlsx")
df_d2 = pd.read_excel(d2_file, header=2) # try header=2
print("dev_002 header=2 columns:", df_d2.columns.tolist())
print(df_d2.head(3))

# Check items
item_col = [c for c in df_d2.columns if "món" in str(c).lower() or "tên" in str(c).lower() or "hàng" in str(c).lower()]
if item_col:
    items = df_d2[item_col[0]].dropna().unique()
    print("\nUnique items in dev_002 T1/2025:", len(items))
    print("Latte variants:", [x for x in items if "latte" in str(x).lower()])
    print("Sample items:", items[:10])

# Check dev_004 pipes
d4_cat = os.path.join(ROOT_DIR, "public_test", "public_test", "data", "dev_004", "DanhMuc.xlsx")
df_d4 = pd.read_excel(d4_cat)
print("\ndev_004 DanhMuc sample:\n", df_d4.head(10))
