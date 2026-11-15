# -*- coding: utf-8 -*-
import sys
import csv

sys.stdout.reconfigure(encoding="utf-8")

VERIFIED_16 = {
    "q_08f075b54698", "q_8fef6f1e6ff0", "q_625ec1abde64", "q_b3c5bd56d757",
    "q_b963dcade0d3", "q_4f77d67fdf9c", "q_18b0cb2e9c4c", "q_b723bbe29e20",
    "q_585664a97754", "q_b2bbe9c1e9fc", "q_dec759a2f085", "q_9b5377726889",
    "q_02feb595d6b7", "q_617cccfd98d1", "q_6cd986ac9717", "q_cc69cb411f24"
}

tax_file = "reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv"
rows = list(csv.DictReader(open(tax_file, encoding="utf-8-sig")))
wp1_rows = [r for r in rows if r["feasibility"] == "FEASIBLE_EXISTING_SCHEMA"]

rem = [r for r in wp1_rows if r["question_id"] not in VERIFIED_16]
print(f"Remaining WP1 candidates: {len(rem)}")
for r in rem[:25]:
    print(f"[{r['question_id']}] ({r['business_id']}): {r['question']}")
