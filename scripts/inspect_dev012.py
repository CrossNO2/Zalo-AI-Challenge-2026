import os
import sys
import json
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

with open('data/public_test/questions.jsonl', 'r', encoding='utf-8') as f:
    questions = {json.loads(line)['id']: json.loads(line) for line in f}

with open('submissions/v3_0/submission.jsonl', 'r', encoding='utf-8') as f:
    v30 = {json.loads(line)['id']: json.loads(line) for line in f}

d12_qids = [qid for qid, s in v30.items() if s.get('type') != 'abstain' and questions.get(qid, {}).get('business_id') == 'dev_012']

print(f"Total dev_012 substantive questions: {len(d12_qids)}")

# Load dev_012 raw excel
excel_path = 'data/public_test/data/dev_012/SoSuaXe.xlsx'
xl = pd.ExcelFile(excel_path)
print("dev_012 sheets:", xl.sheet_names)

df_raw = pd.read_excel(excel_path, sheet_name=0)
print("dev_012 columns:", list(df_raw.columns)[:10])
print(df_raw.head(5))

for qid in d12_qids:
    q = questions[qid]
    sub_val = v30[qid]['answer']
    print(f"[{qid}] as_of: {q['as_of_date']} | sub: {sub_val} | text: {q['question']}")
