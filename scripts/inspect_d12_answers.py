import json
import sys
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")

with open("public_test/public_test/questions.jsonl", "r", encoding="utf-8") as f:
    pub_q = {json.loads(l)["id"]: json.loads(l) for l in f}

with open("submissions/v3_0/submission.jsonl", "r", encoding="utf-8") as f:
    v3_dict = {json.loads(l)["id"]: json.loads(l) for l in f}

d12_qs = [qid for qid, q in pub_q.items() if q.get("business_id") == "dev_012" and v3_dict.get(qid, {}).get("type") != "abstain"]
print(f"Total dev_012 substantive answers in V3.0: {len(d12_qs)}")

for qid in d12_qs:
    q = pub_q[qid]
    sub = v3_dict[qid]
    print(f"[{qid}] (as_of: {q.get('as_of_date')}) ans={sub.get('answer')} | {q.get('question')}")
