import json
import re
import sys
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

with open("train/train/questions.jsonl", encoding="utf-8") as f:
    questions = [json.loads(line) for line in f]

with open("train/train/answers.jsonl", encoding="utf-8") as f:
    answers = {json.loads(line)["id"]: json.loads(line) for line in f}

# Let's inspect answer types correlated with question keywords
type_samples = defaultdict(list)
for q in questions:
    a = answers[q["id"]]
    atype = a.get("type")
    type_samples[atype].append((q["question"], a.get("answer")))

print("=== SAMPLE QUESTIONS PER ANSWER TYPE ===")
for t, slist in type_samples.items():
    print(f"\n--- Type: {t} (Total: {len(slist)}) ---")
    for q_text, ans_val in slist[:4]:
        print(f"  Q: {q_text[:90]} | A: {ans_val}")
