import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
df_t1 = pd.read_excel("public_test/public_test/data/dev_014/SoBanHang.xlsx", sheet_name="T1-2026", header=1)
df_gt = pd.read_excel("public_test/public_test/data/dev_014/SoBanHang.xlsx", sheet_name="Ghi tắt")

# Map abbreviations
gt_map = dict(zip(df_gt['Ghi tắt'], df_gt['Tên hàng']))

df_t1['full_name'] = df_t1['Hàng'].map(gt_map).fillna(df_t1['Hàng'])
rn14 = df_t1[df_t1['full_name'].astype(str).str.contains("Redmi Note 14")]
print("Redmi Note 14 sales lines in T1-2026:\n", rn14[['Ngày', 'Khách', 'Hàng', 'full_name', 'SL']])
print("Total SL Redmi Note 14 in T1-2026:", rn14['SL'].sum())

# Ốp silicon IP:
op = df_t1[df_t1['full_name'].astype(str).str.contains("Ốp lưng silicon iPhone")]
print("\nỐp lưng silicon iPhone sales lines in T1-2026:\n", op[['Ngày', 'Khách', 'Hàng', 'full_name', 'SL']])
print("Total SL Ốp silicon in T1-2026:", op['SL'].sum())

