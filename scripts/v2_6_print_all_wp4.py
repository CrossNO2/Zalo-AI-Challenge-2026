import sys
import json
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
d12_df = pd.read_json("scripts/d12_questions.json")
d14_df = pd.read_json("scripts/d14_questions.json")

# Print all dev_012 questions with ID and question
print("=== ALL DEV_012 QUESTIONS ===")
for idx, r in d12_df.iterrows():
    print(f"[{r['id']}] (as_of: {r['as_of_date']}): {r['question']}")

print("\n=== ALL DEV_014 QUESTIONS ===")
for idx, r in d14_df.iterrows():
    print(f"[{r['id']}] (as_of: {r['as_of_date']}): {r['question']}")

