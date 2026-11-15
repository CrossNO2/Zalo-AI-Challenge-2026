# -*- coding: utf-8 -*-
"""
Reconciliation of V2.2 Abstain Taxonomy Coverage
Generates reports/v2_3/V2_2_COVERAGE_RECONCILIATION.md
"""
import sys
import csv
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

tax_file = "reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv"
rows = list(csv.DictReader(open(tax_file, encoding="utf-8-sig")))

print(f"Total rows in taxonomy: {len(rows)}")
unique_ids = {r["question_id"] for r in rows}
print(f"Unique question IDs: {len(unique_ids)}")
assert len(rows) == 976 and len(unique_ids) == 976

# Analyze original V2.2 reported numbers:
# WP1 (reported as FEASIBLE_EXISTING_SCHEMA): 108 questions across dev_001, dev_002, dev_004, dev_005
# WP2 (reported as dev_006 + dev_010): 111 + 59 = 170
# WP3 (reported as dev_007 + dev_008): 60 + 99 = 159
# WP4 (reported as dev_012 + dev_014): 50 + 63 = 113
# WP5 (reported as dev_003 + dev_011 + dev_013): 129 + 40 + 57 = 226
# Hard locked: 13
# Sum of reported WP1..WP5 + 13 = 108 + 170 + 159 + 113 + 226 + 13 = 789
# 976 - 789 = 187 questions!

# Let's inspect overlap between WP2..WP5 and Hard-locked:
hl_ids = {r["question_id"] for r in rows if r["feasibility"] == "MISSING_SOURCE_DATA"}
print(f"Total hard locked: {len(hl_ids)}")
hl_by_store = Counter(r["business_id"] for r in rows if r["question_id"] in hl_ids)
print(f"Hard locked by store: {dict(hl_by_store)}")
# dev_001: 4, dev_005: 4, dev_007: 1, dev_008: 1, dev_010: 1, dev_012: 1, dev_013: 1

# Overlap between store-based WP2-WP5 and hard locked:
# WP2 (dev_006, dev_010) contains dev_010 hard-locked (1)
# WP3 (dev_007, dev_008) contains dev_007 (1) + dev_008 (1) = 2
# WP4 (dev_012, dev_014) contains dev_012 hard-locked (1)
# WP5 (dev_003, dev_011, dev_013) contains dev_013 hard-locked (1)
# Total store-based WP2-WP5 overlapping with hard locked = 1 + 2 + 1 + 1 = 5 questions!

# Now let's inspect the remaining stores: dev_001, dev_002, dev_004, dev_005.
# Total questions in these 4 stores:
existing_store_rows = [r for r in rows if r["business_id"] in ["dev_001", "dev_002", "dev_004", "dev_005"]]
print(f"Total questions in dev_001, dev_002, dev_004, dev_005: {len(existing_store_rows)}")
# 84 + 41 + 96 + 87 = 308 questions.

# Of these 308 questions:
# - 108 were marked FEASIBLE_EXISTING_SCHEMA (this was called WP1 in V2.2 report).
# - 8 were hard-locked (dev_001: 4, dev_005: 4).
# - 308 - 108 - 8 = 192 questions!
# In V2.2 report, WP1 was defined narrowly as the 108 FEASIBLE_EXISTING_SCHEMA questions,
# whereas WP2..WP5 were defined by store ID (all questions for those stores)!
# Thus, the 192 non-WP1 questions in dev_001, dev_002, dev_004, dev_005 were NOT assigned
# to ANY work package in the V2.2 table!
# And since 5 hard-locked questions were double-counted in WP2..WP5,
# the unassigned gap was 192 - 5 = 187 questions!

print("\n--- EXACT DISPOSITION ASSIGNMENT ---")
# Now let's define the primary disposition for EVERY question cleanly and mutually exclusively:
# 1. HARD_LOCKED_ABSTAIN: 13 questions (MISSING_SOURCE_DATA / subjective)
# 2. NEEDS_CLARIFICATION: Questions with FEASIBLE_WITH_BUSINESS_RULE_CLARIFICATION (e.g. debt, profit)
# 3. WP1: Candidates in dev_001, dev_002, dev_004, dev_005 with FEASIBLE_EXISTING_SCHEMA (108)
# 4. OTHER_UNSUPPORTED (in dev_001, 002, 004, 005): remaining questions requiring complex schema extensions/unsupported
# 5. WP2: dev_006, dev_010 (excluding hard locked and clarification)
# 6. WP3: dev_007, dev_008 (excluding hard locked and clarification)
# 7. WP4: dev_012, dev_014 (excluding hard locked and clarification)
# 8. WP5: dev_003, dev_011, dev_013 (excluding hard locked and clarification)

dispositions = {}
for r in rows:
    qid = r["question_id"]
    bid = r["business_id"]
    feas = r["feasibility"]
    
    if feas == "MISSING_SOURCE_DATA":
        dispositions[qid] = "HARD_LOCKED_ABSTAIN"
    elif feas == "FEASIBLE_WITH_BUSINESS_RULE_CLARIFICATION":
        dispositions[qid] = "NEEDS_CLARIFICATION"
    elif feas == "FEASIBLE_EXISTING_SCHEMA":
        dispositions[qid] = "WP1"
    elif bid in ["dev_001", "dev_002", "dev_004", "dev_005"]:
        dispositions[qid] = "OTHER_UNSUPPORTED"
    elif bid in ["dev_006", "dev_010"]:
        dispositions[qid] = "WP2"
    elif bid in ["dev_007", "dev_008"]:
        dispositions[qid] = "WP3"
    elif bid in ["dev_012", "dev_014"]:
        dispositions[qid] = "WP4"
    elif bid in ["dev_003", "dev_011", "dev_013"]:
        dispositions[qid] = "WP5"
    else:
        dispositions[qid] = "OTHER_UNSUPPORTED"

disp_counts = Counter(dispositions.values())
print("\nMutually exclusive disposition counts:")
for k, v in disp_counts.most_common():
    print(f"  {k:<25}: {v}")

print(f"Total across all dispositions: {sum(disp_counts.values())}")
assert sum(disp_counts.values()) == 976
