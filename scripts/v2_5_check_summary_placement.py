import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
df_h1 = pd.read_excel("public_test/public_test/data/dev_008/ChiTietHoaDon_1.xlsx")

# Look at rows 195 to 205
cols = ['Bill', 'Khách', 'TT đơn', 'Ngày xuất', 'Thành tiền', 'Tong tien', 'Thanh toán bằng']
print(df_h1.iloc[195:205][cols])

# What are the unique dates in rows 0 to 201?
print("Unique dates in rows 0 to 201:", df_h1.iloc[0:202]['Ngày xuất'].unique())
print("Sum of Thành tiền in rows 0 to 201:", df_h1.iloc[0:202]['Thành tiền'].sum())

# What about rows 203 to 517?
print("Unique dates in rows 203 to 517:", df_h1.iloc[203:518]['Ngày xuất'].unique())
print("Sum of Thành tiền in rows 203 to 517:", df_h1.iloc[203:518]['Thành tiền'].sum())
print("Summary row 518 amount:", df_h1.iloc[518]['Thành tiền'])

