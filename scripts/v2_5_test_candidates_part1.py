import sys
import pandas as pd
import json
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")

print("=== TESTING SPECIFIC WP3 CANDIDATES ===")

# --- 1. dev_007 Inventory Valuation (q_77085d36e011) ---
# "Cuối ngày 19/09/2026, hàng còn dư trong kho tính theo giá vốn đáng bao nhiêu tiền?"
df_dm7 = pd.read_csv("public_test/public_test/data/dev_007/danh_muc_hang.csv")
def clean_money(val):
    if pd.isna(val): return 0
    return float(str(val).replace(".", "").replace(",", "").replace("đ", "").replace(" ", "").strip())

df_dm7['gia_von_clean'] = df_dm7['Giá vốn'].apply(clean_money)
df_dm7['ton_cuoi_clean'] = pd.to_numeric(df_dm7['Tồn cuối'], errors='coerce').fillna(0)
val_inv_d7 = (df_dm7['gia_von_clean'] * df_dm7['ton_cuoi_clean']).sum()
print(f"q_77085d36e011 (dev_007 Inventory Val): {val_inv_d7:,.0f} -> int: {int(round(val_inv_d7))}")

# --- 2. dev_008 Inventory Valuation (q_78b932b4a560) ---
# "Hết ngày 22/07/2026, hàng còn dư trong kho của quán tính theo giá vốn là bao nhiêu tiền?"
df_dm8 = pd.read_excel("public_test/public_test/data/dev_008/DanhMucHang.xlsx")
df_dm8['gia_von_clean'] = df_dm8['Giá vốn'].apply(clean_money)
df_dm8['ton_thuc_clean'] = pd.to_numeric(df_dm8['Tồn thực'], errors='coerce').fillna(0)
val_inv_d8 = (df_dm8['gia_von_clean'] * df_dm8['ton_thuc_clean']).sum()
print(f"q_78b932b4a560 (dev_008 Inventory Val): {val_inv_d8:,.0f} -> int: {int(round(val_inv_d8))}")

# --- 3. dev_007 Stock receipts: q_859861209455 ---
# "Tháng 8/2026 quán cất hàng hết bao nhiêu tiền?"
df_nh7 = pd.read_csv("public_test/public_test/data/dev_007/chi_tiet_nhap_hang.csv")
# Parse Ngày nhập: DD/MM/YYYY
df_nh7['dt'] = pd.to_datetime(df_nh7['Ngày nhập'], format="%d/%m/%Y", errors='coerce')
nh7_aug26 = df_nh7[(df_nh7['dt'].dt.year == 2026) & (df_nh7['dt'].dt.month == 8)]
# Each receipt header has 'Tổng tiền phiếu' repeated across rows, OR sum of line item 'Thành tiền'
def parse_thanh_tien_d7(val):
    if pd.isna(val): return 0
    s = str(val).lower().replace("đ", "").replace(" ", "").strip()
    if 'tr' in s:
        parts = s.split('tr')
        tr = float(parts[0].replace(",", "."))
        rest = float(parts[1]) if len(parts) > 1 and parts[1] else 0
        return tr * 1000000 + rest * 1000
    if 'k' in s:
        return float(s.replace('k', '').replace(",", ".")) * 1000
    s = s.replace(".", "").replace(",", "")
    return float(s)

# Distinct receipts sum vs line items sum
nh7_distinct = nh7_aug26.drop_duplicates(subset=['Mã phiếu nhập'])
sum_pn7 = nh7_distinct['Tổng tiền phiếu'].apply(parse_thanh_tien_d7).sum()
sum_lines7 = nh7_aug26['Thành tiền'].apply(parse_thanh_tien_d7).sum()
print(f"q_859861209455 (dev_007 Aug 2026 receipts): distinct phiếu={sum_pn7:,.0f}, line items={sum_lines7:,.0f}")

# --- 4. dev_008 Stock receipts: q_0ef1608808dd (March 2026), q_129b29f14e89 (June 2025) ---
df_nh8 = pd.read_excel("public_test/public_test/data/dev_008/ChiTietNhapHang.xlsx")
df_nh8['dt'] = pd.to_datetime(df_nh8['Ngày nhập'], format="%d/%m/%Y", errors='coerce')

nh8_mar26 = df_nh8[(df_nh8['dt'].dt.year == 2026) & (df_nh8['dt'].dt.month == 3)]
nh8_mar26_dist = nh8_mar26.drop_duplicates(subset=['Mã phiếu nhập'])
sum_pn8_mar26 = nh8_mar26_dist['Tổng tiền phiếu'].apply(parse_thanh_tien_d7).sum()
sum_lines8_mar26 = nh8_mar26['Thành tiền'].apply(parse_thanh_tien_d7).sum()
print(f"q_0ef1608808dd (dev_008 Mar 2026 receipts): distinct phiếu={sum_pn8_mar26:,.0f}, line items={sum_lines8_mar26:,.0f}")

nh8_jun25 = df_nh8[(df_nh8['dt'].dt.year == 2025) & (df_nh8['dt'].dt.month == 6)]
nh8_jun25_dist = nh8_jun25.drop_duplicates(subset=['Mã phiếu nhập'])
sum_pn8_jun25 = nh8_jun25_dist['Tổng tiền phiếu'].apply(parse_thanh_tien_d7).sum()
sum_lines8_jun25 = nh8_jun25['Thành tiền'].apply(parse_thanh_tien_d7).sum()
print(f"q_129b29f14e89 (dev_008 Jun 2025 receipts): distinct phiếu={sum_pn8_jun25:,.0f}, line items={sum_lines8_jun25:,.0f}")

