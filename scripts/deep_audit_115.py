import os
import sys
import json
import sqlite3
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

with open("submissions/v3_0/submission.jsonl", "r", encoding="utf-8") as f:
    v3_answers = {json.loads(l)["id"]: json.loads(l) for l in f if json.loads(l).get("type") != "abstain"}

with open("public_test/public_test/questions.jsonl", "r", encoding="utf-8") as f:
    pub_q = {json.loads(l)["id"]: json.loads(l) for l in f}

print(f"Total substantive answers in V3.0: {len(v3_answers)}")

rows = []
for qid, rec in v3_answers.items():
    q = pub_q.get(qid, {})
    rows.append({
        "id": qid,
        "biz": q.get("business_id"),
        "as_of": q.get("as_of_date"),
        "type": rec.get("type"),
        "answer": rec.get("answer"),
        "question": q.get("question")
    })

df = pd.DataFrame(rows)
print("\nSubstantive distribution by store:")
print(df["biz"].value_counts())
