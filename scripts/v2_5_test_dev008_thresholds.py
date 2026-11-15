import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

df_h1 = pd.read_excel("public_test/public_test/data/dev_008/ChiTietHoaDon_1.xlsx")
clean_h1 = df_h1[df_h1['Bill'].notna() & df_h1['Bill'].astype(str).str.startswith("ORD")].copy()
clean_h1['dt'] = pd.to_datetime(clean_h1['Ngày xuất'], format="%d/%m/%Y", errors='coerce')

df_h2 = pd.read_excel("public_test/public_test/data/dev_008/ChiTietHoaDon_2.xlsx")
clean_h2 = df_h2[df_h2['Bill'].notna() & df_h2['Bill'].astype(str).str.startswith("ORD")].copy()
clean_h2['dt'] = pd.to_datetime(clean_h2['Ngày xuất'], format="%d/%m/%Y", errors='coerce')

completed_statuses = ['đã lấy', 'Thành công', 'đã xong']

# Parse Tong tien
def parse_tong_tien(val):
    if pd.isna(val): return 0.0
    s = str(val).replace("đ", "").replace(".", "").replace(",", "").replace(" ", "").strip()
    try: return float(s)
    except: return 0.0

clean_h1['tong_tien_clean'] = clean_h1['Tong tien'].apply(parse_tong_tien)
clean_h2['tong_tien_clean'] = clean_h2['Tong tien'].apply(parse_tong_tien)

# 1. q_4df64734eb4d: Th1/2025 bao nhieu don co dthu tu 410.000 dong tro lne?
jan25_dist = clean_h1[(clean_h1['dt'].dt.year == 2025) & (clean_h1['dt'].dt.month == 1) & clean_h1['TT đơn'].isin(completed_statuses)].drop_duplicates(subset=['Bill'])
ans_jan25_410k = (jan25_dist['tong_tien_clean'] >= 410000).sum()
print("q_4df64734eb4d (orders >= 410k Jan 2025):", ans_jan25_410k)

# 2. q_ffc8757f6b7d: Th7/2025 dem giup minh so don co dthu tu 1.000.000 dong tro len.
jul25_dist = clean_h1[(clean_h1['dt'].dt.year == 2025) & (clean_h1['dt'].dt.month == 7) & clean_h1['TT đơn'].isin(completed_statuses)].drop_duplicates(subset=['Bill'])
ans_jul25_1m = (jul25_dist['tong_tien_clean'] >= 1000000).sum()
print("q_ffc8757f6b7d (orders >= 1M Jul 2025):", ans_jul25_1m)

# 3. q_0e72ff8aa98e: 05/2026 có bao nhiêu đơn doanh thu từ 1.100.000 đồng trở lên vậy?
may26_dist = clean_h2[(clean_h2['dt'].dt.year == 2026) & (clean_h2['dt'].dt.month == 5) & clean_h2['TT đơn'].isin(completed_statuses)].drop_duplicates(subset=['Bill'])
ans_may26_1m1 = (may26_dist['tong_tien_clean'] >= 1100000).sum()
print("q_0e72ff8aa98e (orders >= 1.1M May 2026):", ans_may26_1m1)

# Check by item sum per order just to compare:
# order_thanh_tien = clean_h1[(clean_h1['dt'].dt.year == 2025) & (clean_h1['dt'].dt.month == 1) & clean_h1['TT đơn'].isin(completed_statuses)].groupby('Bill')['Thành tiền'].sum()
# print("Item sum based count:", (order_thanh_tien >= 410000).sum())

