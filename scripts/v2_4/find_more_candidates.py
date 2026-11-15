# -*- coding: utf-8 -*-
"""
Find more potential numerical candidates in dev_006 and dev_010
"""
import sys
import csv
import json

sys.stdout.reconfigure(encoding="utf-8")

tax_file = "reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv"
rows = list(csv.DictReader(open(tax_file, encoding="utf-8-sig")))

wp2_rows = [r for r in rows if r["business_id"] in ["dev_006", "dev_010"] and r["feasibility"] not in ["MISSING_SOURCE_DATA", "FEASIBLE_WITH_BUSINESS_RULE_CLARIFICATION"]]

KNOWN_17 = {
    "q_4b2f4e1688fa", "q_9329bc0195eb", "q_924ebf4ad1c5", "q_763bf45d2822",
    "q_a727c62bb1e1", "q_3b70619cf8cc", "q_17743de8e260", "q_57942b4c8feb",
    "q_be87e078ba19", "q_4647d2db74e4", "q_beeb549dd43e", "q_ddcbf026a7f8",
    "q_4b0def80878e", "q_7e293cd1013a", "q_8422709eeb7b", "q_f0896eb97914",
    "q_427b79554ed7"
}

rem = [r for r in wp2_rows if r["question_id"] not in KNOWN_17]
print(f"Remaining WP2 candidates to evaluate: {len(rem)}")

# Print by business
for b in ["dev_006", "dev_010"]:
    b_rem = [r for r in rem if r["business_id"] == b]
    print(f"\n--- {b} ({len(b_rem)} questions) ---")
    for r in b_rem:
        q = r["question"]
        qid = r["question_id"]
        as_of = r["as_of_date"]
        # Look for numbers/counts/revenue
        if any(k in q.lower() for k in ["doanh thu", "tiền", "mấy đơn", "bao nhiêu đơn", "bị huỷ", "hôm nay", "hôm qua"]):
            print(f"[{qid}] ({as_of}): {q}")
