import os
import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

p_feb25 = "data/public_test/data/dev_002/BanHang_T2_2025.xlsx"
df_f = pd.read_excel(p_feb25, header=3)
sub_cf = df_f[df_f['Tên sản phẩm'] == 'Cà phê sữa (M)'].copy()
sub_cf['num_qty'] = pd.to_numeric(sub_cf['Số lượng sản phẩm'], errors='coerce')

print("Non-numeric rows:")
print(sub_cf[sub_cf['num_qty'].isna()][['Mã đơn hàng', 'Tên sản phẩm', 'Số lượng sản phẩm']])

comp = sub_cf[sub_cf['Trạng thái đơn hàng'] == 'Đã hoàn thành']
print("Sum completed:", comp['num_qty'].sum())
print("Sum all:", sub_cf['num_qty'].sum())
