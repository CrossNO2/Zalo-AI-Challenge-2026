# -*- coding: utf-8 -*-
import sys
import csv
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")

with open("public_test/public_test/data/dev_010/don_hang.csv", encoding="utf-8-sig") as f:
    reader = list(csv.DictReader(f))

print(f"Total rows in dev_010 don_hang.csv: {len(reader)}")

# Check duplicate 'Số CT'
ct_counts = Counter(r["Số CT"] for r in reader)
dups = {ct: c for ct, c in ct_counts.items() if c > 1}
print(f"Duplicate 'Số CT' count: {len(dups)}")
for ct, c in list(dups.items())[:5]:
    dup_rows = [r for r in reader if r["Số CT"] == ct]
    print(f"\nDuplicate [{ct}] ({c} rows):")
    for dr in dup_rows:
        print(" ", dr)
