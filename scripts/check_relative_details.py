import os
import sys
import json
import pandas as pd
from datetime import datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8")

with open("public_test/public_test/questions.jsonl", "r", encoding="utf-8") as f:
    pub_q = {json.loads(line)["id"]: json.loads(line) for line in f}

with open("submissions/v2_6/submission.jsonl", "r", encoding="utf-8") as f:
    v2_6 = {json.loads(line)["id"]: json.loads(line) for line in f}

df_audit = pd.read_csv("reports/v2_6/ANSWER_BY_ANSWER_AUDIT.csv")
df_audit["biz"] = df_audit["question_id"].apply(lambda q: pub_q.get(q, {}).get("business_id"))
df_audit["q"] = df_audit["question_id"].apply(lambda q: pub_q.get(q, {}).get("question"))
df_audit["as_of"] = df_audit["question_id"].apply(lambda q: pub_q.get(q, {}).get("as_of_date"))

print("=== RELATIVE TIME QUESTIONS IN V2.6 ===")
rel_keywords = ["hôm nay", "hnay", "bữa nay", "hôm qua", "hqua", "bữa qua", "tuần này", "tuần trước", "tháng này", "tháng ni", "năm nay", "năm ni", "đến nay", "tính đến", "hiện tại", "gần nhất"]

rel_list = []
for idx, r in df_audit.iterrows():
    qt = str(r["q"]).lower()
    matches = [k for k in rel_keywords if k in qt]
    if matches:
        item = v2_6.get(r["question_id"], {})
        val = item.get("answer") if "answer" in item else item.get("value")
        rel_list.append({
            "id": r["question_id"],
            "biz": r["biz"],
            "phase": r["provenance_phase"],
            "as_of": r["as_of"],
            "matches": matches,
            "submitted_val": val,
            "has_answer_key": "answer" in item,
            "q": r["q"]
        })

df_rel = pd.DataFrame(rel_list)
print(f"Total relative questions: {len(df_rel)}")
for idx, r in df_rel.iterrows():
    print(f"[{r['id']}] {r['biz']} (as_of: {r['as_of']}) | key={'answer' if r['has_answer_key'] else 'value'} | val={r['submitted_val']} | {r['matches']}")
    print(f"  Q: {r['q']}")
