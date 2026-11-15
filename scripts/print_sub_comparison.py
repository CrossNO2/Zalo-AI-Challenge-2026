import pandas as pd
import sys
sys.stdout.reconfigure(encoding="utf-8")

df = pd.read_csv("reports/post_submission_forensic/SUBMISSION_HASH_COMPARISON.csv")
print(df.to_string())
