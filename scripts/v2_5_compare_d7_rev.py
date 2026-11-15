import sys
import pandas as pd
import re

sys.stdout.reconfigure(encoding="utf-8")

def parse_money(val):
    if pd.isna(val): return 0.0
    s = str(val).strip().lower().replace("đ", "").strip()
    if 'k' in s:
        return float(s.replace("k", "").strip().replace(",", ".")) * 1000.0
    s = s.replace(".", "").replace(",", "").replace(" ", "").strip()
    try: return float(s)
    except: return 0.0

df_d7 = pd.read_csv("public_test/public_test/data/dev_007/chi_tiet_hoa_don.csv", low_memory=False)
clean = df_d7[df_d7['Mã bill'].notna() & df_d7['Mã bill'].astype(str).str.startswith("ORD")].copy()
clean['clean_money'] = clean['Thành tiền'].apply(parse_money)
clean['dt'] = pd.to_datetime(clean['Ngày giao dịch'], format="%d/%m/%Y", errors='coerce')
clean['clean_khach_tra'] = clean['Khách trả'].apply(parse_money)
comp = clean[clean['Tiến độ'] == 'Xong']

# Compare for Oct 2025
oct25 = comp[(comp['dt'].dt.year == 2025) & (comp['dt'].dt.month == 10)]
sum_items = oct25['clean_money'].sum()
sum_orders = oct25.drop_duplicates(subset=['Mã bill'])['clean_khach_tra'].sum()
print(f"dev_007 Oct 2025: item sum = {sum_items:,.0f}, order sum = {sum_orders:,.0f}, diff = {sum_items - sum_orders:,.0f}")

