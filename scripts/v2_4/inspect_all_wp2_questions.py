import sys, json, csv
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

with open('public_test/public_test/questions.jsonl', encoding='utf-8') as f:
    qs = [json.loads(line) for line in f]

d6_qs = [q for q in qs if q['business_id'] == 'dev_006']
d10_qs = [q for q in qs if q['business_id'] == 'dev_010']

print(f"dev_006 questions: {len(d6_qs)}")
print(f"dev_010 questions: {len(d10_qs)}")

# Let's inspect dev_006 questions
print("\n=== DEV_006 QUESTIONS ===")
for q in d6_qs:
    print(f"[{q['id']}] as_of={q['as_of_date']}: {q['question']}")

print("\n=== DEV_010 QUESTIONS ===")
for q in d10_qs:
    print(f"[{q['id']}] as_of={q['as_of_date']}: {q['question']}")
