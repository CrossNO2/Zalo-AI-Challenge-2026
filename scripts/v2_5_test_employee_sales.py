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
clean7 = df_d7[df_d7['Mã bill'].notna() & df_d7['Mã bill'].astype(str).str.startswith("ORD")].copy()
clean7['clean_money'] = clean7['Thành tiền'].apply(parse_money)
clean7['dt'] = pd.to_datetime(clean7['Ngày giao dịch'], format="%d/%m/%Y", errors='coerce')
clean7_comp = clean7[clean7['Tiến độ'] == 'Xong']

# q_599716cf226a: NV004 Mar 2026
nv004_mar26 = clean7_comp[(clean7_comp['dt'].dt.year == 2026) & (clean7_comp['dt'].dt.month == 3) & (clean7_comp['Nhân viên bán'] == 'NV004')]
print("q_599716cf226a (dev_007 NV004 Mar 2026):", int(round(nv004_mar26['clean_money'].sum())))

# q_699d8e8772a3: NV001 Feb 2026
nv001_feb26 = clean7_comp[(clean7_comp['dt'].dt.year == 2026) & (clean7_comp['dt'].dt.month == 2) & (clean7_comp['Nhân viên bán'] == 'NV001')]
print("q_699d8e8772a3 (dev_007 NV001 Feb 2026):", int(round(nv001_feb26['clean_money'].sum())))

# q_99fba89f30fa: NV005 Jun 2026
nv005_jun26 = clean7_comp[(clean7_comp['dt'].dt.year == 2026) & (clean7_comp['dt'].dt.month == 6) & (clean7_comp['Nhân viên bán'] == 'NV005')]
print("q_99fba89f30fa (dev_007 NV005 Jun 2026):", int(round(nv005_jun26['clean_money'].sum())))

# dev_008
df_h1 = pd.read_excel("public_test/public_test/data/dev_008/ChiTietHoaDon_1.xlsx")
clean8_1 = df_h1[df_h1['Bill'].notna() & df_h1['Bill'].astype(str).str.startswith("ORD")].copy()
clean8_1['dt'] = pd.to_datetime(clean8_1['Ngày xuất'], format="%d/%m/%Y", errors='coerce')
completed_statuses = ['đã lấy', 'Thành công', 'đã xong']
clean8_1_comp = clean8_1[clean8_1['TT đơn'].isin(completed_statuses)]

# q_beed6d8924db: NV002 Aug 2025
nv002_aug25 = clean8_1_comp[(clean8_1_comp['dt'].dt.year == 2025) & (clean8_1_comp['dt'].dt.month == 8) & (clean8_1_comp['Nhân viên bán'] == 'NV002')]
print("q_beed6d8924db (dev_008 NV002 Aug 2025):", int(nv002_aug25['Thành tiền'].sum()))

# dev_008 H2
df_h2 = pd.read_excel("public_test/public_test/data/dev_008/ChiTietHoaDon_2.xlsx")
clean8_2 = df_h2[df_h2['Bill'].notna() & df_h2['Bill'].astype(str).str.startswith("ORD")].copy()
clean8_2['dt'] = pd.to_datetime(clean8_2['Ngày xuất'], format="%d/%m/%Y", errors='coerce')
clean8_2_comp = clean8_2[clean8_2['TT đơn'].isin(completed_statuses)]

# q_a6e86ecce3f6: NV005 May 2026
nv005_may26 = clean8_2_comp[(clean8_2_comp['dt'].dt.year == 2026) & (clean8_2_comp['dt'].dt.month == 5) & (clean8_2_comp['Nhân viên bán'] == 'NV005')]
print("q_a6e86ecce3f6 (dev_008 NV005 May 2026):", int(nv005_may26['Thành tiền'].sum()))

