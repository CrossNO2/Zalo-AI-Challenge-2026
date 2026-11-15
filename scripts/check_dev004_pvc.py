import os
import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

df_t3_26 = pd.read_excel("data/public_test/data/dev_004/SoBanHang.xlsx", sheet_name="T03-2026", header=1)
pvc = df_t3_26[df_t3_26['Hàng bán'].astype(str).str.contains(r"(?i)Ống PVC Bình Minh D32")]
print("Rows matching PVC D32:", len(pvc))
print(pvc[['Hàng bán', 'SL bán', 'dvt', 'Trạng thái xử lý']])

# Extract digits
import re
def get_num(v):
    m = re.search(r"(\d+)", str(v))
    return int(m.group(1)) if m else 0

pvc['qty_clean'] = pvc['SL bán'].apply(get_num)
comp = pvc[pvc['Trạng thái xử lý'].isin(['Đã hoàn thành', 'Hoàn thành', 'đã xong'])]
print("Sum completed:", comp['qty_clean'].sum())
print("Sum all:", pvc['qty_clean'].sum())
