import sys
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")

p_sb = "public_test/public_test/data/dev_014/SoBanHang.xlsx"
df_t12 = pd.read_excel(p_sb, sheet_name="T12-2025", header=1)
ret_rows = df_t12[df_t12['Ghi chú'].astype(str).str.lower().str.contains("khách trả lại")]
print("Returned rows in T12-2025:")
print(ret_rows[['Ngày', 'STT', 'Khách', 'Hàng', 'SL', 'Giá', 'Thành tiền', 'Bớt', 'Khách trả', 'Ghi chú']])
