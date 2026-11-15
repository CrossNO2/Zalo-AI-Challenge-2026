import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
df_tax = pd.read_csv("reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv")
d7_tax = df_tax[df_tax['business_id'] == 'dev_007']
d8_tax = df_tax[df_tax['business_id'] == 'dev_008']

print("dev_007 feasibility:\n", d7_tax['feasibility'].value_counts())
print("\ndev_008 feasibility:\n", d8_tax['feasibility'].value_counts())
print("\ndev_007 intent:\n", d7_tax['intent'].value_counts())
print("\ndev_008 intent:\n", d8_tax['intent'].value_counts())
