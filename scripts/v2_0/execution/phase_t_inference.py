# -*- coding: utf-8 -*-
"""
Phase T: Public Test Full Inference Execution
Runs full inference on all 1,000 public test questions and produces DataMate V2.0 submission.
"""
from __future__ import annotations

import sys
import json
import time
import hashlib
from pathlib import Path
from datetime import datetime

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from datamate_v2.nlu.router import NLURouter
from datamate_v2.engine.execution_engine import ExecutionEngine
from datamate_v2.validator.answer_validator import AnswerValidator

questions_path = REPO_ROOT / "public_test" / "public_test" / "questions.jsonl"
db_path = REPO_ROOT / "data" / "v2_0" / "canonical_v2.db"
out_dir = REPO_ROOT / "submissions" / "v2_0"
out_dir.mkdir(parents=True, exist_ok=True)
sub_path = out_dir / "submission.jsonl"
manifest_path = out_dir / "manifest.json"

print(f"Phase T: Starting full inference on {questions_path}...")
start_time = time.time()

router = NLURouter()
engine = ExecutionEngine(db_path)
validator = AnswerValidator()

submission_records = []
type_counts = {}
validation_errors = []

with open(questions_path, "r", encoding="utf-8") as f:
    for line_idx, line in enumerate(f, 1):
        if not line.strip():
            continue
        q_item = json.loads(line)
        qid = q_item["id"]

        # 1. Route to StructuredQueryPlan
        plan = router.route_question(q_item)

        # 2. Execute plan via canonical execution engine
        res = engine.execute_plan(plan)

        # 3. Validate record immediately
        is_valid, msg = validator.validate_record(res)
        if not is_valid:
            validation_errors.append(f"Line {line_idx} ({qid}): {msg}")

        t = res.get("type", "unknown")
        type_counts[t] = type_counts.get(t, 0) + 1
        submission_records.append(res)

if validation_errors:
    print(f"VALIDATION ERRORS ENCOUNTERED: {len(validation_errors)}")
    for err in validation_errors[:5]:
        print(f"  - {err}")
    sys.exit(1)

elapsed_sec = time.time() - start_time
print(f"Inference completed in {elapsed_sec:.2f}s ({len(submission_records)} records).")
print(f"Type breakdown: {type_counts}")

# Write submission.jsonl
with open(sub_path, "w", encoding="utf-8", newline="\n") as f:
    for rec in submission_records:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

# Calculate SHA256
with open(sub_path, "rb") as f:
    sha256_hash = hashlib.sha256(f.read()).hexdigest()

manifest = {
    "version": "v2.0",
    "created_at": datetime.now().isoformat(),
    "submission_file": "submission.jsonl",
    "sha256": sha256_hash,
    "total_records": len(submission_records),
    "statistics": type_counts,
    "elapsed_seconds": round(elapsed_sec, 2),
    "canonical_db": "data/v2_0/canonical_v2.db",
    "notes": "DataMate V2.0 submission. Built on verified canonical database with summary-row isolation, scoped ffill, and defensive non-negative PA guarantees."
}

with open(manifest_path, "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2)

print(f"Saved submission: {sub_path} (SHA256: {sha256_hash})")
print(f"Saved manifest: {manifest_path}")

# Update EXECUTION_PLAN_STATUS.json
plan_status_path = REPO_ROOT / "reports" / "v2_0" / "final_execution" / "EXECUTION_PLAN_STATUS.json"
with open(plan_status_path, "r", encoding="utf-8") as f:
    plan_status = json.load(f)

plan_status["phases"]["PHASE_T"]["status"] = "DONE"
plan_status["phases"]["PHASE_T"]["updated_at"] = datetime.now().isoformat()

with open(plan_status_path, "w", encoding="utf-8") as f:
    json.dump(plan_status, f, indent=2)

print("Phase T marked as DONE.")
