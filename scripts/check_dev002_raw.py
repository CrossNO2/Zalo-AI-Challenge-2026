import os
import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

p_feb25 = "data/public_test/data/dev_002/BanHang_T2_2025.xlsx"
df_f = pd.read_excel(p_feb25)
print("BanHang_T2_2025 columns:", list(df_f.columns))
print("Unique status in raw BanHang_T2_2025:", df_f['Trạng thái đơn hàng'].unique())

sub_cf = df_f[df_f['Tên sản phẩm'] == 'Cà phê sữa (M)']
print("Total rows of Cà phê sữa (M):", len(sub_cf))
print("Sum of Số lượng sản phẩm (all):", sub_cf['Số lượng sản phẩm'].sum())
print("Sum of Số lượng sản phẩm (Đã hoàn thành):", sub_cf[sub_cf['Trạng thái đơn hàng'] == 'Đã hoàn thành']['Số lượng sản phẩm'].sum())
