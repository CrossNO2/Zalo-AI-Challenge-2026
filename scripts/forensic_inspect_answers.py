import os
import sys
import json
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

# Read ANSWER_BY_ANSWER_AUDIT.csv
df = pd.read_csv("reports/v2_6/ANSWER_BY_ANSWER_AUDIT.csv")
print("Columns:", df.columns.tolist())
print(f"Total rows in v2_6 ANSWER_BY_ANSWER_AUDIT: {len(df)}")
print("\nProvenance breakdown:")
print(df["provenance_phase"].value_counts())

# Read questions.jsonl
with open("public_test/public_test/questions.jsonl", "r", encoding="utf-8") as f:
    pub_q = {json.loads(line)["id"]: json.loads(line) for line in f}

df["business_id"] = df["question_id"].apply(lambda q: pub_q.get(q, {}).get("business_id"))
df["question_text"] = df["question_id"].apply(lambda q: pub_q.get(q, {}).get("question"))
df["as_of_date"] = df["question_id"].apply(lambda q: pub_q.get(q, {}).get("as_of_date"))

print("\nBreakdown by Business ID:")
print(df.groupby(["provenance_phase", "business_id"]).size())

print("\nBreakdown by answer_type:")
print(df["answer_type"].value_counts())
