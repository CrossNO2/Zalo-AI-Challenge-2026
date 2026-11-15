import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
df_h1 = pd.read_excel("public_test/public_test/data/dev_008/ChiTietHoaDon_1.xlsx")
day1 = df_h1.iloc[0:202]

print("TT don counts on day 1:\n", day1['TT đơn'].value_counts(dropna=False))
print("\nOrders on day 1 with TT don not in completed:")
print(day1[~day1['TT đơn'].isin(['đã lấy', 'Thành công', 'đã xong'])][['Bill', 'TT đơn', 'Thành tiền', 'Tong tien', 'Phi ship', 'Giảm giá HĐ']])

# Check discounts across distinct orders:
distinct_orders = day1.drop_duplicates(subset=['Bill'])
print("\nDistinct orders count:", len(distinct_orders))

