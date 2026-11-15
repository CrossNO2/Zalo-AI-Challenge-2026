import sys
import json
from pathlib import Path
from collections import Counter

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

with open(REPO_ROOT / "public_test" / "public_test" / "questions.jsonl", "r", encoding="utf-8") as f:
    test_q = [json.loads(line) for line in f if line.strip()]

with open(REPO_ROOT / "train" / "train" / "questions.jsonl", "r", encoding="utf-8") as f:
    train_q = [json.loads(line) for line in f if line.strip()]

with open(REPO_ROOT / "data" / "ml" / "golden_dataset_approved.jsonl", "r", encoding="utf-8") as f:
    golden_q = [json.loads(line) for line in f if line.strip()]

test_text_map = {}
for q in test_q:
    t = q["question"].strip().lower()
    test_text_map.setdefault(t, []).append(q)

train_text_map = {}
for q in train_q:
    t = q["question"].strip().lower()
    train_text_map.setdefault(t, []).append(q)

golden_text_map = {}
for q in golden_q:
    t = q["question"].strip().lower()
    golden_text_map.setdefault(t, []).append(q)

print(f"Total distinct question texts in test: {len(test_text_map)}")
print(f"Total distinct question texts in train: {len(train_text_map)}")
print(f"Total distinct question texts in golden: {len(golden_text_map)}")

overlap_test_train = set(test_text_map.keys()).intersection(set(train_text_map.keys()))
print(f"\nExact text overlap count between train and test: {len(overlap_test_train)}")
for t in list(overlap_test_train)[:15]:
    test_biz = list(set(x["business_id"] for x in test_text_map[t]))
    train_biz = list(set(x["business_id"] for x in train_text_map[t]))
    print(f"  Text: '{t}'")
    print(f"    In test businesses: {test_biz}")
    print(f"    In train businesses: {train_biz}")

overlap_test_golden = set(test_text_map.keys()).intersection(set(golden_text_map.keys()))
print(f"\nExact text overlap count between golden and test: {len(overlap_test_golden)}")
for t in list(overlap_test_golden)[:15]:
    test_biz = list(set(x["business_id"] for x in test_text_map[t]))
    gold_biz = list(set(x["business_id"] for x in golden_text_map[t]))
    print(f"  Text: '{t}'")
    print(f"    In test businesses: {test_biz}")
    print(f"    In golden businesses: {gold_biz}")
