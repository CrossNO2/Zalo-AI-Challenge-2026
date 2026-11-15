import sys, json, re

sys.stdout.reconfigure(encoding='utf-8')

with open('public_test/public_test/questions.jsonl', encoding='utf-8') as f:
    qs = [json.loads(line) for line in f]

for b in ['dev_006', 'dev_010']:
    print(f"\n==================== {b} ====================")
    b_qs = [q for q in qs if q['business_id'] == b]
    for q in b_qs:
        text = q['question']
        qid = q['id']
        as_of = q['as_of_date']
        # Check patterns for single-number / count / revenue
        # e.g., canceled, orders, revenue, sales, quantity
        print(f"[{qid}] ({as_of}): {text}")
