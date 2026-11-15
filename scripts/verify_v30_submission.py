import json
import pandas as pd
import sys

sys.stdout.reconfigure(encoding="utf-8")

with open("submissions/v3_0/submission.jsonl", "r", encoding="utf-8") as f:
    lines = [json.loads(line.strip()) for line in f]

print("Total lines:", len(lines))
types = pd.Series([x.get("type") for x in lines]).value_counts().to_dict()
print("Types:", types)

has_ans = sum(1 for x in lines if "answer" in x)
has_val = sum(1 for x in lines if "value" in x)
print(f"Has 'answer' key: {has_ans}")
print(f"Has 'value' key: {has_val}")

print("\nSample substantive records:")
count = 0
for x in lines:
    if x.get("type") != "abstain":
        print(x)
        count += 1
        if count >= 10:
            break
