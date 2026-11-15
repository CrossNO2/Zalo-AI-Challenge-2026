# -*- coding: utf-8 -*-
import sys
import csv

sys.stdout.reconfigure(encoding="utf-8")

tax_file = "reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv"
rows = list(csv.DictReader(open(tax_file, encoding="utf-8-sig")))
wp1_rows = [r for r in rows if r["feasibility"] == "FEASIBLE_EXISTING_SCHEMA"]

for r in wp1_rows:
    print(f"[{r['question_id']}] ({r['business_id']}) [{r['intent']}]: {r['question']}")
