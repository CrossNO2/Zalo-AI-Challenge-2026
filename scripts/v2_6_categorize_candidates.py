import sys
import json
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

with open("scripts/d12_questions.json", "r", encoding="utf-8") as f:
    d12_q = json.load(f)
with open("scripts/d14_questions.json", "r", encoding="utf-8") as f:
    d14_q = json.load(f)

# Excluded questions:
ex_ids = {'q_35b891c4eebe', 'q_0594583b3d46', 'q_338d0179f66d', 'q_408c2137f088', 'q_527c4e439966', 'q_8e44f654589f', 'q_a8d7ce013c6d', 'q_b33016c0dd71', 'q_e2ad9e83d06a', 'q_e734e6e62c7c', 'q_f37ffc2cfd0c', 'q_ff9f21f3aa6c'}

cands_12 = [q for q in d12_q if q['id'] not in ex_ids]
cands_14 = [q for q in d14_q if q['id'] not in ex_ids]

print(f"Total WP4 candidates: {len(cands_12)} (dev_012) + {len(cands_14)} (dev_014) = {len(cands_12) + len(cands_14)}")

def cat_question(q_text):
    ql = q_text.lower()
    if any(k in ql for k in ["mấy phần trăm", "bao nhiêu %", "tỉ lệ", "tỷ lệ"]):
        return "PERCENTAGE_COMPARISON"
    if any(k in ql for k in ["bảng", "thứ tự", "top", "ai là", "thợ mô", "thợ nào", "món nào", "mặt hàng nào", "dòng xe mô", "dòng xe nào", "máy nào"]):
        return "ENTITY_RANKING_TEXT"
    if any(k in ql for k in ["ngày nào", "hôm nào", "khi nào"]):
        return "DATE_LOOKUP"
    if any(k in ql for k in ["bao nhiêu phiếu", "mấy phiếu", "mấy lượt", "bnhiu phiếu", "bao nhiêu lượt", "bao nhiêu đơn", "mấy đơn", "bnhiu đh", "bnhiu don", "bao nhiêu máy", "mấy chiếc", "mấy cái", "bn cái", "bn chiếc"]):
        return "COUNT_VOLUME"
    if any(k in ql for k in ["hoa hồng", "huê hồng"]):
        return "COMMISSION_MONEY"
    if any(k in ql for k in ["bao nhiêu tiền", "dthu", "doanh thu", "tiền bán", "tổng tiền", "giá thu", "thu máy cũ"]):
        return "REVENUE_MONEY"
    return "OTHER"

d12_df = pd.DataFrame(cands_12)
d12_df['q_type'] = d12_df['question'].apply(cat_question)
print("\ndev_012 candidate breakdown:")
print(d12_df['q_type'].value_counts())

d14_df = pd.DataFrame(cands_14)
d14_df['q_type'] = d14_df['question'].apply(cat_question)
print("\ndev_014 candidate breakdown:")
print(d14_df['q_type'].value_counts())

