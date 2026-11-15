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

# Check dev_007 and dev_008
print("=== CHECKING DEV_007 QUESTIONS ===")
d7_path = "data/public_test/data/dev_007"
df_d7_items = pd.read_csv(os.path.join(d7_path, "chi_tiet_hoa_don.csv"))
print("dev_007 chi_tiet_hoa_don cols:", list(df_d7_items.columns))
print("Sample dev_007 rows:")
print(df_d7_items.head(3))

# Check dev_007 order table if exists
for f in os.listdir(d7_path):
    print(" dev_007 file:", f)

