import os
import sys
import json
import sqlite3
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

with open('data/public_test/questions.jsonl', 'r', encoding='utf-8') as f:
    sample = json.loads(f.readline())
    print("Sample question keys:", list(sample.keys()))
    id_key = 'id' if 'id' in sample else 'question_id'

with open('data/public_test/questions.jsonl', 'r', encoding='utf-8') as f:
    questions = {json.loads(line)[id_key]: json.loads(line) for line in f}

wp1_ids = ['q_02feb595d6b7', 'q_08f075b54698', 'q_18b0cb2e9c4c', 'q_4f77d67fdf9c', 
           'q_585664a97754', 'q_617cccfd98d1', 'q_625ec1abde64', 'q_6cd986ac9717', 
           'q_8fef6f1e6ff0', 'q_9b5377726889', 'q_b2bbe9c1e9fc', 'q_b3c5bd56d757', 
           'q_b723bbe29e20', 'q_b963dcade0d3', 'q_cc69cb411f24', 'q_dec759a2f085']

for qid in wp1_ids:
    q = questions.get(qid, {})
    bid = q.get('business_id')
    as_of = q.get('as_of_date')
    text = q.get('question')
    print(f"{qid} | {bid} | as_of: {as_of} | {text}")
