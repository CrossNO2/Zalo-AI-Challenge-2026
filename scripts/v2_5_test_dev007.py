import sys
import pandas as pd
import json

sys.stdout.reconfigure(encoding="utf-8")

print("=== TESTING DEV_007 ORDER AND DISH QUERIES ===")

df_d7 = pd.read_csv("public_test/public_test/data/dev_007/chi_tiet_hoa_don.csv", low_memory=False)
# Filter summary rows
df_d7_clean = df_d7[df_d7['Mã bill'].notna() & (df_d7['Mã bill'].astype(str).str.strip() != "") & df_d7['Mã bill'].astype(str).str.startswith("ORD")].copy()
print(f"dev_007 clean tx rows: {len(df_d7_clean)}")

df_d7_clean['dt'] = pd.to_datetime(df_d7_clean['Ngày giao dịch'], format="%d/%m/%Y", errors='coerce')

# 1. q_39f9f14db2a0: "Th2/2026 có mấy đơn huỷ z?"
feb26_canc = df_d7_clean[(df_d7_clean['dt'].dt.year == 2026) & (df_d7_clean['dt'].dt.month == 2) & (df_d7_clean['Tiến độ'] == 'Đã hủy đơn')]
q_39f9f14db2a0_ans = feb26_canc['Mã bill'].nunique()
print("q_39f9f14db2a0 (dev_007 cancelled orders Feb 2026):", q_39f9f14db2a0_ans)

# 2. q_3cd196c4dc4d: "7/2026 quan bi huy bao nhieu don?"
jul26_canc = df_d7_clean[(df_d7_clean['dt'].dt.year == 2026) & (df_d7_clean['dt'].dt.month == 7) & (df_d7_clean['Tiến độ'] == 'Đã hủy đơn')]
q_3cd196c4dc4d_ans = jul26_canc['Mã bill'].nunique()
print("q_3cd196c4dc4d (dev_007 cancelled orders Jul 2026):", q_3cd196c4dc4d_ans)

# 3. q_4bb10819b3a3: "alo th3/2025 wan mik huy bnhiu don z ta"
mar25_canc = df_d7_clean[(df_d7_clean['dt'].dt.year == 2025) & (df_d7_clean['dt'].dt.month == 3) & (df_d7_clean['Tiến độ'] == 'Đã hủy đơn')]
q_4bb10819b3a3_ans = mar25_canc['Mã bill'].nunique()
print("q_4bb10819b3a3 (dev_007 cancelled orders Mar 2025):", q_4bb10819b3a3_ans)

# 4. q_0f7d15097a8c: "Quý 3/2025 quán bán được bnhiu đh?"
q3_25_comp = df_d7_clean[(df_d7_clean['dt'].dt.year == 2025) & (df_d7_clean['dt'].dt.month.isin([7, 8, 9])) & (df_d7_clean['Tiến độ'] == 'Xong')]
q_0f7d15097a8c_ans = q3_25_comp['Mã bill'].nunique()
print("q_0f7d15097a8c (dev_007 completed orders Q3 2025):", q_0f7d15097a8c_ans)

# 5. q_3d519482d665: "Bữa nay quán bán được mấy đơn rồi?" (as_of: 2026-04-10)
day_comp = df_d7_clean[(df_d7_clean['dt'] == '2026-04-10') & (df_d7_clean['Tiến độ'] == 'Xong')]
q_3d519482d665_ans = day_comp['Mã bill'].nunique()
print("q_3d519482d665 (dev_007 completed orders 2026-04-10):", q_3d519482d665_ans)

# 6. q_d0c41c37777e: "Tổng số đĩa nhóm chiên xào bán được trong tháng 1/2026 là bao nhiêu?"
jan26_comp = df_d7_clean[(df_d7_clean['dt'].dt.year == 2026) & (df_d7_clean['dt'].dt.month == 1) & (df_d7_clean['Tiến độ'] == 'Xong')]
chien_xao = jan26_comp[jan26_comp['Phân loại'].astype(str).str.lower().str.strip() == 'chiên xào']
q_d0c41c37777e_ans = pd.to_numeric(chien_xao['Số lượng lẻ'], errors='coerce').sum()
print("q_d0c41c37777e (dev_007 chiên xào quantity Jan 2026):", int(round(q_d0c41c37777e_ans)))

# 7. q_6a52cddced60: "Doanh thu của Sụn gà rang muối trong tháng 8 năm 2026 là bao nhiêu?"
aug26_comp = df_d7_clean[(df_d7_clean['dt'].dt.year == 2026) & (df_d7_clean['dt'].dt.month == 8) & (df_d7_clean['Tiến độ'] == 'Xong')]
sun_ga = aug26_comp[aug26_comp['Mặt hàng'].astype(str).str.strip() == 'Sụn gà rang muối']
# Thành tiền is the item revenue after discount
q_6a52cddced60_ans = pd.to_numeric(sun_ga['Thành tiền'], errors='coerce').sum()
print("q_6a52cddced60 (dev_007 Sụn gà rang muối Aug 2026):", int(round(q_6a52cddced60_ans)))

# 8. q_6b6025944b9d: "Doanh thu của Trứng chiên thịt bằm trong tháng 7 năm 2025 là bao nhiêu?"
jul25_comp = df_d7_clean[(df_d7_clean['dt'].dt.year == 2025) & (df_d7_clean['dt'].dt.month == 7) & (df_d7_clean['Tiến độ'] == 'Xong')]
trung_chien = jul25_comp[jul25_comp['Mặt hàng'].astype(str).str.strip() == 'Trứng chiên thịt bằm']
q_6b6025944b9d_ans = pd.to_numeric(trung_chien['Thành tiền'], errors='coerce').sum()
print("q_6b6025944b9d (dev_007 Trứng chiên thịt bằm Jul 2025):", int(round(q_6b6025944b9d_ans)))

# 9. q_5e195033ee9d: "Doanh thu của Bia Sài Gòn Special lon trong tháng 8 năm 2025 là bao nhiêu?"
aug25_comp = df_d7_clean[(df_d7_clean['dt'].dt.year == 2025) & (df_d7_clean['dt'].dt.month == 8) & (df_d7_clean['Tiến độ'] == 'Xong')]
bia_sg = aug25_comp[aug25_comp['Mặt hàng'].astype(str).str.strip() == 'Bia Sài Gòn Special lon']
q_5e195033ee9d_ans = pd.to_numeric(bia_sg['Thành tiền'], errors='coerce').sum()
print("q_5e195033ee9d (dev_007 Bia Sài Gòn Special lon Aug 2025):", int(round(q_5e195033ee9d_ans)))

# 10. q_3f807c338eb9: "Nhóm gỏi T12/2025 bán được tổng cộng bnhiu tiền?"
dec25_comp = df_d7_clean[(df_d7_clean['dt'].dt.year == 2025) & (df_d7_clean['dt'].dt.month == 12) & (df_d7_clean['Tiến độ'] == 'Xong')]
goi = dec25_comp[dec25_comp['Phân loại'].astype(str).str.lower().str.strip() == 'gỏi']
q_3f807c338eb9_ans = pd.to_numeric(goi['Thành tiền'], errors='coerce').sum()
print("q_3f807c338eb9 (dev_007 group gỏi Dec 2025):", int(round(q_3f807c338eb9_ans)))

