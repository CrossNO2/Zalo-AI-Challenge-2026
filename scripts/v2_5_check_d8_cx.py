import sys
import pandas as pd
import re

sys.stdout.reconfigure(encoding="utf-8")

df_h1 = pd.read_excel("public_test/public_test/data/dev_008/ChiTietHoaDon_1.xlsx")
clean = df_h1[df_h1['Bill'].notna() & df_h1['Bill'].astype(str).str.startswith("ORD")].copy()
clean['dt'] = pd.to_datetime(clean['Ngày xuất'], format="%d/%m/%Y", errors='coerce')
completed_statuses = ['đã lấy', 'Thành công', 'đã xong']
comp = clean[clean['TT đơn'].isin(completed_statuses)]

nov25_cx = comp[(comp['dt'].dt.year == 2025) & (comp['dt'].dt.month == 11) & (comp['Nhóm hàng'].astype(str).str.strip().str.lower() == 'chiên xào')]
sum_tt = nov25_cx['Thành tiền'].sum()
sum_dg = (nov25_cx['Đơn giá (đ)'] * nov25_cx['SL lẻ']).sum()
print("dev_008 chiên xào Nov 2025: sum Thành tiền =", sum_tt, "sum Đơn giá * SL =", sum_dg, "diff =", sum_tt - sum_dg)

