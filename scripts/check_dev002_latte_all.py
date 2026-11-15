import os
import sys
import pandas as pd
import re

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

p_apr26 = "data/public_test/data/dev_002/BanHang_T4_2026.xlsx"
df_a = pd.read_excel(p_apr26, header=3)

def get_num(v):
    m = re.search(r"(\d+)", str(v))
    return int(m.group(1)) if m else 0

df_a['qty_clean'] = df_a['Số lượng sản phẩm'].apply(get_num)

latte_all = df_a[df_a['Tên sản phẩm'].astype(str).str.contains(r"(?i)latte")]
print("All Latte products in T4-2026:")
for prod, grp in latte_all.groupby('Tên sản phẩm'):
    print(f"  {prod}: rows={len(grp)}, sum_comp={grp[grp['Trạng thái đơn hàng']=='Đã hoàn thành']['qty_clean'].sum()}, sum_all={grp['qty_clean'].sum()}")

print(f"Total across all Latte: sum_comp={latte_all[latte_all['Trạng thái đơn hàng']=='Đã hoàn thành']['qty_clean'].sum()}, sum_all={latte_all['qty_clean'].sum()}")
