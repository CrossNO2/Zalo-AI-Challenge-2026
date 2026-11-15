# -*- coding: utf-8 -*-
"""
Deep Question-by-Question Analysis of all 108 WP1 candidate questions
Produces reports/v2_3/WP1_QUESTION_MAPPING.csv
"""
import sys
import csv
import json
import re
import sqlite3
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

tax_file = "reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv"
rows = list(csv.DictReader(open(tax_file, encoding="utf-8-sig")))
wp1_rows = [r for r in rows if r["feasibility"] == "FEASIBLE_EXISTING_SCHEMA"]

print(f"Total WP1 candidates: {len(wp1_rows)}")

# Output mapping
mapping_records = []

for r in wp1_rows:
    qid = r["question_id"]
    bid = r["business_id"]
    qtext = r["question"]
    as_of = r["as_of_date"]
    intent = r["intent"]
    
    # Determine expected answer type
    # If asking for revenue, amount, or count -> number
    # If asking for top product or person -> text/string? Wait! Does the competition accept string answers or only number/date/abstain?
    # LET'S CHECK RULEBOOK AND SUBMISSION SCHEMA!
    mapping_records.append({
        "question_id": qid,
        "business_id": bid,
        "question": qtext,
        "as_of_date": as_of,
        "intent": intent
    })

print("Mapped", len(mapping_records), "records.")
