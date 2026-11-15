import os
import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

d4_path = "data/public_test/data/dev_004"
print("dev_004 files:", os.listdir(d4_path))
# Let's inspect raw dev_004 files
for f in os.listdir(d4_path):
    if f.endswith('.xlsx'):
        xl = pd.ExcelFile(os.path.join(d4_path, f))
        print(f"File {f} sheets:", xl.sheet_names)
        df = pd.read_excel(os.path.join(d4_path, f), sheet_name=0)
        print(f"Top columns in {f}:", list(df.columns)[:5])
