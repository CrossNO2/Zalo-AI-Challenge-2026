import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
df_dm = pd.read_excel("public_test/public_test/data/dev_008/DanhMucHang.xlsx")
print("Items with 'Đậu':", [x for x in df_dm['Hàng'] if 'Đậu' in str(x) or 'đậu' in str(x)])
print("Items with 'Canh chua':", [x for x in df_dm['Hàng'] if 'Canh chua' in str(x) or 'canh chua' in str(x)])
print("Items with 'Cháo':", [x for x in df_dm['Hàng'] if 'Cháo' in str(x) or 'cháo' in str(x)])

