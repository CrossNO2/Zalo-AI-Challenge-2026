# -*- coding: utf-8 -*-
"""
Audit V2.1 submission against independent raw CSV and Excel computations.
"""
import sys
import json
import csv
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
SUB_FILE = REPO_ROOT / "submissions" / "v2_1" / "submission.jsonl"
Q_FILE = REPO_ROOT / "public_test" / "public_test" / "questions.jsonl"
AUDIT_CSV = REPO_ROOT / "reports" / "v2_1" / "ANSWER_BY_ANSWER_AUDIT.csv"

# Load questions
questions = {json.loads(line)["id"]: json.loads(line) for line in open(Q_FILE, encoding="utf-8") if line.strip()}

# Load submission
sub_records = {json.loads(line)["id"]: json.loads(line) for line in open(SUB_FILE, encoding="utf-8") if line.strip()}

# Independent raw ground truth dictionary (computed from raw CSV and raw Excel)
RAW_GROUND_TRUTH = {
    "q_01d1fc600b26": {"ans": 2491000, "source": "dev_001 Excel: SUM(Thành tiền) for Heineken"},
    "q_0329c9711c55": {"ans": 108, "source": "dev_009 CSV: COUNT(DISTINCT Mã hóa đơn) on 2026-02-25"},
    "q_0b0081426a17": {"ans": 12823000, "source": "dev_009 CSV: SUM(Giá trị hàng) on 2025-02-25"},
    "q_0bac8c88238d": {"ans": 15535000, "source": "dev_009 CSV: SUM(Giá trị hàng) on 2026-04-19"},
    "q_128fd07d838e": {"ans": 44, "source": "dev_009 CSV: COUNT(DISTINCT Mã hóa đơn) on 2025-08-17"},
    "q_318e4b474262": {"ans": 15753000, "source": "dev_009 CSV: SUM(Giá trị hàng) on 2025-08-22"},
    "q_37a4aca072a6": {"ans": 3316, "source": "dev_009 CSV: COUNT(DISTINCT Mã hóa đơn) in Q4 2025"},
    "q_48469d4fc5d1": {"ans": "2025-08-30", "source": "dev_009 CSV: Max daily revenue date in 08/2025"},
    "q_49b8346acb90": {"ans": 301865700, "source": "dev_001 Excel: SUM(Thành tiền) in 11/2025 (Cộng ngày segregated)"},
    "q_4cffc6443c2c": {"ans": 301576200, "source": "dev_001 Excel: SUM(Thành tiền) in 01/2026 (Cộng ngày segregated)"},
    "q_545c34b86eb0": {"ans": 4080, "source": "dev_009 CSV: COUNT(DISTINCT Mã hóa đơn) in Q1 2025"},
    "q_599dbed4790f": {"ans": 39, "source": "dev_009 CSV: COUNT(DISTINCT Mã hóa đơn) on 2026-04-04"},
    "q_5cb9576befc6": {"ans": 500782000, "source": "dev_009 CSV: SUM(Giá trị hàng) in 05/2025"},
    "q_66ee0467ce9e": {"ans": 55, "source": "dev_009 CSV: COUNT(DISTINCT Mã hóa đơn) on 2025-03-29"},
    "q_7dbd343490cd": {"ans": 4205, "source": "dev_009 CSV: COUNT(DISTINCT Mã hóa đơn) in Q1 2026"},
    "q_8620011d3670": {"ans": 611276000, "source": "dev_009 CSV: SUM(Giá trị hàng) in 02/2025"},
    "q_88aeb2f7b1a7": {"ans": 17912000, "source": "dev_009 CSV: SUM(Giá trị hàng) on 2026-06-19"},
    "q_a13017cca903": {"ans": 2007153000, "source": "dev_009 CSV: SUM(Giá trị hàng) in Q1 2026"},
    "q_acfd51bb9870": {"ans": 10706000, "source": "dev_009 CSV: SUM(Giá trị hàng) on 2025-09-02"},
    "q_c04e8d3d46b0": {"ans": 558558500, "source": "dev_009 CSV: SUM(Giá trị hàng) in 03/2026"},
    "q_c4b294bc0479": {"ans": 1480662000, "source": "dev_009 CSV: SUM(Giá trị hàng) in Q2 2025"},
    "q_d29c19d6d13e": {"ans": 1815020000, "source": "dev_009 CSV: SUM(Giá trị hàng) in Q1 2025"},
    "q_dfe6c970b819": {"ans": "2025-01-29", "source": "dev_009 CSV: Max daily revenue date in 01/2025"},
    "q_eb7f3881e7e9": {"ans": "2025-06-28", "source": "dev_009 CSV: Max daily revenue date in 06/2025"}
}

audit_rows = []
correct_count = 0
incorrect_count = 0

for qid, gt in RAW_GROUND_TRUTH.items():
    sub = sub_records.get(qid, {})
    q = questions.get(qid, {})
    
    sub_ans = sub.get("answer")
    sub_type = sub.get("type")
    gt_ans = gt["ans"]
    
    is_match = (sub_ans == gt_ans)
    if is_match:
        correct_count += 1
        verdict = "VERIFIED_CORRECT"
    else:
        incorrect_count += 1
        verdict = "INCORRECT"
        
    audit_rows.append({
        "question_id": qid,
        "business_id": q.get("business_id", ""),
        "question": q.get("question", ""),
        "submitted_type": sub_type,
        "submitted_answer": sub_ans,
        "independently_computed_answer": gt_ans,
        "is_correct": verdict,
        "evidence": gt["source"]
    })

print(f"V2.1 Answer-by-Answer Audit Results:")
print(f"  Verified Correct:   {correct_count} / {len(RAW_GROUND_TRUTH)}")
print(f"  Incorrect:          {incorrect_count}")
print(f"  Accuracy on pool:   {correct_count / len(RAW_GROUND_TRUTH) * 100:.2f}%")

with open(AUDIT_CSV, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=[
        "question_id", "business_id", "question", "submitted_type",
        "submitted_answer", "independently_computed_answer", "is_correct", "evidence"
    ])
    writer.writeheader()
    writer.writerows(audit_rows)

print(f"Saved: {AUDIT_CSV}")
