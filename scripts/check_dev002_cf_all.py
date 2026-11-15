import os
import sys
import pandas as pd
import re

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

p_feb25 = "data/public_test/data/dev_002/BanHang_T2_2025.xlsx"
df_f = pd.read_excel(p_feb25, header=3)

def get_num(v):
    m = re.search(r"(\d+)", str(v))
    return int(m.group(1)) if m else 0

df_f['qty_clean'] = df_f['Số lượng sản phẩm'].apply(get_num)

cf_all = df_f[df_f['Tên sản phẩm'].astype(str).str.contains(r"(?i)cà phê sữa")]
print("All Cà phê sữa products in T2-2025:")
for prod, grp in cf_all.groupby('Tên sản phẩm'):
    print(f"  {prod}: rows={len(grp)}, sum_comp={grp[grp['Trạng thái đơn hàng']=='Đã hoàn thành']['qty_clean'].sum()}, sum_all={grp['qty_clean'].sum()}")
