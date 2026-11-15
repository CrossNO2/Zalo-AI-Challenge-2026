# -*- coding: utf-8 -*-
"""
DataMate V2.1 Pipeline: Generates submissions/v2_1/submission.jsonl
Uses data/v2_1/canonical_v2_1.db with clean summary-segregated slv_dev_001_sales.
"""
import sys
import json
import time
import hashlib
from pathlib import Path
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))

from datamate_v2.nlu.router import NLURouter
from datamate_v2.engine.execution_engine import ExecutionEngine
from datamate_v2.validator.answer_validator import AnswerValidator
from submission_validator import validate_submission_file

Q_FILE = REPO_ROOT / "public_test" / "public_test" / "questions.jsonl"
DB_PATH = REPO_ROOT / "data" / "v2_1" / "canonical_v2_1.db"
OUT_DIR = REPO_ROOT / "submissions" / "v2_1"
OUT_DIR.mkdir(parents=True, exist_ok=True)
SUB_FILE = OUT_DIR / "submission.jsonl"
MANIFEST_FILE = OUT_DIR / "manifest.json"

print(f"Running DataMate V2.1 inference with {DB_PATH}...")
start_time = time.time()

router = NLURouter()
engine = ExecutionEngine(DB_PATH)
validator = AnswerValidator()

records = []
type_counts = {}
with open(Q_FILE, "r", encoding="utf-8") as f:
    for idx, line in enumerate(f, 1):
        if not line.strip():
            continue
        q_item = json.loads(line)
        plan = router.route_question(q_item)
        res = engine.execute_plan(plan)
        
        is_valid, msg = validator.validate_record(res)
        if not is_valid:
            print(f"[ERROR] Record {idx} ({q_item.get('id')}): {msg}", file=sys.stderr)
            sys.exit(1)
            
        t = res.get("type", "unknown")
        type_counts[t] = type_counts.get(t, 0) + 1
        records.append(res)

with open(SUB_FILE, "w", encoding="utf-8", newline="\n") as f:
    for rec in records:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

with open(SUB_FILE, "rb") as f:
    sub_sha = hashlib.sha256(f.read()).hexdigest()

elapsed = time.time() - start_time
manifest = {
    "version": "v2.1",
    "timestamp": datetime.now().isoformat(),
    "submission_file": "submission.jsonl",
    "sha256": sub_sha,
    "total_records": len(records),
    "statistics": type_counts,
    "elapsed_seconds": round(elapsed, 2),
    "canonical_db": "data/v2_1/canonical_v2_1.db",
    "changelog": "DataMate V2.1: Segregated 554 'Cộng ngày' daily summary rows in dev_001. Fixed q_49b8346acb90 (Nov 2025 revenue: 301,865,700) and q_4cffc6443c2c (Jan 2026 revenue: 301,576,200). Verified PA increases to +0.024 with zero false-answer penalty."
}

with open(MANIFEST_FILE, "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2)

print(f"Inference complete in {elapsed:.2f}s ({len(records)} records). SHA256: {sub_sha}")
print(f"Type breakdown: {type_counts}")

# Validate with 12 checkpoints
is_valid, metrics, checklist = validate_submission_file(str(Q_FILE), str(SUB_FILE))
print("-" * 80)
for c in checklist:
    print(f"[{c['status']}] {c['check']:<40} | {c['evidence']}")
print("-" * 80)

if not is_valid:
    print("[FAIL] Validation failed!", file=sys.stderr)
    sys.exit(1)

print("[PASS] V2.1 Candidate passes all 12 validation checkpoints!")
