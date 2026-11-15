import pandas as pd
import sys

sys.stdout.reconfigure(encoding="utf-8")

df_ord = pd.read_csv("public_test/public_test/data/dev_010/don_hang.csv")
df_item = pd.read_csv("public_test/public_test/data/dev_010/chi_tiet_don.csv")

print("Checking dev_010 don_hang vs chi_tiet_don:")
print("don_hang rows:", len(df_ord))
print("chi_tiet_don rows:", len(df_item))

# Clean don_hang
df_ord_comp = df_ord[df_ord["Xử lý"] == "completed"].copy()
print("completed orders:", len(df_ord_comp))

# Let's check sample orders where Tiền giảm > 0 or Phí vận chuyển > 0
discounted = df_ord_comp[(df_ord_comp["Tiền giảm"] > 0) | (df_ord_comp["Phí vận chuyển"] > 0)]
print("Orders with discount or shipping fee:", len(discounted))
print(discounted.head(5)[["Số CT", "Date", "Thành tiền", "Tiền giảm", "Phí vận chuyển"]])
