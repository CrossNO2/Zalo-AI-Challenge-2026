import sys, json
sys.stdout.reconfigure(encoding='utf-8')
with open('public_test/public_test/questions.jsonl', encoding='utf-8') as f:
    qs = [json.loads(line) for line in f]

targets = [
    ('Hôm nay doanh thu', 'dev_006'),
    ('210.000', 'dev_006'),
    ('170.000', 'dev_006'),
    ('huỷ', 'dev_010'),
    ('127.000', 'dev_010'),
    ('72.000', 'dev_010'),
    ('Doanh thu hôm nay', 'dev_010'),
    ('5/25', 'dev_010'),
]

for q in qs:
    text = q['question']
    as_of = q['as_of_date']
    b = q['business_id']
    qid = q['id']
    for kw, target_b in targets:
        if b == target_b and kw.lower() in text.lower():
            print(f"Match [{kw} | {target_b}]: ID={qid}, as_of={as_of}, q={text}")
