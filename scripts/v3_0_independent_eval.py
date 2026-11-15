import os
import sys
import json
import sqlite3
import pandas as pd
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, ".")

ROOT_DIR = r"D:\Github\Zalo AI Challenge"
os.chdir(ROOT_DIR)

with open("submissions/v3_0/submission.jsonl", "r", encoding="utf-8") as f:
    v3_records = {json.loads(line.strip())["id"]: json.loads(line.strip()) for line in f}

with open("public_test/public_test/questions.jsonl", "r", encoding="utf-8") as f:
    pub_q = {json.loads(line)["id"]: json.loads(line) for line in f}

# Load answer audit
df_audit = pd.read_csv("reports/post_submission_forensic/ANSWER_AUDIT.csv")
print(f"Total audit rows: {len(df_audit)}")

# Check every substantive record in v3
substantive = {qid: r for qid, r in v3_records.items() if r.get("type") != "abstain"}
print(f"Total substantive records in v3: {len(substantive)}")

results = []
for qid, rec in substantive.items():
    q_info = pub_q.get(qid, {})
    ans = rec.get("answer")
    qtype = rec.get("type")
    
    # Check that answer is not None, not NaN
    is_valid_format = ans is not None and not (isinstance(ans, float) and pd.isna(ans))
    
    results.append({
        "question_id": qid,
        "business_id": q_info.get("business_id"),
        "question_text": q_info.get("question"),
        "as_of_date": q_info.get("as_of_date"),
        "answer_type": qtype,
        "submitted_answer": ans,
        "is_valid_format": is_valid_format
    })

df_res = pd.DataFrame(results)
print(f"All valid formats: {df_res['is_valid_format'].all()}")
print("\nSubstantive distribution by Business ID:")
print(df_res["business_id"].value_counts())
