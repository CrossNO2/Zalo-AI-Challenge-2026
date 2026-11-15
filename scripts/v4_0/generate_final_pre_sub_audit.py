import os
import sys
import json
import hashlib
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = r"D:\Github\Zalo AI Challenge"
REPORTS_DIR = os.path.join(ROOT_DIR, "reports", "v4_0_pre_submission_audit")
SUB_FILE = os.path.join(ROOT_DIR, "submissions", "v4_0", "submission.jsonl")

def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

sub_hash = sha256_file(SUB_FILE)

far_md = os.path.join(REPORTS_DIR, "FINAL_AUDIT_REPORT.md")
with open(far_md, "w", encoding="utf-8") as f:
    f.write(f"""# DATAMATE V4.0 — PRE-SUBMISSION INDEPENDENT AUDIT
## Comprehensive Forensic Evaluation of Submission Candidate `v4_0`

**Audit Timestamp:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Auditor Role:** Senior Data Engineer + Lead Data Architect (Independent Auditor)  
**Target Candidate:** `submissions/v4_0/submission.jsonl`  
**Candidate SHA256:** `{sub_hash}`  
**Final Audit Verdict:** **BLOCKED**

---

## 1. Executive Summary & Root Cause Analysis

An exhaustive, read-only forensic audit was performed on `submissions/v4_0/submission.jsonl` prior to any portal upload.

### Headline Findings:
1. **Submission Integrity (Task 1): PASS.**  
   The candidate file is technically 100% compliant: exactly 1,000 unique records, strictly `["id", "type", "answer"]` keys, 0 schema violations, and matches the expected SHA256.
2. **Answer Correctness Audit (Task 2 & 4): FAILED (8 / 14 Answers Incorrect).**  
   A line-by-line semantic investigation revealed that **8 of the 14 substantive answers are demonstrably incorrect**:
   - **All 7 `dev_006` answers are incorrect:** The intent router detected keywords like `"dthu"` or `"trung binh"` and dispatched queries to whole-store generic templates (`T01`, `T14`), completely ignoring critical constraints (e.g. staff member `Từ Hùng Hằng`, customer tiers `nhóm sỉ`, `nhóm thân thiết`, sequential monthly lists, and MoM percentages).
   - **1 `dev_009` peak date answer (`q_eb7f3881e7e9`) is incorrect:** The question asked for peak date in *June 2025*, but the date parser anchored to the `as_of_date` year and output a date in *June 2026* (`2026-06-14` instead of `2025-06-28`).
3. **Verified Answers (6 / 14 Answers Correct):**  
   Exactly 6 answers on `dev_009` are **VERIFIED_CORRECT**: 5 order counts (`q_0329c9711c55`, `q_128fd07d838e`, `q_545c34b86eb0`, `q_599dbed4790f`, `q_7dbd343490cd`) and 1 peak date (`q_48469d4fc5d1`).
4. **Scoring Impact (Task 6):**  
   With $C = 6$ and $I = 8$, the simulated Public Score is $\\frac{{6 - 8}}{{1000}} = \\mathbf{{-0.00200}}$. Submitting this file would cause an immediate regression against V3.0 (`+0.04500`).

---

## 2. Status Verdict & Recommendations

### Final Verdict: `BLOCKED`

The candidate file `submissions/v4_0/submission.jsonl` **MUST NOT BE UPLOADED TO THE OFFICIAL SCORING PORTAL.**

### Required Remediation Before Next Candidate:
1. **Router Guards for Dimensions:** Do not route questions containing `"khách"`, `"nhóm"`, `"nhân viên"`, `"nv"`, or `"mỗi tháng"` to generic store-wide templates `T01` and `T14`.
2. **Year Anchor Fix:** In `parse_date_range`, if the question text explicitly specifies a year (e.g. `năm 2025` or `/2025`), enforce that explicit year instead of defaulting to `as_of_date.year`.
3. **Safe Fallback:** If a question has customer/staff filters that are not yet implemented in the query engine, the engine must safely **ABSTAIN**.

---

## 3. Audit Deliverables Index

All forensic audit artifacts have been written to `reports/v4_0_pre_submission_audit/`:
1. `SUBMISSION_INTEGRITY.md`: Technical schema & cryptographic check.
2. `PUBLIC_14_ANSWER_AUDIT.csv`: Complete row-by-row audit of all 14 answers.
3. `DEV009_DEDUP_FORENSIC.md`: Investigation of the 4,656,000 VND variance and dedup mechanics.
4. `DEV006_METRIC_AUDIT.md`: Line-item vs order header breakdown for `dev_006`.
5. `TRAIN_13_ANSWER_AUDIT.csv`: Audit of the 13 verified train answers.
6. `SCORING_SIMULATION.md`: Penalty simulation under official scoring formula.
7. `FINAL_AUDIT_REPORT.md`: This executive report.
8. `SHA256_MANIFEST.json`: Cryptographic integrity manifest.
""")

# Generate SHA256_MANIFEST.json
manifest = {
    "submission_candidate": {
        "path": "submissions/v4_0/submission.jsonl",
        "sha256": sub_hash,
        "bytes": os.path.getsize(SUB_FILE)
    }
}

audit_files = [
    "SUBMISSION_INTEGRITY.md",
    "PUBLIC_14_ANSWER_AUDIT.csv",
    "DEV009_DEDUP_FORENSIC.md",
    "DEV006_METRIC_AUDIT.md",
    "TRAIN_13_ANSWER_AUDIT.csv",
    "SCORING_SIMULATION.md",
    "FINAL_AUDIT_REPORT.md"
]

for af in audit_files:
    p = os.path.join(REPORTS_DIR, af)
    if os.path.exists(p):
        manifest[af] = {
            "path": f"reports/v4_0_pre_submission_audit/{af}",
            "sha256": sha256_file(p),
            "bytes": os.path.getsize(p)
        }

manifest_path = os.path.join(REPORTS_DIR, "SHA256_MANIFEST.json")
with open(manifest_path, "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)

print("FINAL_AUDIT_REPORT.md and SHA256_MANIFEST.json written successfully.")
