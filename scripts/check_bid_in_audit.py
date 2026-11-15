import pandas as pd
df = pd.read_csv("reports/v2_6/ANSWER_BY_ANSWER_AUDIT.csv")
print("Unique business_ids in csv:", df["business_id"].unique())
print("Value counts:")
print(df["business_id"].value_counts(dropna=False))
