import os
import sys
import json
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

with open("submissions/v3_0/submission.jsonl", "r", encoding="utf-8") as f:
    v3_lines = [json.loads(line.strip()) for line in f]

with open("public_test/public_test/questions.jsonl", "r", encoding="utf-8") as f:
    pub_q = {json.loads(line)["id"]: json.loads(line) for line in f}

abstained_ids = [x["id"] for x in v3_lines if x.get("type") == "abstain"]
print(f"Total abstained questions: {len(abstained_ids)}")

abstain_rows = []
for qid in abstained_ids:
    q = pub_q.get(qid, {})
    abstain_rows.append({
        "id": qid,
        "biz": q.get("business_id"),
        "as_of": q.get("as_of_date"),
        "q": q.get("question")
    })

df_ab = pd.DataFrame(abstain_rows)
print("\nAbstain counts by Business ID:")
print(df_ab["biz"].value_counts())
