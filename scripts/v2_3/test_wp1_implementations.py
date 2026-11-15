# -*- coding: utf-8 -*-
"""
Test WP1 questions against Silver tables and Raw sources
"""
import sys
import csv
import json
import re
import sqlite3
import openpyxl
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")

db_path = "data/v2_1/canonical_v2_1.db"
conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
cur = conn.cursor()

tax_file = "reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv"
rows = list(csv.DictReader(open(tax_file, encoding="utf-8-sig")))
wp1_rows = [r for r in rows if r["feasibility"] == "FEASIBLE_EXISTING_SCHEMA"]

print(f"Total WP1 rows: {len(wp1_rows)}")

# Let's inspect each WP1 question and see what it asks:
for r in wp1_rows:
    q = r["question"]
    bid = r["business_id"]
    qid = r["question_id"]
    as_of = r["as_of_date"]
    print(f"[{qid}] ({bid}) as_of={as_of}: {q}")
