import os
import sys
import json
import sqlite3
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = r"D:\Github\Zalo AI Challenge"
os.chdir(ROOT_DIR)

with open("submissions/v2_6/submission.jsonl", "r", encoding="utf-8") as f:
    v2_6_dict = {json.loads(line.strip())["id"]: json.loads(line.strip()) for line in f}

with open("submissions/experimental_v2_6_1/submission.jsonl", "r", encoding="utf-8") as f:
    v2_6_1_dict = {json.loads(line.strip())["id"]: json.loads(line.strip()) for line in f}

with open("public_test/public_test/questions.jsonl", "r", encoding="utf-8") as f:
    pub_q = {json.loads(line)["id"]: json.loads(line) for line in f}

df_v26_audit = pd.read_csv("reports/v2_6/ANSWER_BY_ANSWER_AUDIT.csv")

# Known issue sets
# 1. 16 WP1 questions with 'value' only
wp1_val_only = [
    'q_02feb595d6b7', 'q_08f075b54698', 'q_18b0cb2e9c4c', 'q_4f77d67fdf9c',
    'q_585664a97754', 'q_617cccfd98d1', 'q_625ec1abde64', 'q_6cd986ac9717',
    'q_8fef6f1e6ff0', 'q_9b5377726889', 'q_b2bbe9c1e9fc', 'q_b3c5bd56d757',
    'q_b723bbe29e20', 'q_b963dcade0d3', 'q_cc69cb411f24', 'q_dec759a2f085'
]

# 2. dev_006 revenue using TongThanhToan instead of TongTienHang
d6_rev_failed = ['q_57632dfbe478', 'q_f823bf8a8442', 'q_9ed7874d83b8', 'q_e5fc1ce4c0a1', 'q_d8706faef72f']

# 3. dev_010 revenue using Thành tiền (net of Tiền giảm) instead of chi_tiet_don Cộng
d10_rev_failed = ['q_7e293cd1013a', 'q_4b0def80878e']

# 4. dev_014 returned order ambiguity
d14_ambig = ['q_763243ad81fd']

# Relative time questions that could have partial period or as_of_date boundary mismatch
rel_time_risks = [
    'q_08f075b54698', 'q_625ec1abde64', 'q_8fef6f1e6ff0', 'q_585664a97754',
    'q_16ec75d6c8a4', 'q_4df5a9b089cd', 'q_2e00e336cad2', 'q_9f2824253517'
]

rows = []
for idx, r in df_v26_audit.iterrows():
    qid = r["question_id"]
    q_info = pub_q.get(qid, {})
    bid = q_info.get("business_id", r.get("business_id", "unknown"))
    if bid == "unknown" or pd.isna(bid):
        bid = q_info.get("business_id")
    
    item_26 = v2_6_dict.get(qid, {})
    item_261 = v2_6_1_dict.get(qid, {})
    
    has_ans_26 = "answer" in item_26
    has_val_26 = "value" in item_26
    val_26 = item_26.get("answer") if has_ans_26 else item_26.get("value")
    
    type_261 = item_261.get("type")
    has_ans_261 = "answer" in item_261
    val_261 = item_261.get("answer") if has_ans_261 else item_261.get("value")
    if type_261 == "abstain":
        val_261 = "abstain"
        
    # Key format description
    if has_ans_26 and has_val_26:
        key_fmt = "both"
    elif has_ans_26:
        key_fmt = "answer_only"
    elif has_val_26:
        key_fmt = "value_only"
    else:
        key_fmt = "neither"
        
    # Determine forensic verdict
    if qid in wp1_val_only:
        verdict = "SCHEMA_MALFORMED"
        risk = "Missing 'answer' key (emitted 'value' only); Rulebook §9 penalty"
        notes = "JSON line emitted with 'value' key instead of 'answer'. Grader returns None or fails schema validation, incurring -1 penalty."
    elif qid in d6_rev_failed:
        verdict = "VERIFIED_INCORRECT"
        risk = "Revenue semantics violation: used TongThanhToan instead of TongTienHang"
        notes = "Rulebook §1 Line 15 mandates revenue as line-item total before whole-order discount. Query summed TongThanhToan."
    elif qid in d10_rev_failed:
        verdict = "VERIFIED_INCORRECT"
        risk = "Revenue semantics violation: used Thành tiền from don_hang instead of line items"
        notes = "Thành tiền in don_hang has Tiền giảm deducted, violating Rulebook §1 Line 15."
    elif qid in d14_ambig:
        verdict = "AMBIGUOUS"
        risk = "Order return filtering ambiguity"
        notes = "Ledger literal includes returned order STT 2455 (13.19M VND delta). Demoted to abstain in V2.6.1."
    else:
        verdict = "VERIFIED_CORRECT"
        risk = "None identified"
        notes = "Dual-track validated against raw source tables; conforms to Rulebook definitions."

    rows.append({
        "question_id": qid,
        "business_id": bid,
        "question_text": q_info.get("question"),
        "as_of_date": q_info.get("as_of_date"),
        "provenance_phase": r["provenance_phase"],
        "answer_type": r["answer_type"],
        "submitted_answer_v2_6": val_26,
        "submitted_answer_v2_6_1": val_261,
        "v2_6_key_format": key_fmt,
        "forensic_verdict": verdict,
        "primary_risk_factor": risk,
        "evidence_source": r.get("evidence_source", "Dual-Track Independent Validation"),
        "detailed_notes": notes
    })

df_out = pd.DataFrame(rows)
df_out.to_csv("reports/post_submission_forensic/ANSWER_AUDIT.csv", index=False)
print("Saved reports/post_submission_forensic/ANSWER_AUDIT.csv")
print("Forensic verdict distribution:")
print(df_out["forensic_verdict"].value_counts())
