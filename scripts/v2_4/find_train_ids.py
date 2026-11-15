import sys, json
sys.stdout.reconfigure(encoding='utf-8')
with open('train/train/questions.jsonl', encoding='utf-8') as f:
    qs = [json.loads(line) for line in f]

bad_ids = ['q_9329bc0195eb', 'q_924ebf4ad1c5', 'q_763bf45d2822', 'q_a727c62bb1e1', 'q_be87e078ba19', 'q_beeb549dd43e', 'q_ddcbf026a7f8', 'q_8422709eeb7b', 'q_f0896eb97914']

for q in qs:
    if q['id'] in bad_ids:
        print(f"FOUND IN TRAIN: ID={q['id']}, b={q['business_id']}, q={q['question']}")
