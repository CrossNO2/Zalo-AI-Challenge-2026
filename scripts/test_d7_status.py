import pandas as pd
import sys
sys.stdout.reconfigure(encoding="utf-8")

df = pd.read_csv("public_test/public_test/data/dev_007/chi_tiet_hoa_don.csv", low_memory=False)
clean = df[df['Mã bill'].notna() & df['Mã bill'].astype(str).str.startswith("ORD")]
print("Unique 'Tiến độ' in dev_007:")
print(clean['Tiến độ'].value_counts(dropna=False))
