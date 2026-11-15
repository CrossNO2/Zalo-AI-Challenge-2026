import os
import sys
import json
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

df = pd.read_csv("reports/v2_6/ANSWER_BY_ANSWER_AUDIT.csv")

# Let's inspect the questions by shop
for shop in ["dev_001", "dev_002", "dev_004", "dev_005", "dev_006", "dev_007", "dev_008", "dev_009", "dev_010", "dev_012", "dev_014"]:
    df_shop = df[df["business_id"] == shop]
    print(f"=== {shop} (Total: {len(df_shop)}) ===")
    for idx, r in df_shop.iterrows():
        print(f"  [{r['question_id']}] ({r['answer_type']}) ans={r['submitted_answer']} | {r['question_text'][:80]}")
