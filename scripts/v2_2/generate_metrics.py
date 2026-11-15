# -*- coding: utf-8 -*-
import sys
import csv
from collections import defaultdict, Counter

sys.stdout.reconfigure(encoding="utf-8")

tax_file = "reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv"
rows = list(csv.DictReader(open(tax_file, encoding="utf-8-sig")))

print(f"Total rows: {len(rows)}")

# By store and feasibility
store_feas = defaultdict(Counter)
store_intent = defaultdict(Counter)
store_time = defaultdict(Counter)

for r in rows:
    b = r["business_id"]
    store_feas[b][r["feasibility"]] += 1
    store_intent[b][r["intent"]] += 1
    store_time[b][r["time_window"]] += 1

print("\n--- STORE X FEASIBILITY ---")
stores = sorted(store_feas.keys())
feas_keys = sorted({r["feasibility"] for r in rows})
header = f"{'Store':<10}" + "".join([f"{k[:20]:<22}" for k in feas_keys]) + f"{'Total':<8}"
print(header)
print("-" * len(header))
for b in stores:
    tot = sum(store_feas[b].values())
    line = f"{b:<10}" + "".join([f"{store_feas[b][k]:<22}" for k in feas_keys]) + f"{tot:<8}"
    print(line)

print("\n--- TIME WINDOW DISTRIBUTION ---")
time_keys = sorted({r["time_window"] for r in rows})
for t in time_keys:
    cnt = sum(1 for r in rows if r["time_window"] == t)
    print(f"  {t:<15}: {cnt}")

print("\n--- TOP WORK PACKAGES ANALYSIS ---")
# 1. Existing Canonical Stores
can_count = sum(1 for r in rows if r["feasibility"] == "FEASIBLE_EXISTING_SCHEMA")
print(f"WP1: Existing Canonical Stores (dev_001, 002, 004, 005): {can_count} questions")

# 2. Clean Relational Stores (dev_006 SQLite, dev_010 CSV)
d6_cnt = len([r for r in rows if r["business_id"] == "dev_006"])
d10_cnt = len([r for r in rows if r["business_id"] == "dev_010"])
print(f"WP2: Clean Relational (dev_006 + dev_010): {d6_cnt} + {d10_cnt} = {d6_cnt + d10_cnt} questions")

# 3. Retail Stores with Known Summary Filtering (dev_007, dev_008)
d7_cnt = len([r for r in rows if r["business_id"] == "dev_007"])
d8_cnt = len([r for r in rows if r["business_id"] == "dev_008"])
print(f"WP3: Retail with Summary Row Filtering (dev_007 + dev_008): {d7_cnt} + {d8_cnt} = {d7_cnt + d8_cnt} questions")

# 4. Specialized Domain Stores (dev_012 Motor, dev_014 Electronics)
d12_cnt = len([r for r in rows if r["business_id"] == "dev_012"])
d14_cnt = len([r for r in rows if r["business_id"] == "dev_014"])
print(f"WP4: Specialized Workbooks (dev_012 + dev_014): {d12_cnt} + {d14_cnt} = {d12_cnt + d14_cnt} questions")

# 5. Food & Beverage / Multi-sheet (dev_003 Cafe, dev_011 Phone, dev_013 Mom&Baby)
d3_cnt = len([r for r in rows if r["business_id"] == "dev_003"])
d11_cnt = len([r for r in rows if r["business_id"] == "dev_011"])
d13_cnt = len([r for r in rows if r["business_id"] == "dev_013"])
print(f"WP5: High Volume Multi-sheet (dev_003, dev_011, dev_013): {d3_cnt} + {d11_cnt} + {d13_cnt} = {d3_cnt + d11_cnt + d13_cnt} questions")
