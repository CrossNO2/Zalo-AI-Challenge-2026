import sys
import json

sys.stdout.reconfigure(encoding="utf-8")
with open("scripts/d8_questions.json", "r", encoding="utf-8") as f:
    d8_q = json.load(f)

print("=== ALL DEV_008 QUESTIONS ===")
for i, q in enumerate(d8_q):
    print(f"{i+1:2d}. [{q['id']}] (as_of: {q['as_of_date']}): {q['question']}")

