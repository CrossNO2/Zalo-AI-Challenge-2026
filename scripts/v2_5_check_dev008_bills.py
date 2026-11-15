import sys
import pandas as pd
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
DATA_DIR = Path(r"D:\Github\Zalo AI Challenge\public_test\public_test\data\dev_008")

df_h1 = pd.read_excel(DATA_DIR / "ChiTietHoaDon_1.xlsx")
df_h2 = pd.read_excel(DATA_DIR / "ChiTietHoaDon_2.xlsx")

print("H1 shape:", df_h1.shape)
print("H2 shape:", df_h2.shape)

# Check Bill patterns
print("H1 Bill nulls:", df_h1['Bill'].isna().sum())
print("H2 Bill nulls:", df_h2['Bill'].isna().sum())

non_ord_h1 = df_h1[~df_h1['Bill'].astype(str).str.startswith('ORD')]
print("H1 non-ORD bills count:", len(non_ord_h1))
if len(non_ord_h1) > 0:
    print("Sample non-ORD H1:\n", non_ord_h1.head(5)[['Bill', 'TT đơn', 'Ngày xuất', 'Thành tiền', 'Tong tien']])

non_ord_h2 = df_h2[~df_h2['Bill'].astype(str).str.startswith('ORD')]
print("H2 non-ORD bills count:", len(non_ord_h2))
if len(non_ord_h2) > 0:
    print("Sample non-ORD H2:\n", non_ord_h2.head(5)[['Bill', 'TT đơn', 'Ngày xuất', 'Thành tiền', 'Tong tien']])

print("H1 TT đơn values:\n", df_h1['TT đơn'].value_counts(dropna=False))
print("H2 TT đơn values:\n", df_h2['TT đơn'].value_counts(dropna=False))

# Date ranges
print("H1 min date:", df_h1['Ngày xuất'].min(), "max date:", df_h1['Ngày xuất'].max())
print("H2 min date:", df_h2['Ngày xuất'].min(), "max date:", df_h2['Ngày xuất'].max())

