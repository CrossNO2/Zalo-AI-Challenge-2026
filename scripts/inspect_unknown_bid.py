import sys
import pandas as pd
import json

sys.stdout.reconfigure(encoding="utf-8")

df = pd.read_csv("reports/v2_6/ANSWER_BY_ANSWER_AUDIT.csv")
unk = df[df["business_id"] == "unknown"]
print(f"Unknown business_id count: {len(unk)}")

with open("public_test/public_test/questions.jsonl", "r", encoding="utf-8") as f:
    pub_q = {json.loads(line)["id"]: json.loads(line) for line in f}

for idx, r in unk.iterrows():
    qid = r['question_id']
    real_bid = pub_q.get(qid, {}).get("business_id")
    real_text = pub_q.get(qid, {}).get("question")
    ans = r['submitted_answer']
    print(f"{qid} | {real_bid} | ans={ans} | {real_text[:60]}")
