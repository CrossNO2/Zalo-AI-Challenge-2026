import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
df_d7 = pd.read_csv("public_test/public_test/data/dev_007/chi_tiet_hoa_don.csv", low_memory=False)
clean = df_d7[df_d7['Mã bill'].notna() & df_d7['Mã bill'].astype(str).str.startswith("ORD")]

print("dtypes:")
print(clean[['Thành tiền', 'Đơn giá (đ)', 'Sluong', 'Tiến độ']].dtypes)
print(clean[['Mặt hàng', 'Thành tiền', 'Đơn giá (đ)', 'Sluong', 'Tiến độ']].head(5))

