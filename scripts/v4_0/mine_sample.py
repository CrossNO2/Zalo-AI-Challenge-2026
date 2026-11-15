import json
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")

with open("train/train/questions.jsonl", encoding="utf-8") as f:
    questions = [json.loads(line) for line in f]

with open("train/train/answers.jsonl", encoding="utf-8") as f:
    answers = [json.loads(line) for line in f]

print("Total questions:", len(questions))
print("Total answers:", len(answers))

# Integrity check
q_ids = set(q["id"] for q in questions)
a_ids = set(a["id"] for a in answers)
print("Unique q_ids:", len(q_ids))
print("Unique a_ids:", len(a_ids))
print("Q - A diff:", len(q_ids - a_ids))
print("A - Q diff:", len(a_ids - q_ids))

b_counts = Counter(q["business_id"] for q in questions)
print(f"Total businesses: {len(b_counts)}")
print("Business counts min/max/sample:", min(b_counts.values()), max(b_counts.values()))

ans_types = Counter(a.get("type") for a in answers)
print("Answer types declared in answers.jsonl:", ans_types)

val_types = Counter()
for a in answers:
    ans = a.get("answer")
    if ans is None:
        val_types["null"] += 1
    elif isinstance(ans, bool):
        val_types["bool"] += 1
    elif isinstance(ans, (int, float)):
        val_types["number"] += 1
    elif isinstance(ans, list):
        val_types["list"] += 1
    elif isinstance(ans, dict):
        val_types["dict"] += 1
    elif isinstance(ans, str):
        # check if date
        import re
        if re.match(r"^\d{4}-\d{2}-\d{2}$", ans.strip()):
            val_types["date_iso"] += 1
        else:
            val_types["string"] += 1
    else:
        val_types["other"] += 1

print("Actual answer value types:", val_types)
