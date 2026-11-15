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

with open('submissions/v2_6/submission.jsonl', 'r', encoding='utf-8') as f:
    v26 = {json.loads(line)['id']: json.loads(line) for line in f}

with open('submissions/v2_0/submission.jsonl', 'r', encoding='utf-8') as f:
    v20 = {json.loads(line)['id']: json.loads(line) for line in f}

sub_115 = [s for s in v30.values() if s.get('type') != 'abstain']

print(f"Total substantive answers: {len(sub_115)}")
