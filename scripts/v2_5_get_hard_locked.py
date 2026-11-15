import pandas as pd
df_tax = pd.read_csv("reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv")
hard_locked = df_tax[df_tax['feasibility'] == 'MISSING_SOURCE_DATA']
print("13 Hard-locked questions in taxonomy:")
for idx, r in hard_locked.iterrows():
    print(r['question_id'], r['business_id'])
