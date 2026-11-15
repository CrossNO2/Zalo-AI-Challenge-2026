import pandas as pd
import json

df = pd.read_csv("reports/v2_6/ANSWER_BY_ANSWER_AUDIT.csv")
print("Null answers in ANSWER_BY_ANSWER_AUDIT.csv:")
nulls = df[df["submitted_answer"].isna()]
print(len(nulls))
for idx, r in nulls.iterrows():
    print(r["question_id"], r["provenance_phase"], r["verification_status"])
