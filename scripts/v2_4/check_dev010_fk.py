# -*- coding: utf-8 -*-
import sys
import csv

sys.stdout.reconfigure(encoding="utf-8")

with open("public_test/public_test/data/dev_010/don_hang.csv", encoding="utf-8-sig") as f:
    orders = {r["Số CT"]: r for r in csv.DictReader(f) if str(r["Số CT"]).startswith("ORD")}

with open("public_test/public_test/data/dev_010/chi_tiet_don.csv", encoding="utf-8-sig") as f:
    details = list(csv.DictReader(f))

print(f"Total details rows: {len(details)}")
bills_in_details = {r["Mã bill"] for r in details}
print(f"Distinct bills in details: {len(bills_in_details)}")
unmatched = [b for b in bills_in_details if b not in orders]
print(f"Unmatched bills in orders: {len(unmatched)}")
