import sys
import pandas as pd
import re

sys.stdout.reconfigure(encoding="utf-8")

# 1. Calibrate dev_008 first (since dev_008 summary amounts are already clean integers)
print("=== CALIBRATING DEV_008 REVENUE DEFINITION ===")
df_h1 = pd.read_excel("public_test/public_test/data/dev_008/ChiTietHoaDon_1.xlsx")

# Get summary rows for dev_008
mask_h1_sum = df_h1['Bill'].isna() | (~df_h1['Bill'].astype(str).str.startswith("ORD"))
sum_rows = df_h1[mask_h1_sum]
tx_rows = df_h1[~mask_h1_sum].copy()

# Sample 5 days from summary rows
# Khách has format "Tổng ngày DD/MM"
sample_days = []
for idx, r in sum_rows.head(5).iterrows():
    m = re.search(r"(\d{2}/\d{2})", str(r['Khách']))
    if m:
        sample_days.append((m.group(1) + "/2025", r['Thành tiền']))

print("Sample summary row days & amounts:", sample_days)

for date_str, expected_sum in sample_days:
    # Filter transactions on this date
    day_tx = tx_rows[tx_rows['Ngày xuất'] == date_str]
    
    # Method A: Sum of Thành tiền for completed statuses
    completed_statuses = ['đã lấy', 'Thành công', 'đã xong']
    comp_tx = day_tx[day_tx['TT đơn'].isin(completed_statuses)]
    sum_thanh_tien = comp_tx['Thành tiền'].sum()
    
    # Method B: Distinct orders Tong tien
    distinct_orders = comp_tx.drop_duplicates(subset=['Bill'])
    # Parse Tong tien (which has format "537.000đ")
    def parse_money(val):
        if pd.isna(val): return 0
        s = str(val).replace("đ", "").replace(".", "").replace(",", "").strip()
        try:
            return float(s)
        except:
            return 0
    sum_tong_tien = distinct_orders['Tong tien'].apply(parse_money).sum()
    
    # Method C: Sum of all transactions regardless of status
    all_sum_thanh_tien = day_tx['Thành tiền'].sum()
    
    print(f"\nDate {date_str}: Expected summary amount = {expected_sum:,}")
    print(f"  Method A (Sum Thành tiền, completed): {sum_thanh_tien:,} (diff: {sum_thanh_tien - expected_sum:,})")
    print(f"  Method B (Sum Tong tien, completed):   {sum_tong_tien:,.0f} (diff: {sum_tong_tien - expected_sum:,.0f})")
    print(f"  Method C (Sum Thành tiền, all):       {all_sum_thanh_tien:,} (diff: {all_sum_thanh_tien - expected_sum:,})")

