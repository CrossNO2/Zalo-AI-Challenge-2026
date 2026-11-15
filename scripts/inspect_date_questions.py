import sys
import pandas as pd
import json

sys.stdout.reconfigure(encoding="utf-8")

df_audit = pd.read_csv("reports/v2_6/ANSWER_BY_ANSWER_AUDIT.csv")
dates = df_audit[df_audit["answer_type"] == "date"]
print(f"Total date questions: {len(dates)}")
for idx, r in dates.iterrows():
    print(f"{r['question_id']} | store: {r['business_id']} | ans: {r['submitted_answer']} | {r['question_text']}")
