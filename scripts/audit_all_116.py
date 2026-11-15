import os
import sys
import json
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

with open("submissions/v2_6/submission.jsonl", "r", encoding="utf-8") as f:
    v2_6_dict = {json.loads(line.strip())["id"]: json.loads(line.strip()) for line in f}

with open("submissions/experimental_v2_6_1/submission.jsonl", "r", encoding="utf-8") as f:
    v2_6_1_dict = {json.loads(line.strip())["id"]: json.loads(line.strip()) for line in f}

with open("public_test/public_test/questions.jsonl", "r", encoding="utf-8") as f:
    pub_q = {json.loads(line)["id"]: json.loads(line) for line in f}

df_audit = pd.read_csv("reports/v2_6/ANSWER_BY_ANSWER_AUDIT.csv")

# Enhance with details
rows = []
for idx, r in df_audit.iterrows():
    qid = r["question_id"]
    item_26 = v2_6_dict.get(qid, {})
    item_261 = v2_6_1_dict.get(qid, {})
    q_info = pub_q.get(qid, {})
    
    # Check format in v2_6
    has_answer_26 = "answer" in item_26
    has_value_26 = "value" in item_26
    val_26 = item_26.get("answer") if has_answer_26 else item_26.get("value")
    
    # Check format in v2_6_1
    type_261 = item_261.get("type")
    has_answer_261 = "answer" in item_261
    has_value_261 = "value" in item_261
    val_261 = item_261.get("answer") if has_answer_261 else item_261.get("value")
    
    rows.append({
        "question_id": qid,
        "business_id": q_info.get("business_id"),
        "provenance_phase": r["provenance_phase"],
        "answer_type": r["answer_type"],
        "as_of_date": q_info.get("as_of_date"),
        "question_text": q_info.get("question"),
        "v2_6_type": item_26.get("type"),
        "v2_6_has_answer_key": has_answer_26,
        "v2_6_has_value_key": has_value_26,
        "v2_6_value": val_26,
        "v2_6_1_type": type_261,
        "v2_6_1_value": val_261 if type_261 != "abstain" else "abstain",
        "evidence_source": r["evidence_source"]
    })

df_detail = pd.DataFrame(rows)
print(f"Total rows: {len(df_detail)}")
print("V2.6 key format counts:")
print(df_detail.groupby(["provenance_phase", "v2_6_has_answer_key", "v2_6_has_value_key"]).size())
