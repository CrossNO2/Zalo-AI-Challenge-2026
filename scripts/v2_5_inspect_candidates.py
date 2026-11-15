import sys
import pandas as pd
import json

sys.stdout.reconfigure(encoding="utf-8")
df_tax = pd.read_csv("reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv")
d78 = df_tax[df_tax['business_id'].isin(['dev_007', 'dev_008'])].copy()

# Filter out the 7 excluded
excluded_ids = ['q_15711c61bb0d', 'q_67412073e116', 'q_8a85aa9be5ef', 'q_db00aee1a23d', 'q_e2e4e0639619', 'q_f9a0fa4ed236', 'q_fbf739189e42']
d78_candidates = d78[~d78['question_id'].isin(excluded_ids)].copy()

print(f"Total candidates in scope: {len(d78_candidates)}")

# Categorize by pattern:
def categorize(q):
    ql = q.lower()
    if any(k in ql for k in ["tăng bao nhiêu %", "tỉ lệ", "tỷ lệ", "%"]):
        return "PERCENTAGE_COMPARISON"
    if any(k in ql for k in ["nào", "món gì", "ai", "top", "nhất"]):
        return "ENTITY_RANKING_TEXT"
    if any(k in ql for k in ["huỷ", "hủy"]):
        return "CANCELLED_ORDERS"
    if any(k in ql for k in ["bao nhiêu đơn", "mấy đơn", "bnhiu đh", "số đơn"]):
        return "ORDER_COUNT"
    if any(k in ql for k in ["bao nhiêu tiền", "tổng cộng bao nhiêu", "dthu", "doanh thu", "tiền bán", "tổng tiền"]):
        return "REVENUE"
    if any(k in ql for k in ["tồn kho", "tồn cuối", "số lượng", "bao nhiêu chai", "bao nhiêu lon", "bao nhiêu đĩa"]):
        return "QUANTITY_INVENTORY"
    if any(k in ql for k in ["ngày nào", "khi nào"]):
        return "DATE_LOOKUP"
    return "OTHER"

d78_candidates['q_type'] = d78_candidates['question'].apply(categorize)
print("\nBreakdown of 152 candidates by q_type:")
print(d78_candidates.groupby(['business_id', 'q_type']).size())

print("\n--- SAMPLE CANCELLED ORDERS ---")
for idx, r in d78_candidates[d78_candidates['q_type'] == 'CANCELLED_ORDERS'].iterrows():
    print(f"[{r['business_id']}] {r['question_id']}: {r['question']} (as_of: {r['as_of_date']})")

print("\n--- SAMPLE ORDER COUNT ---")
for idx, r in d78_candidates[d78_candidates['q_type'] == 'ORDER_COUNT'].iterrows():
    print(f"[{r['business_id']}] {r['question_id']}: {r['question']} (as_of: {r['as_of_date']})")

print("\n--- SAMPLE REVENUE ---")
for idx, r in d78_candidates[d78_candidates['q_type'] == 'REVENUE'].iterrows():
    print(f"[{r['business_id']}] {r['question_id']}: {r['question']} (as_of: {r['as_of_date']})")

