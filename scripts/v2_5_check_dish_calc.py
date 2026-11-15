import sys
import pandas as pd
import re

sys.stdout.reconfigure(encoding="utf-8")

def parse_money(val):
    if pd.isna(val): return 0.0
    s = str(val).strip().lower().replace("đ", "").strip()
    if 'k' in s: return float(s.replace("k", "").strip().replace(",", ".")) * 1000.0
    s = s.replace(".", "").replace(",", "").replace(" ", "").strip()
    try: return float(s)
    except: return 0.0

df_d7 = pd.read_csv("public_test/public_test/data/dev_007/chi_tiet_hoa_don.csv", low_memory=False)
clean = df_d7[df_d7['Mã bill'].notna() & df_d7['Mã bill'].astype(str).str.startswith("ORD")].copy()
clean['clean_money'] = clean['Thành tiền'].apply(parse_money)
clean['clean_price'] = clean['Đơn giá (đ)'].apply(parse_money)
clean['dt'] = pd.to_datetime(clean['Ngày giao dịch'], format="%d/%m/%Y", errors='coerce')
clean['norm_item'] = clean['Mặt hàng'].astype(str).apply(lambda x: re.sub(r'\s+', ' ', x).strip())
comp = clean[clean['Tiến độ'] == 'Xong']

# Check Sụn gà rang muối Aug 2026:
sg = comp[(comp['dt'].dt.year == 2026) & (comp['dt'].dt.month == 8) & (comp['norm_item'] == 'Sụn gà rang muối')]
print("Sụn gà rows count:", len(sg))
print("Sụn gà sum clean_money:", int(round(sg['clean_money'].sum())))
print("Sụn gà sum price * qty:", int(round((sg['clean_price'] * sg['Sluong']).sum())))
print("Sụn gà sample:\n", sg[['Mặt hàng', 'Sluong', 'Đơn giá (đ)', 'Tiền giảm', 'Thành tiền', 'clean_money']].head(5))

