import sys, csv, json
sys.stdout.reconfigure(encoding="utf-8")

tax_file = "reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv"
tax_rows = list(csv.DictReader(open(tax_file, encoding="utf-8-sig")))
tax_map = {r["question_id"]: r for r in tax_rows}

map_file = "reports/v2_4/WP2_QUESTION_MAPPING.csv"
map_rows = list(csv.DictReader(open(map_file, encoding="utf-8-sig")))
map_dict = {r["question_id"]: r for r in map_rows}

orig_151 = [r for r in tax_rows if r["business_id"] in ("dev_006", "dev_010") and r["feasibility"] not in ["MISSING_SOURCE_DATA", "FEASIBLE_WITH_BUSINESS_RULE_CLARIFICATION"]]
set_orig_151 = {r["question_id"] for r in orig_151}

diff_19_ids = [r["question_id"] for r in map_rows if r["question_id"] not in set_orig_151]
print(f"Count of additional IDs: {len(diff_19_ids)}")

HARD_LOCKED_13 = [
    "q_0f59f61affd1", "q_15711c61bb0d", "q_21c1f1a2bf98", "q_35b891c4eebe",
    "q_55e2e56d2787", "q_576830198619", "q_5aef26f2ebb6", "q_76bdadbeb802",
    "q_9a905959d8ff", "q_d0fb06a1ebb2", "q_dce7cb2e38a8", "q_e2e4e0639619",
    "q_f8715dcf6ad0"
]

print("\n--- 19 ADDITIONAL QUESTIONS DETAILS ---")
for qid in diff_19_ids:
    t_info = tax_map[qid]
    m_info = map_dict[qid]
    is_hl = qid in HARD_LOCKED_13
    print(f"[{qid}] {t_info['business_id']} | Feasibility: {t_info['feasibility']} | HL13: {is_hl} | MapDisp: {m_info['disposition']} | Reason: {m_info['reason_category']}")
