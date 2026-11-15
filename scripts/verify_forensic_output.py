import os
import sys
import pandas as pd
import json

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

df = pd.read_csv("reports/v3_0_forensic/ALL_115_ANSWER_AUDIT.csv")
print("Total rows:", len(df))
print("Columns:", list(df.columns))
print("Validation Status counts:", df["validation_status"].value_counts().to_dict())
print("Null counts:", df.isna().sum().to_dict())

with open("reports/v3_0_forensic/REPRODUCIBILITY_MANIFEST.json", "r", encoding="utf-8") as f:
    manifest = json.load(f)

print("Manifest score summary:", manifest["official_score"])
