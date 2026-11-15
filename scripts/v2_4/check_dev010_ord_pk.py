# -*- coding: utf-8 -*-
import sys
import csv

sys.stdout.reconfigure(encoding="utf-8")

with open("public_test/public_test/data/dev_010/don_hang.csv", encoding="utf-8-sig") as f:
    reader = list(csv.DictReader(f))

ord_rows = [r for r in reader if str(r["Số CT"]).startswith("ORD")]
non_ord_rows = [r for r in reader if not str(r["Số CT"]).startswith("ORD")]

print(f"Total rows: {len(reader)}")
print(f"ORD rows: {len(ord_rows)}")
print(f"Non-ORD rows: {len(non_ord_rows)}")

# Check uniqueness of Số CT among ORD rows
ord_cts = [r["Số CT"] for r in ord_rows]
print(f"Distinct ORD count: {len(set(ord_cts))}")
print(f"Are all ORD rows 100% unique PK? {len(ord_cts) == len(set(ord_cts))}")

# Check status of non-ORD rows
non_ord_statuses = {r["Xử lý"] for r in non_ord_rows}
print(f"Statuses of non-ORD rows: {non_ord_statuses}")
