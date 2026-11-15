import os
import sys
import pandas as pd
import openpyxl
import re
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

def parse_money(val):
    if pd.isna(val) or val is None: return 0.0
    s = str(val).strip().lower().replace("d", "").replace("đ", "").strip()
    if 'tr' in s:
        m = re.match(r"^(\d+(?:[.,]\d+)?)\s*tr\s*(\d+)?$", s)
        if m:
            tr = float(m.group(1).replace(",", "."))
            rest = float(m.group(2)) if m.group(2) else 0.0
            return tr * 1000000.0 + rest * 1000.0
    if 'k' in s:
        return float(s.replace("k", "").strip().replace(",", ".")) * 1000.0
    s = s.replace(".", "").replace(",", "").replace(" ", "").strip()
    try: return float(s)
    except: return 0.0

def parse_date(val):
    if pd.isna(val) or val is None: return None
    if isinstance(val, (datetime, pd.Timestamp)):
        return val.strftime("%Y-%m-%d")
    s = str(val).strip()
    m1 = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})$", s)
    if m1:
        return f"{int(m1.group(3)):04d}-{int(m1.group(2)):02d}-{int(m1.group(1)):02d}"
    m2 = re.match(r"^(\d{1,2})\s*thg\s*(\d{1,2})\s*(\d{4})$", s, re.IGNORECASE)
    if m2:
        return f"{int(m2.group(3)):04d}-{int(m2.group(2)):02d}-{int(m2.group(1)):02d}"
    try:
        f = float(s)
        dt = pd.to_datetime(f, unit='D', origin='1899-12-30')
        return dt.strftime("%Y-%m-%d")
    except:
        pass
    return None

p_sx = "data/public_test/data/dev_012/SoSuaXe.xlsx"
df_sx_t10_25 = pd.read_excel(p_sx, sheet_name="T10-2025", header=1)
df_sx_t10_25['clean_date'] = df_sx_t10_25['Ngày'].apply(parse_date)
df_sx_t10_25['clean_tien'] = df_sx_t10_25['Tiền'].apply(parse_money)

print("Rows where clean_date == '2025-10-04':")
matched_4 = df_sx_t10_25[df_sx_t10_25['clean_date'] == "2025-10-04"]
print(matched_4[['Ngày', 'Xe', 'Tiền', 'clean_tien']])
print(f"Total matched for 2025-10-04: {matched_4['clean_tien'].sum():,}")

# What rows were actually on 4/10 but got a different clean_date?
print("\nUnique clean_date values in T10-2025:")
print(df_sx_t10_25['clean_date'].value_counts().head(20))
print("\nRows where clean_date is None:")
print(df_sx_t10_25[df_sx_t10_25['clean_date'].isna()][['Ngày', 'Xe', 'Tiền']].head(10))
print(f"Total None clean_date rows: {df_sx_t10_25['clean_date'].isna().sum()}")
