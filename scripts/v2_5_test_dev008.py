import sys
import pandas as pd
import re

sys.stdout.reconfigure(encoding="utf-8")

print("=== TESTING DEV_008 QUERIES ===")

df_h1 = pd.read_excel("public_test/public_test/data/dev_008/ChiTietHoaDon_1.xlsx")
clean_h1 = df_h1[df_h1['Bill'].notna() & df_h1['Bill'].astype(str).str.startswith("ORD")].copy()
clean_h1['dt'] = pd.to_datetime(clean_h1['Ngày xuất'], format="%d/%m/%Y", errors='coerce')
clean_h1['norm_item'] = clean_h1['Tên hàng'].astype(str).apply(lambda x: re.sub(r'\s+', ' ', x).strip())
clean_h1['norm_group'] = clean_h1['Nhóm hàng'].astype(str).apply(lambda x: re.sub(r'\s+', ' ', x).strip().lower())

df_h2 = pd.read_excel("public_test/public_test/data/dev_008/ChiTietHoaDon_2.xlsx")
clean_h2 = df_h2[df_h2['Bill'].notna() & df_h2['Bill'].astype(str).str.startswith("ORD")].copy()
clean_h2['dt'] = pd.to_datetime(clean_h2['Ngày xuất'], format="%d/%m/%Y", errors='coerce')
clean_h2['norm_item'] = clean_h2['Tên hàng'].astype(str).apply(lambda x: re.sub(r'\s+', ' ', x).strip())
clean_h2['norm_group'] = clean_h2['Nhóm hàng'].astype(str).apply(lambda x: re.sub(r'\s+', ' ', x).strip().lower())

completed_statuses = ['đã lấy', 'Thành công', 'đã xong']

# 1. q_5160c511711f: "Tiền bán Đậu phụ rán giòn tháng 10/2025 là bao nhiêu?"
oct25_comp = clean_h1[(clean_h1['dt'].dt.year == 2025) & (clean_h1['dt'].dt.month == 10) & clean_h1['TT đơn'].isin(completed_statuses)]
dau_phu = oct25_comp[oct25_comp['norm_item'] == 'Đậu phụ rán giòn']
print("q_5160c511711f (dev_008 Đậu phụ rán giòn Oct 2025):", int(dau_phu['Thành tiền'].sum()))

# 2. q_f9c2f8a2a73e: "Tháng 10/2025 bán Canh chua cá tràu được bao nhiêu tiền?"
canh_chua = oct25_comp[oct25_comp['norm_item'] == 'Canh chua cá tràu']
print("q_f9c2f8a2a73e (dev_008 Canh chua cá tràu Oct 2025):", int(canh_chua['Thành tiền'].sum()))

# 3. q_b696d918fcc6: "Nhóm chiên xào 11/25 bán được bao nhiêu tiền vậy?"
nov25_comp = clean_h1[(clean_h1['dt'].dt.year == 2025) & (clean_h1['dt'].dt.month == 11) & clean_h1['TT đơn'].isin(completed_statuses)]
chien_xao = nov25_comp[nov25_comp['norm_group'] == 'chiên xào']
print("q_b696d918fcc6 (dev_008 chiên xào Nov 2025):", int(chien_xao['Thành tiền'].sum()))

# 4. q_5971d8343cc7: "Tháng 9/2025 Cháo ngao bán được mấy nồi?"
sep25_comp = clean_h1[(clean_h1['dt'].dt.year == 2025) & (clean_h1['dt'].dt.month == 9) & clean_h1['TT đơn'].isin(completed_statuses)]
chao_ngao = sep25_comp[sep25_comp['norm_item'] == 'Cháo ngao']
print("q_5971d8343cc7 (dev_008 Cháo ngao Sep 2025 quantity):", int(chao_ngao['SL lẻ'].sum()))

# 5. q_4df5a9b089cd: "Tu dau nam toi hom nay quan co tat ca bao nhieu don?" (as_of: 2025-04-27)
ytd25 = clean_h1[(clean_h1['dt'] >= '2025-01-01') & (clean_h1['dt'] <= '2025-04-27') & clean_h1['TT đơn'].isin(completed_statuses)]
print("q_4df5a9b089cd (dev_008 YTD 2025 orders up to 2025-04-27):", ytd25['Bill'].nunique())

# 6. q_16ec75d6c8a4: "Từ đầu năm ni đến hết hôm nay, quán có tổng cộng bao nhiêu đơn?" (as_of: 2026-06-01)
ytd26 = clean_h2[(clean_h2['dt'] >= '2026-01-01') & (clean_h2['dt'] <= '2026-06-01') & clean_h2['TT đơn'].isin(completed_statuses)]
print("q_16ec75d6c8a4 (dev_008 YTD 2026 orders up to 2026-06-01):", ytd26['Bill'].nunique())

# 7. q_5217c0d650c8: "Trong thang 4/25 hom nao quan ban dc nhieu tien nhat z?"
apr25 = clean_h1[(clean_h1['dt'].dt.year == 2025) & (clean_h1['dt'].dt.month == 4) & clean_h1['TT đơn'].isin(completed_statuses)]
daily_apr25 = apr25.groupby('dt')['Thành tiền'].sum()
print("q_5217c0d650c8 (dev_008 max day Apr 2025):", daily_apr25.idxmax().strftime("%Y-%m-%d"))

# 8. q_fa29edc5f8ab: "Trong th10/2025 hôm nào bán được nhiều tiền nhứt vậy?"
daily_oct25 = oct25_comp.groupby('dt')['Thành tiền'].sum()
print("q_fa29edc5f8ab (dev_008 max day Oct 2025):", daily_oct25.idxmax().strftime("%Y-%m-%d"))

