import os
import sys
import json

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

with open('data/public_test/questions.jsonl', 'r', encoding='utf-8') as f:
    questions = {json.loads(line)['id']: json.loads(line) for line in f}

qids = ['q_4df5a9b089cd', 'q_16ec75d6c8a4', 'q_08f075b54698', 'q_3d519482d665', 'q_77085d36e011', 'q_78b932b4a560']
for qid in qids:
    q = questions.get(qid, {})
    print(f"[{qid}] as_of: {q.get('as_of_date')} | text: {q.get('question')}")
