import os
import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

df_v26_audit = pd.read_csv('reports/post_submission_forensic/ANSWER_AUDIT.csv')
print("Columns in V2.6 post_forensic ANSWER_AUDIT.csv:")
print(list(df_v26_audit.columns))
print("\nRisk factor value counts in V2.6 forensic:")
print(df_v26_audit['primary_risk_factor'].value_counts())
print("\nForensic verdict counts:")
print(df_v26_audit['forensic_verdict'].value_counts())
