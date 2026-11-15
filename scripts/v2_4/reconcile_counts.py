import sys, csv, json
sys.stdout.reconfigure(encoding="utf-8")

# 1. Read ABSTAIN_QUESTION_TAXONOMY.csv from v2_2
tax_file = "reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv"
tax_rows = list(csv.DictReader(open(tax_file, encoding="utf-8-sig")))

tax_dev6_10 = [r for r in tax_rows if r["business_id"] in ("dev_006", "dev_010")]
print(f"Total dev_006 & dev_010 in ABSTAIN_QUESTION_TAXONOMY.csv: {len(tax_dev6_10)}")

orig_151 = [r for r in tax_dev6_10 if r["feasibility"] not in ["MISSING_SOURCE_DATA", "FEASIBLE_WITH_BUSINESS_RULE_CLARIFICATION"]]
print(f"Filtered candidate set (151): {len(orig_151)}")

excluded_19 = [r for r in tax_dev6_10 if r["feasibility"] in ["MISSING_SOURCE_DATA", "FEASIBLE_WITH_BUSINESS_RULE_CLARIFICATION"]]
print(f"Excluded from 151 (19 questions): {len(excluded_19)}")

# 2. Read reports/v2_4/WP2_QUESTION_MAPPING.csv
map_file = "reports/v2_4/WP2_QUESTION_MAPPING.csv"
map_rows = list(csv.DictReader(open(map_file, encoding="utf-8-sig")))
print(f"Total rows in v2_4/WP2_QUESTION_MAPPING.csv: {len(map_rows)}")

set_orig_151 = {r["question_id"] for r in orig_151}
set_excluded_19 = {r["question_id"] for r in excluded_19}
set_map_170 = {r["question_id"] for r in map_rows}

print(f"Intersection of 151 and 170: {len(set_orig_151 & set_map_170)}")
print(f"In 151 but not in 170: {len(set_orig_151 - set_map_170)}")
print(f"In 170 but not in 151: {len(set_map_170 - set_orig_151)}")
assert (set_map_170 - set_orig_151) == set_excluded_19

manifest = json.load(open("submissions/v2_4/manifest.json", encoding="utf-8"))
promoted_ids = set(manifest["promoted_question_ids"])
print(f"Total promoted in V2.4: {len(promoted_ids)}")

print(f"Promoted in orig 151: {len(promoted_ids & set_orig_151)}")
print(f"Promoted in excluded 19: {len(promoted_ids & set_excluded_19)}")
