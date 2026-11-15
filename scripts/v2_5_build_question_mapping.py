import sys
import json
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

with open("scripts/d7_questions.json", "r", encoding="utf-8") as f:
    d7_q = json.load(f)
with open("scripts/d8_questions.json", "r", encoding="utf-8") as f:
    d8_q = json.load(f)

all_q = d7_q + d8_q
print("Total questions in dev_007 + dev_008:", len(all_q))

# Load validation results
df_val = pd.read_csv("reports/v2_5/INDEPENDENT_VALIDATION.csv")
promoted_map = dict(zip(df_val['question_id'], df_val['verified_answer']))

# Excluded lists
hard_locked = ['q_15711c61bb0d', 'q_e2e4e0639619']
needs_clarif = ['q_67412073e116', 'q_8a85aa9be5ef', 'q_db00aee1a23d', 'q_f9a0fa4ed236', 'q_fbf739189e42']

mapping_rows = []
for q in all_q:
    qid = q['id']
    bid = q['business_id']
    text = q['question']
    as_of = q['as_of_date']
    
    if qid in promoted_map:
        ans = promoted_map[qid]
        q_type = "date" if "-" in str(ans) else "number"
        disposition = "WP3_PROMOTED"
        action = "PROMOTE"
        reason = "Independently verified with 100% agreement across Pandas Engine and Decoupled Stream Iterator"
    elif qid in hard_locked:
        ans = ""
        q_type = "abstain"
        disposition = "EXCLUDED_HARD_LOCKED"
        action = "ABSTAIN"
        reason = "Subjective / missing ground truth data in source"
    elif qid in needs_clarif:
        ans = ""
        q_type = "abstain"
        disposition = "EXCLUDED_NEEDS_CLARIFICATION"
        action = "ABSTAIN"
        reason = "Unstructured debt note text requires business rule clarification"
    else:
        ans = ""
        q_type = "abstain"
        disposition = "WP3_RETAINED_ABSTAIN"
        action = "ABSTAIN"
        reason = "Retained as abstain to eliminate metric ambiguity, formatting risk, or percentage rounding risk"
        
    mapping_rows.append({
        "question_id": qid,
        "business_id": bid,
        "question_text": text,
        "as_of_date": as_of,
        "wp_disposition": disposition,
        "action": action,
        "promoted_type": q_type,
        "promoted_answer": ans,
        "reason": reason
    })

df_map = pd.DataFrame(mapping_rows)
out_path = "reports/v2_5/WP3_QUESTION_MAPPING.csv"
df_map.to_csv(out_path, index=False, encoding="utf-8")
print(f"Saved {out_path} with {len(df_map)} rows.")
print("Disposition counts:\n", df_map['wp_disposition'].value_counts())
print("\nAction counts:\n", df_map['action'].value_counts())
