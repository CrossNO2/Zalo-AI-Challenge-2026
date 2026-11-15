import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
df_d7 = pd.read_csv("public_test/public_test/data/dev_007/chi_tiet_hoa_don.csv", low_memory=False)
clean = df_d7[df_d7['Mã bill'].notna() & df_d7['Mã bill'].astype(str).str.startswith("ORD")]

print("Sample Mặt hàng in dev_007:")
print(clean['Mặt hàng'].dropna().unique()[:10])

print("\nSample Phân loại in dev_007:")
print(clean['Phân loại'].dropna().unique()[:10])

# Check if 'Sụn gà' or 'Trứng chiên' exists
print("\nContains 'Sụn gà':", [x for x in clean['Mặt hàng'].dropna().unique() if 'Sụn' in str(x) or 'sụn' in str(x)])
print("Contains 'Trứng':", [x for x in clean['Mặt hàng'].dropna().unique() if 'Trứng' in str(x) or 'trứng' in str(x)])
print("Contains 'Special':", [x for x in clean['Mặt hàng'].dropna().unique() if 'Special' in str(x) or 'special' in str(x)])
print("Contains 'gỏi':", [x for x in clean['Phân loại'].dropna().unique() if 'gỏi' in str(x).lower()])

