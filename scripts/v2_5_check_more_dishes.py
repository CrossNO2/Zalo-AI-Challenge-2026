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

# Trứng chiên thịt bằm Jul 2025:
tc = comp[(comp['dt'].dt.year == 2025) & (comp['dt'].dt.month == 7) & (comp['norm_item'] == 'Trứng chiên thịt bằm')]
print("Trứng chiên: sum clean_money =", int(round(tc['clean_money'].sum())), "sum price * qty =", int(round((tc['clean_price'] * tc['Sluong']).sum())))

# Bia Sài Gòn Special lon Aug 2025:
bia = comp[(comp['dt'].dt.year == 2025) & (comp['dt'].dt.month == 8) & (comp['norm_item'] == 'Bia Sài Gòn Special lon')]
print("Bia SG: sum clean_money =", int(round(bia['clean_money'].sum())), "sum price * qty =", int(round((bia['clean_price'] * bia['Sluong']).sum())))

# Group gỏi Dec 2025:
goi = comp[(comp['dt'].dt.year == 2025) & (comp['dt'].dt.month == 12) & (comp['Phân loại'].astype(str).str.strip().str.lower() == 'gỏi')]
print("Gỏi: sum clean_money =", int(round(goi['clean_money'].sum())), "sum price * qty =", int(round((goi['clean_price'] * goi['Sluong']).sum())))

