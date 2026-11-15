import sys
import json
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

with open("scripts/d7_questions.json", "r", encoding="utf-8") as f:
    d7_q = json.load(f)

with open("scripts/d8_questions.json", "r", encoding="utf-8") as f:
    d8_q = json.load(f)

print(f"Loaded {len(d7_q)} dev_007 questions and {len(d8_q)} dev_008 questions.")

sub_v24 = {}
with open("submissions/v2_4/submission.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        obj = json.loads(line)
        sub_v24[obj["id"]] = obj

d7_sub = [sub_v24[q["id"]] for q in d7_q]
d8_sub = [sub_v24[q["id"]] for q in d8_q]

print("dev_007 v2_4 answers distribution:")
print(pd.Series([x.get("type") for x in d7_sub]).value_counts())

print("dev_008 v2_4 answers distribution:")
print(pd.Series([x.get("type") for x in d8_sub]).value_counts())

df_tax = pd.read_csv("reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv")
d7_tax = df_tax[df_tax['business_id'] == 'dev_007']
d8_tax = df_tax[df_tax['business_id'] == 'dev_008']

print("\ndev_007 taxonomy categories:\n", d7_tax['category'].value_counts())
print("\ndev_008 taxonomy categories:\n", d8_tax['category'].value_counts())

