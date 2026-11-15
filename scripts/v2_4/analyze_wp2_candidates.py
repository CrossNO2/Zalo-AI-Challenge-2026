# -*- coding: utf-8 -*-
"""
Inspect and categorize all 151 WP2 candidate questions (dev_006 and dev_010)
"""
import sys
import csv
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

tax_file = "reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv"
rows = list(csv.DictReader(open(tax_file, encoding="utf-8-sig")))

wp2_rows = []
for r in rows:
    bid = r["business_id"]
    feas = r["feasibility"]
    if bid in ["dev_006", "dev_010"] and feas not in ["MISSING_SOURCE_DATA", "FEASIBLE_WITH_BUSINESS_RULE_CLARIFICATION"]:
        wp2_rows.append(r)

print(f"Total WP2 candidate rows: {len(wp2_rows)}")
assert len(wp2_rows) == 151

# By store and intent
store_intent = defaultdict(Counter)
for r in wp2_rows:
    store_intent[r["business_id"]][r["intent"]] += 1

for s, intents in sorted(store_intent.items()):
    print(f"\nStore {s} ({sum(intents.values())} questions):")
    for i, c in intents.most_common():
        print(f"  {i:<25}: {c}")

print("\n--- SAMPLE QUESTIONS IN DEV_006 ---")
d6_sample = [r for r in wp2_rows if r["business_id"] == "dev_006"]
for r in d6_sample[:25]:
    print(f"[{r['question_id']}] as_of={r['as_of_date']}: {r['question']}")

print("\n--- SAMPLE QUESTIONS IN DEV_010 ---")
d10_sample = [r for r in wp2_rows if r["business_id"] == "dev_010"]
for r in d10_sample[:25]:
    print(f"[{r['question_id']}] as_of={r['as_of_date']}: {r['question']}")
