import os
import sys
import json
import sqlite3
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

with open('data/public_test/questions.jsonl', 'r', encoding='utf-8') as f:
    questions = {json.loads(line)['id']: json.loads(line) for line in f}

with open('submissions/v3_0/submission.jsonl', 'r', encoding='utf-8') as f:
    v30 = {json.loads(line)['id']: json.loads(line) for line in f}

sub_115 = [s for s in v30.values() if s.get('type') != 'abstain']

by_bid = {}
for s in sub_115:
    qid = s['id']
    q = questions[qid]
    bid = q['business_id']
    if bid not in by_bid:
        by_bid[bid] = []
    by_bid[bid].append((qid, q['as_of_date'], s['answer'], q['question']))

for bid in sorted(by_bid.keys()):
    print(f"\n==================== {bid} ({len(by_bid[bid])} questions) ====================")
    for qid, as_of, ans, text in by_bid[bid]:
        print(f"[{qid}] as_of: {as_of} | ans: {ans} | {text}")
