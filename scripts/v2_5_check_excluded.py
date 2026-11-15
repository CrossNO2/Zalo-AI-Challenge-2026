import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
df_tax = pd.read_csv("reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv")
d78 = df_tax[df_tax['business_id'].isin(['dev_007', 'dev_008'])]

excluded = d78[d78['feasibility'].isin(['MISSING_SOURCE_DATA', 'FEASIBLE_WITH_BUSINESS_RULE_CLARIFICATION'])]
print(f"Total excluded: {len(excluded)}")
for idx, r in excluded.iterrows():
    print(f"- {r['question_id']} ({r['business_id']}): [{r['feasibility']}] {r['question']}")

