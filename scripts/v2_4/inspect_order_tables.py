# -*- coding: utf-8 -*-
"""
Inspect columns, order statuses, keys, and dates in dev_006 and dev_010 order tables
"""
import sys
import sqlite3
import csv
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")

# 1. dev_006
conn6 = sqlite3.connect("file:public_test/public_test/data/dev_006/pos.sqlite?mode=ro", uri=True)
cur6 = conn6.cursor()

print("--- dev_006 [don_hang] columns ---")
cur6.execute("PRAGMA table_info([don_hang])")
for c in cur6.fetchall():
    print(f"  {c[1]:<20} {c[2]}")

print("\n--- dev_006 [don_hang] statuses ---")
# Check status column name
cur6.execute("SELECT name FROM PRAGMA_TABLE_INFO('don_hang')")
cols6 = [r[0] for r in cur6.fetchall()]
for c in cols6:
    if any(k in c.lower() for k in ["trang_thai", "status", "xu_ly"]):
        cur6.execute(f"SELECT [{c}], COUNT(*) FROM [don_hang] GROUP BY [{c}]")
        print(f"Status column [{c}]:")
        for r in cur6.fetchall():
            print(f"  {r[0]}: {r[1]}")

print("\n--- dev_006 [chi_tiet_don] columns ---")
cur6.execute("PRAGMA table_info([chi_tiet_don])")
for c in cur6.fetchall():
    print(f"  {c[1]:<20} {c[2]}")

# 2. dev_010
print("\n--- dev_010 [don_hang.csv] statuses ---")
with open("public_test/public_test/data/dev_010/don_hang.csv", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    statuses = Counter(r["Xử lý"] for r in reader)
    print("Status values (Xử lý):")
    for k, v in statuses.items():
        print(f"  {k}: {v}")

print("\n--- dev_010 [chi_tiet_don.csv] columns ---")
with open("public_test/public_test/data/dev_010/chi_tiet_don.csv", encoding="utf-8-sig") as f:
    reader = csv.reader(f)
    header = next(reader)
    print("chi_tiet_don header:", header)
