import openpyxl
import pandas as pd
import sys
import re

sys.stdout.reconfigure(encoding="utf-8")

def parse_money(val):
    if pd.isna(val) or val is None: return 0.0
    s = str(val).strip().lower().replace("đ", "").replace("d", "").strip()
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

wb = openpyxl.load_workbook("public_test/public_test/data/dev_012/SoSuaXe.xlsx", read_only=True)

# 1. q_79b2abb21862: 2025-10-04 (yesterday of 2025-10-05)
ws = wb["T10-2025"]
rows_1004 = []
for r in ws.iter_rows(values_only=True):
    if r and len(r) >= 5 and str(r[0]).strip().startswith(("04/10/2025", "4/10/2025", "4 thg 10", "04 thg 10")):
        rows_1004.append(r)
print("Rows on 2025-10-04 (q_79b2abb21862):", len(rows_1004))
sum_1004 = sum(parse_money(r[4]) for r in rows_1004)
print("Sum on 2025-10-04:", sum_1004)

# 2. q_78126a171991: 2025-10-17 (today of 2025-10-17)
rows_1017 = []
for r in ws.iter_rows(values_only=True):
    if r and len(r) >= 5 and str(r[0]).strip().startswith(("17/10/2025", "17 thg 10")):
        rows_1017.append(r)
print("\nRows on 2025-10-17 (q_78126a171991):", len(rows_1017))
sum_1017 = sum(parse_money(r[4]) for r in rows_1017)
print("Sum on 2025-10-17:", sum_1017)

# 3. q_40a6843b2c37: 2025-11-05 (yesterday of 2025-11-06)
ws_11 = wb["T11-2025"]
rows_1105 = []
for r in ws_11.iter_rows(values_only=True):
    if r and len(r) >= 5 and str(r[0]).strip().startswith(("05/11/2025", "5/11/2025", "5 thg 11", "05 thg 11")):
        rows_1105.append(r)
print("\nRows on 2025-11-05 (q_40a6843b2c37):", len(rows_1105))
sum_1105 = sum(parse_money(r[4]) for r in rows_1105)
print("Sum on 2025-11-05:", sum_1105)
