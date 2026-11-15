import sys
import json
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

# Load V2.6 audit
df_audit = pd.read_csv("reports/v2_6/ANSWER_BY_ANSWER_AUDIT.csv")
print(f"Total rows in V2.6 audit: {len(df_audit)}")
print("\nBreakdown by store:")
print(df_audit["business_id"].value_counts())
print("\nBreakdown by phase:")
print(df_audit["provenance_phase"].value_counts())
print("\nBreakdown by answer_type:")
print(df_audit["answer_type"].value_counts())
