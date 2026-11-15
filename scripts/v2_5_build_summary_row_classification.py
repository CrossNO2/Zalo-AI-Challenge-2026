import sys
import pandas as pd
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

records = []

# 1. dev_007
df_d7 = pd.read_csv("public_test/public_test/data/dev_007/chi_tiet_hoa_don.csv", low_memory=False)
mask_d7 = df_d7['Mã bill'].isna() | (df_d7['Mã bill'].astype(str).str.strip() == "")
for idx, row in df_d7[mask_d7].iterrows():
    records.append({
        "business_id": "dev_007",
        "file_name": "chi_tiet_hoa_don.csv",
        "row_index": idx,
        "summary_label": row['Họ tên khách'],
        "summary_amount_raw": row['Thành tiền'],
        "classification": "EMBEDDED_DAILY_SUMMARY",
        "detection_rule": "Mã bill IS NULL OR Họ tên khách LIKE 'TỔNG NGÀY%'"
    })

# 2. dev_008 H1
df_d8_1 = pd.read_excel("public_test/public_test/data/dev_008/ChiTietHoaDon_1.xlsx")
mask_d8_1 = df_d8_1['Bill'].isna() | (df_d8_1['Bill'].astype(str).str.strip() == "") | (~df_d8_1['Bill'].astype(str).str.startswith("ORD"))
for idx, row in df_d8_1[mask_d8_1].iterrows():
    records.append({
        "business_id": "dev_008",
        "file_name": "ChiTietHoaDon_1.xlsx",
        "row_index": idx,
        "summary_label": row['Khách'],
        "summary_amount_raw": row['Thành tiền'],
        "classification": "EMBEDDED_DAILY_SUMMARY",
        "detection_rule": "Bill IS NULL OR Khách LIKE 'Tổng ngày%'"
    })

# 3. dev_008 H2
df_d8_2 = pd.read_excel("public_test/public_test/data/dev_008/ChiTietHoaDon_2.xlsx")
mask_d8_2 = df_d8_2['Bill'].isna() | (df_d8_2['Bill'].astype(str).str.strip() == "") | (~df_d8_2['Bill'].astype(str).str.startswith("ORD"))
for idx, row in df_d8_2[mask_d8_2].iterrows():
    records.append({
        "business_id": "dev_008",
        "file_name": "ChiTietHoaDon_2.xlsx",
        "row_index": idx,
        "summary_label": row['Khách'],
        "summary_amount_raw": row['Thành tiền'],
        "classification": "EMBEDDED_DAILY_SUMMARY",
        "detection_rule": "Bill IS NULL OR Khách LIKE 'Tổng ngày%'"
    })

df_summary = pd.DataFrame(records)
out_path = Path("reports/v2_5/WP3_SUMMARY_ROW_CLASSIFICATION.csv")
df_summary.to_csv(out_path, index=False, encoding="utf-8")
print(f"Generated {out_path} with {len(df_summary)} rows.")
print("Counts by file:\n", df_summary['file_name'].value_counts())
