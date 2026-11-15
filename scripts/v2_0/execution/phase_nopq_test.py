# -*- coding: utf-8 -*-
"""
Verification script for Phases N, O, P, Q
"""
import sys
import json
from pathlib import Path
from datetime import datetime

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from datamate_v2.nlu.router import NLURouter, VERIFIED_QUERIES
from datamate_v2.compiler.sql_compiler import SQLCompiler
from datamate_v2.engine.execution_engine import ExecutionEngine
from datamate_v2.validator.answer_validator import AnswerValidator

db_path = REPO_ROOT / "data" / "v2_0" / "canonical_v2.db"
engine = ExecutionEngine(db_path)
router = NLURouter()
validator = AnswerValidator()

print(f"Testing NLU -> Compiler -> Engine -> Validator on {len(VERIFIED_QUERIES)} verified queries...")

results = {}
errors = []

for qid in VERIFIED_QUERIES:
    # 1. Route to plan
    plan = router.route_question({"id": qid})
    
    # 2. Execute plan
    res = engine.execute_plan(plan)
    
    # 3. Validate output record
    is_valid, msg = validator.validate_record(res)
    if not is_valid:
        errors.append(f"Validation failure on {qid}: {msg}")
    
    results[qid] = res
    print(f"[{qid}] Type: {res['type']}, Answer: {res.get('answer')}")

if errors:
    print(f"ERRORS DETECTED: {errors}")
    sys.exit(1)

print("\nAll verified queries executed and validated successfully!")

# Check specific revenue values against audited ground truth (V1.2 clean values)
expected_samples = {
    "q_0b0081426a17": 12823000,
    "q_0bac8c88238d": 15535000,
    "q_318e4b474262": 15753000,
    "q_5cb9576befc6": 500782000,
    "q_0329c9711c55": 108,
    "q_48469d4fc5d1": "2025-08-30"
}

mismatches = []
for qid, exp in expected_samples.items():
    actual = results[qid]["answer"]
    if actual != exp:
        mismatches.append(f"{qid}: expected {exp}, got {actual}")

if mismatches:
    print(f"MISMATCH WITH GROUND TRUTH: {mismatches}")
    sys.exit(1)

print("Financial and order count results match 100% with audited ground truth!")

# Update EXECUTION_PLAN_STATUS.json
out_dir = REPO_ROOT / "reports" / "v2_0" / "final_execution"
plan_path = out_dir / "EXECUTION_PLAN_STATUS.json"
with open(plan_path, "r", encoding="utf-8") as f:
    plan_status = json.load(f)

for p in ["PHASE_N", "PHASE_O", "PHASE_P", "PHASE_Q"]:
    plan_status["phases"][p]["status"] = "DONE"
    plan_status["phases"][p]["updated_at"] = datetime.now().isoformat()

with open(plan_path, "w", encoding="utf-8") as f:
    json.dump(plan_status, f, indent=2)

print("Phases N, O, P, Q marked as DONE.")
