import sys
import json

sys.stdout.reconfigure(encoding="utf-8")

with open("scripts/d12_questions.json", "r", encoding="utf-8") as f:
    d12_q = json.load(f)

print(f"=== DEV_012 QUESTIONS ({len(d12_q)}) ===")
for i, q in enumerate(d12_q):
    print(f"{i+1:2d}. [{q['id']}] (as_of: {q['as_of_date']}): {q['question']}")

with open("scripts/d14_questions.json", "r", encoding="utf-8") as f:
    d14_q = json.load(f)

print(f"\n=== DEV_014 QUESTIONS ({len(d14_q)}) ===")
for i, q in enumerate(d14_q):
    print(f"{i+1:2d}. [{q['id']}] (as_of: {q['as_of_date']}): {q['question']}")

