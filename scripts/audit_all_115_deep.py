import os
import sys
import json
import sqlite3
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

with open('data/public_test/questions.jsonl', 'r', encoding='utf-8') as f:
    questions = {json.loads(line)['id']: json.loads(line) for line in f}

with open('submissions/v2_0/submission.jsonl', 'r', encoding='utf-8') as f:
    v20 = {json.loads(line)['id']: json.loads(line) for line in f}

with open('submissions/v2_6/submission.jsonl', 'r', encoding='utf-8') as f:
    v26 = {json.loads(line)['id']: json.loads(line) for line in f}

with open('submissions/v3_0/submission.jsonl', 'r', encoding='utf-8') as f:
    v30 = {json.loads(line)['id']: json.loads(line) for line in f}

sub_115 = [s for s in v30.values() if s.get('type') != 'abstain']
print(f"Total non-abstain in V3.0: {len(sub_115)}")

# Let's inspect each business
rows = []
for s in sub_115:
    qid = s['id']
    q = questions.get(qid, {})
    bid = q.get('business_id', 'unknown')
    text = q.get('question', '')
    as_of = q.get('as_of_date', '')
    val30 = s.get('answer')
    
    r26 = v26.get(qid, {})
    val26 = r26.get('answer', r26.get('value'))
    
    r20 = v20.get(qid, {})
    val20 = r20.get('answer', r20.get('value'))
    
    rows.append({
        'qid': qid,
        'bid': bid,
        'as_of': as_of,
        'text': text,
        'val30': val30,
        'val26': val26,
        'val20': val20,
        'changed_26_30': val30 != val26
    })

df = pd.DataFrame(rows)
print("\nCount by business_id:")
print(df['bid'].value_counts())

print("\nChanged between V2.6 and V3.0:")
changed = df[df['changed_26_30']]
for idx, r in changed.iterrows():
    print(f"[{r['bid']}] {r['qid']} | 2.6: {r['val26']} -> 3.0: {r['val30']} | {r['text'][:50]}")
