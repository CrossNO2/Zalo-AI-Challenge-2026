import sys, csv, json, hashlib
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
OUT_DIR = REPO_ROOT / "reports" / "v2_4a"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# 1. SHA256 Verification
hashes = {}
for v in ["v2_0", "v2_1", "v2_3", "v2_4"]:
    p = REPO_ROOT / f"submissions/{v}/submission.jsonl"
    hashes[v] = hashlib.sha256(open(p, "rb").read()).hexdigest()

assert hashes["v2_0"] == "4d2091ab5a8a06f53ef13f0ab29e5f1825dd59597174e8b4bcecb9ec719faedb"
assert hashes["v2_1"] == "4c27e704c1cf281d97d53b603e52bb9471269674b126234c55abbe7db0266705"
assert hashes["v2_3"] == "de58869cb9a163292b278d2b452873191988ce7668ebafba0c63b26d26e5ba00"
assert hashes["v2_4"] == "56284d49c6101fdd4ad1a94cc050a1b7228b18baf3e68198a1457ef7f0088c6d"
print("All 4 hashes verified successfully!")

# 2. Reconcile 151 vs 170 candidate questions
tax_rows = list(csv.DictReader(open(REPO_ROOT / "reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv", encoding="utf-8-sig")))
map_rows = list(csv.DictReader(open(REPO_ROOT / "reports/v2_4/WP2_QUESTION_MAPPING.csv", encoding="utf-8-sig")))
tax_map = {r["question_id"]: r for r in tax_rows}
map_dict = {r["question_id"]: r for r in map_rows}

tax_dev6_10 = [r for r in tax_rows if r["business_id"] in ("dev_006", "dev_010")]
orig_151 = [r for r in tax_dev6_10 if r["feasibility"] not in ["MISSING_SOURCE_DATA", "FEASIBLE_WITH_BUSINESS_RULE_CLARIFICATION"]]
set_orig_151 = {r["question_id"] for r in orig_151}

manifest = json.load(open(REPO_ROOT / "submissions/v2_4/manifest.json", encoding="utf-8"))
promoted_27_ids = set(manifest["promoted_question_ids"])

HARD_LOCKED_13 = {
    "q_0f59f61affd1", "q_15711c61bb0d", "q_21c1f1a2bf98", "q_35b891c4eebe",
    "q_55e2e56d2787", "q_576830198619", "q_5aef26f2ebb6", "q_76bdadbeb802",
    "q_9a905959d8ff", "q_d0fb06a1ebb2", "q_dce7cb2e38a8", "q_e2e4e0639619",
    "q_f8715dcf6ad0"
}

# Generate reports/v2_4a/WP2_CANDIDATE_ID_DIFF.csv
diff_csv_path = OUT_DIR / "WP2_CANDIDATE_ID_DIFF.csv"
with open(diff_csv_path, "w", encoding="utf-8-sig", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "question_id", "business_id", "in_orig_151", "in_mapped_170", "set_membership",
        "taxonomy_feasibility", "is_hard_locked_13", "v2_4_disposition",
        "v2_4_reason_category", "provenance_explanation"
    ])
    for r in map_rows:
        qid = r["question_id"]
        bid = r["business_id"]
        in_151 = qid in set_orig_151
        in_170 = True
        mem = "BOTH_SETS (ORIG_151_AND_MAPPED_170)" if in_151 else "ADDITIONAL_19_ONLY (MAPPED_170_ONLY)"
        t_info = tax_map.get(qid, {})
        feas = t_info.get("feasibility", "UNKNOWN")
        is_hl = qid in HARD_LOCKED_13
        disp = r["disposition"]
        rcat = r["reason_category"]
        if in_151:
            prov = "Original V2.2 clean relational candidate set."
        else:
            if is_hl:
                prov = "Excluded from 151 in V2.2 because classified as MISSING_SOURCE_DATA; mapped in V2.4 as RETAIN_ABSTAIN."
            else:
                prov = "Excluded from 151 in V2.2 because classified as FEASIBLE_WITH_BUSINESS_RULE_CLARIFICATION; mapped in V2.4 as RETAIN_ABSTAIN."
        writer.writerow([qid, bid, in_151, in_170, mem, feas, is_hl, disp, rcat, prov])

print(f"Generated {diff_csv_path}")
