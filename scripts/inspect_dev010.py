import sys
import csv
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

with open("public_test/public_test/data/dev_010/README.md", "r", encoding="utf-8") as f:
    print(f.read())

df10 = pd.read_csv("public_test/public_test/data/dev_010/don_hang.csv")
print("dev_010 columns:", df10.columns.tolist())
print(df10.head(3).to_dict(orient="records"))
print("\nUnique 'Xử lý' values:")
print(df10["Xử lý"].value_counts(dropna=False))
