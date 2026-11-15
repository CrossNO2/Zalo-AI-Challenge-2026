import sys
import json
from pathlib import Path
from collections import Counter

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

def analyze_jsonl(path, name):
    records = []
    with open(path, "r", encoding="utf-8") as f:
        for i, line in enumerate(f):
            if line.strip():
                records.append((i+1, json.loads(line)))
    print(f"\n=== {name} ({len(records)} records) ===")
    sample = records[0][1]
    print(f"Keys: {list(sample.keys())}")
    
    # Check ID unique
    ids = [r[1].get("id") for r in records]
    dup_ids = [k for k, v in Counter(ids).items() if v > 1]
    print(f"Unique IDs: {len(set(ids))} / {len(ids)}. Duplicates: {len(dup_ids)}")
    
    # Check business_ids
    if "business_id" in sample:
        biz_counts = Counter(r[1].get("business_id") for r in records)
        print(f"Distinct businesses ({len(biz_counts)}): {sorted(biz_counts.keys())}")
        print("Counts per business:", dict(sorted(biz_counts.items())))
        
    return records

train_q = analyze_jsonl(REPO_ROOT / "train" / "train" / "questions.jsonl", "TRAIN QUESTIONS")
train_a = analyze_jsonl(REPO_ROOT / "train" / "train" / "answers.jsonl", "TRAIN ANSWERS")
test_q = analyze_jsonl(REPO_ROOT / "public_test" / "public_test" / "questions.jsonl", "PUBLIC TEST QUESTIONS")

# Match train questions with answers
q_dict = {r[1]["id"]: r[1] for r in train_q}
a_dict = {r[1]["id"]: r[1] for r in train_a}

print(f"\nTrain Q/A matching:")
print(f"Questions without answers: {len(set(q_dict.keys()) - set(a_dict.keys()))}")
print(f"Answers without questions: {len(set(a_dict.keys()) - set(q_dict.keys()))}")

# Types of answers in train
answer_types = Counter()
for a in train_a:
    val = a[1].get("answer")
    if val is None:
        answer_types["null"] += 1
    elif isinstance(val, bool):
        answer_types["bool"] += 1
    elif isinstance(val, (int, float)):
        answer_types["number"] += 1
    elif isinstance(val, str):
        answer_types["string"] += 1
    elif isinstance(val, list):
        answer_types["list"] += 1
    else:
        answer_types[type(val).__name__] += 1

print(f"\nTrain Answer types: {dict(answer_types)}")
