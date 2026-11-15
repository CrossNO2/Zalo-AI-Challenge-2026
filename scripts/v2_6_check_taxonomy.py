import sys
import json
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

df_tax = pd.read_csv("reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv")
d12_tax = df_tax[df_tax['business_id'] == 'dev_012'].copy()
d14_tax = df_tax[df_tax['business_id'] == 'dev_014'].copy()

print(f"Taxonomy counts: dev_012 = {len(d12_tax)}, dev_014 = {len(d14_tax)} (Total: {len(d12_tax) + len(d14_tax)})")

# Check feasibility distribution
print("\ndev_012 feasibility:\n", d12_tax['feasibility'].value_counts())
print("\ndev_014 feasibility:\n", d14_tax['feasibility'].value_counts())

# Excluded questions:
# 1 dev_012 hard-lock (MISSING_SOURCE_DATA)
# 11 dev_014 needs clarification (FEASIBLE_WITH_BUSINESS_RULE_CLARIFICATION)
ex_d12 = d12_tax[d12_tax['feasibility'] == 'MISSING_SOURCE_DATA']
ex_d14 = d14_tax[d14_tax['feasibility'] == 'FEASIBLE_WITH_BUSINESS_RULE_CLARIFICATION']
print(f"\nExcluded dev_012: {len(ex_d12)} questions:")
for idx, r in ex_d12.iterrows():
    print(f"  {r['question_id']}: {r['question']}")

print(f"\nExcluded dev_014: {len(ex_d14)} questions:")
for idx, r in ex_d14.iterrows():
    print(f"  {r['question_id']}: {r['question']}")

# Candidates in scope:
cand_d12 = d12_tax[d12_tax['feasibility'] != 'MISSING_SOURCE_DATA']
cand_d14 = d14_tax[d14_tax['feasibility'] != 'FEASIBLE_WITH_BUSINESS_RULE_CLARIFICATION']
print(f"\nCandidates in scope: dev_012 = {len(cand_d12)}, dev_014 = {len(cand_d14)} -> TOTAL = {len(cand_d12) + len(cand_d14)}")

# Save question lists for dev_012 and dev_014
with open("scripts/d12_questions.json", "w", encoding="utf-8") as f:
    json.dump(d12_tax[['question_id', 'business_id', 'question', 'as_of_date']].rename(columns={'question_id': 'id'}).to_dict(orient="records"), f, indent=2, ensure_ascii=False)

with open("scripts/d14_questions.json", "w", encoding="utf-8") as f:
    json.dump(d14_tax[['question_id', 'business_id', 'question', 'as_of_date']].rename(columns={'question_id': 'id'}).to_dict(orient="records"), f, indent=2, ensure_ascii=False)

