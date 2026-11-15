import os
import sys
import json
import sqlite3
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

with open("submissions/v3_0/submission.jsonl", "r", encoding="utf-8") as f:
    v3_dict = {json.loads(l)["id"]: json.loads(l) for l in f if json.loads(l).get("type") != "abstain"}

with open("submissions/v2_6/submission.jsonl", "r", encoding="utf-8") as f:
    v26_dict = {json.loads(l)["id"]: json.loads(l) for l in f if json.loads(l).get("type") != "abstain"}

with open("submissions/v2_0/submission.jsonl", "r", encoding="utf-8") as f:
    v20_dict = {json.loads(l)["id"]: json.loads(l) for l in f if json.loads(l).get("type") != "abstain"}

with open("public_test/public_test/questions.jsonl", "r", encoding="utf-8") as f:
    pub_q = {json.loads(l)["id"]: json.loads(l) for l in f}

print("=== COMPARING V2.6 vs V3.0 FOR ALL 115 SUBSTANTIVE ANSWERS ===")
diffs = []
same = []

for qid, r3 in v3_dict.items():
    ans3 = r3.get("answer")
    r26 = v26_dict.get(qid, {})
    ans26 = r26.get("answer") if "answer" in r26 else r26.get("value")
    
    q_info = pub_q.get(qid, {})
    bid = q_info.get("business_id")
    
    if ans3 != ans26:
        diffs.append({
            "qid": qid,
            "bid": bid,
            "v26_val": ans26,
            "v30_val": ans3,
            "qtext": q_info.get("question")
        })
    else:
        same.append({
            "qid": qid,
            "bid": bid,
            "val": ans3,
            "qtext": q_info.get("question")
        })

print(f"Total identical answers between V2.6 and V3.0: {len(same)}")
print(f"Total different answers between V2.6 and V3.0: {len(diffs)}")

print("\nDifferences by store:")
df_diff = pd.DataFrame(diffs)
print(df_diff["bid"].value_counts())

for idx, r in df_diff.iterrows():
    print(f"[{r['qid']}] ({r['bid']}) V2.6={r['v26_val']} -> V3.0={r['v30_val']} | {r['qtext'][:60]}")
