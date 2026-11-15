import os
import sys
import pandas as pd
import re

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

p_apr26 = "data/public_test/data/dev_002/BanHang_T4_2026.xlsx"
df_a = pd.read_excel(p_apr26, header=3)

sub_latte = df_a[df_a['Tên sản phẩm'] == 'Latte (M)'].copy()
print("Total rows of Latte (M):", len(sub_latte))

def get_num(v):
    m = re.search(r"(\d+)", str(v))
    return int(m.group(1)) if m else 0

sub_latte['qty_clean'] = sub_latte['Số lượng sản phẩm'].apply(get_num)
comp = sub_latte[sub_latte['Trạng thái đơn hàng'] == 'Đã hoàn thành']
print("Sum completed:", comp['qty_clean'].sum())
print("Sum all:", sub_latte['qty_clean'].sum())
