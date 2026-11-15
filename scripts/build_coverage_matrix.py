import os
import pandas as pd
import json

df_census = pd.read_csv("reports/v3_0/QUESTION_CENSUS.csv")

# Create coverage matrix by business ID
summary = []
for bid, group in df_census.groupby("business_id"):
    total = len(group)
    ans = sum(group["submission_type"] != "abstain")
    ab = sum(group["submission_type"] == "abstain")
    ver = sum(group["final_disposition"] == "IMPLEMENTABLE_AND_VERIFIED")
    summary.append({
        "business_id": bid,
        "total_questions": total,
        "promoted_answers": ans,
        "abstain_count": ab,
        "verified_answers": ver,
        "coverage_pct": round(ans / total * 100, 2),
        "primary_data_source": "SQLite / CSV / Excel Medallion Layer",
        "primary_blocker_if_abstain": "WP5 uncalibrated rules" if bid in ("dev_003", "dev_011", "dev_013") else "Complex multi-table join / conservative zero-risk policy"
    })

df_cov = pd.DataFrame(summary)
df_cov.to_csv("reports/v3_0/DATA_COVERAGE_MATRIX.csv", index=False)
print("Saved DATA_COVERAGE_MATRIX.csv")
print(df_cov.to_string())
