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
        s = s.replace("k", "").strip().replace(",", ".")
        try: return float(s) * 1000.0
        except: return 0.0
    s = s.replace(".", "").replace(",", "").replace(" ", "").strip()
    try: return float(s)
    except: return 0.0

df_d7 = pd.read_csv("public_test/public_test/data/dev_007/chi_tiet_hoa_don.csv", low_memory=False)

# Track 1: from clean transactions
clean = df_d7[df_d7['Mã bill'].notna() & df_d7['Mã bill'].astype(str).str.startswith("ORD")].copy()
clean['clean_money'] = clean['Thành tiền'].apply(parse_money)
clean['dt'] = pd.to_datetime(clean['Ngày giao dịch'], format="%d/%m/%Y", errors='coerce')
clean_comp = clean[clean['Tiến độ'] == 'Xong']

# Jul 2026 daily totals
jul26 = clean_comp[(clean_comp['dt'].dt.year == 2026) & (clean_comp['dt'].dt.month == 7)]
daily_jul26 = jul26.groupby('dt')['clean_money'].sum()
max_day_jul26 = daily_jul26.idxmax().strftime("%Y-%m-%d")
print("q_99e67ed05dd8 Track 1 (from tx items): max day Jul 2026 =", max_day_jul26, "revenue =", daily_jul26.max())

# Jan 2026 daily totals
jan26 = clean_comp[(clean_comp['dt'].dt.year == 2026) & (clean_comp['dt'].dt.month == 1)]
daily_jan26 = jan26.groupby('dt')['clean_money'].sum()
max_day_jan26 = daily_jan26.idxmax().strftime("%Y-%m-%d")
print("q_e6ccb4744594 Track 1 (from tx items): max day Jan 2026 =", max_day_jan26, "revenue =", daily_jan26.max())

# Track 2: from summary rows
sum_rows = df_d7[df_d7['Mã bill'].isna() | (df_d7['Mã bill'].astype(str).str.strip() == "")].copy()
sum_rows['clean_money'] = sum_rows['Thành tiền'].apply(parse_money)
sum_rows['date_str'] = sum_rows['Họ tên khách'].apply(lambda x: re.search(r"(\d{2}/\d{2})", str(x)).group(1) if re.search(r"(\d{2}/\d{2})", str(x)) else None)

# In 2026? Wait, summary rows don't have year, but rows in file are sequential!
print("\nTop 3 days in Jul 2026 by tx:\n", daily_jul26.sort_values(ascending=False).head(3))
print("\nTop 3 days in Jan 2026 by tx:\n", daily_jan26.sort_values(ascending=False).head(3))

