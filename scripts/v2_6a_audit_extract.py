import sys
import json
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

df = pd.read_csv("reports/v2_6/ANSWER_BY_ANSWER_AUDIT.csv")
d14 = df[df["business_id"] == "dev_014"]
print(f"Total dev_014 questions in audit: {len(d14)}")
for idx, r in d14.iterrows():
    print(f"{r['question_id']} | ans={r['submitted_answer']} ({r['answer_type']}) | as_of: {r['as_of_date']} | {r['question_text']}")
