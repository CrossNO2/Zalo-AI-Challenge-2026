import sys
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")

p_sb = "public_test/public_test/data/dev_014/SoBanHang.xlsx"
df_t1 = pd.read_excel(p_sb, sheet_name="T1-2026", header=1)
ret_rows = df_t1[df_t1['Ghi chú'].astype(str).str.lower().str.contains("khách trả lại")]
print("Returned rows in T1-2026:")
print(ret_rows[['Ngày', 'STT', 'Khách', 'Hàng', 'SL', 'Giá', 'Thành tiền', 'Bớt', 'Khách trả', 'Ghi chú']])
