import pandas as pd
import sys
sys.stdout.reconfigure(encoding="utf-8")

df = pd.read_csv("public_test/public_test/data/dev_007/chi_tiet_hoa_don.csv", nrows=5)
print(df.columns.tolist())
