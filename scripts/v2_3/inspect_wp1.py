# -*- coding: utf-8 -*-
"""
Inspect the 108 WP1 candidate questions from ABSTAIN_QUESTION_TAXONOMY.csv
"""
import sys
import csv
import json
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

tax_file = "reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv"
rows = list(csv.DictReader(open(tax_file, encoding="utf-8-sig")))

wp1_rows = [r for r in rows if r["feasibility"] == "FEASIBLE_EXISTING_SCHEMA"]
print(f"Total WP1 candidates: {len(wp1_rows)}")

store_counts = Counter(r["business_id"] for r in wp1_rows)
intent_counts = Counter(r["intent"] for r in wp1_rows)
store_intent = defaultdict(Counter)
for r in wp1_rows:
    store_intent[r["business_id"]][r["intent"]] += 1

print("\nStore counts:")
for s, c in store_counts.most_common():
    print(f"  {s}: {c}")

print("\nIntent counts:")
for i, c in intent_counts.most_common():
    print(f"  {i}: {c}")

print("\nStore x Intent:")
for s in sorted(store_intent.keys()):
    print(f"  {s}: {dict(store_intent[s])}")
