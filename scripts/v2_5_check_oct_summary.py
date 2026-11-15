import sys
import pandas as pd
import re

sys.stdout.reconfigure(encoding="utf-8")

def parse_money(val):
    if pd.isna(val): return 0.0
    s = str(val).strip().lower().replace("đ", "").strip()
    if 'tr' in s:
        m = re.match(r"^(\d+(?:[.,]\d+)?)\s*tr\s*(\d+)?$", s)
        if m:
            tr = float(m.group(1).replace(",", "."))
            rest = float(m.group(2)) if m.group(2) else 0.0
            return tr * 1000000.0 + rest * 1000.0
    if 'k' in s:
        return float(s.replace("k", "").strip().replace(",", ".")) * 1000.0
    s = s.replace(".", "").replace(",", "").replace(" ", "").strip()
    try: return float(s)
    except: return 0.0

df_d7 = pd.read_csv("public_test/public_test/data/dev_007/chi_tiet_hoa_don.csv", low_memory=False)
sum_rows = df_d7[df_d7['Mã bill'].isna() | (df_d7['Mã bill'].astype(str).str.strip() == "")].copy()
sum_rows['clean_money'] = sum_rows['Thành tiền'].apply(parse_money)

# Oct rows in sum_rows:
# Let's see rows around row index of Oct 2025 in df_d7
oct_rows = df_d7[df_d7['Ngày giao dịch'].astype(str).str.endswith("/10/2025")]
first_idx = oct_rows.index.min()
last_idx = oct_rows.index.max()
print("Oct 2025 row range in df_d7:", first_idx, "to", last_idx)
oct_sum_rows = sum_rows[(sum_rows.index >= first_idx) & (sum_rows.index <= last_idx)]
print("Oct 2025 summary rows sum:", oct_sum_rows['clean_money'].sum())

