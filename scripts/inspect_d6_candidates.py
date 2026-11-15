import sqlite3
import json
import pandas as pd
import sys

sys.stdout.reconfigure(encoding="utf-8")

with open("submissions/v3_0/submission.jsonl", "r", encoding="utf-8") as f:
    v3_lines = [json.loads(line.strip()) for line in f]

with open("public_test/public_test/questions.jsonl", "r", encoding="utf-8") as f:
    pub_q = {json.loads(line)["id"]: json.loads(line) for line in f}

abstained_d6 = [x["id"] for x in v3_lines if x.get("type") == "abstain" and pub_q.get(x["id"], {}).get("business_id") == "dev_006"]

print(f"Total abstained in dev_006: {len(abstained_d6)}")
for qid in abstained_d6[:25]:
    q = pub_q[qid]
    print(f"[{qid}] (as_of: {q.get('as_of_date')}) {q.get('question')}")
