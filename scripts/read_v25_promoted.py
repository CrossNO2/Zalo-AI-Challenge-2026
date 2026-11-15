import os
import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

df = pd.read_csv('reports/v2_5/ANSWER_BY_ANSWER_AUDIT.csv')
print(df[df['business_id'].isin(['dev_007', 'dev_008'])][['question_id', 'business_id', 'submitted_answer', 'verification_status', 'question_text']])
