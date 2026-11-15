# -*- coding: utf-8 -*-
"""
DataMate V2.0 — Single Master Reproducibility Pipeline Entrypoint (Phase W)
Runs the full pipeline from raw source checks to validated submission.
"""
from __future__ import annotations

import os
import sys
import time
import json
import hashlib
import argparse
from pathlib import Path
from datetime import datetime

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))

from datamate_v2.nlu.router import NLURouter
from datamate_v2.engine.execution_engine import ExecutionEngine
from datamate_v2.validator.answer_validator import AnswerValidator
from submission_validator import validate_submission_file


def run_pipeline(
    questions_path: Path,
    output_dir: Path,
    db_path: Path,
    rebuild_db: bool = False
) -> int:
    print("=" * 80)
    print("DATAMATE V2.0 — END-TO-END REPRODUCIBLE PIPELINE")
    print(f"Timestamp:      {datetime.now().isoformat()}")
    print(f"Questions:      {questions_path}")
    print(f"Output Dir:     {output_dir}")
    print(f"Canonical DB:   {db_path}")
    print("=" * 80)

    start_time = time.time()

    # 1. Check Canonical DB
    if not db_path.exists() or rebuild_db:
        print("[STEP 1/4] Building Canonical Database...")
        from datamate_v2.canonical.builder import build_canonical_db
        build_canonical_db(db_path)
    else:
        print(f"[STEP 1/4] Canonical Database verified: {db_path} ({db_path.stat().st_size:,} bytes)")

    # 2. Initialize Engine & Router
    print("[STEP 2/4] Initializing NLU Router & Execution Engine...")
    router = NLURouter()
    engine = ExecutionEngine(db_path)
    validator = AnswerValidator()

    # 3. Execute Inference
    print(f"[STEP 3/4] Running inference on {questions_path}...")
    output_dir.mkdir(parents=True, exist_ok=True)
    sub_file = output_dir / "submission.jsonl"
    manifest_file = output_dir / "manifest.json"

    records = []
    type_counts = {}
    with open(questions_path, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f, 1):
            if not line.strip():
                continue
            q_item = json.loads(line)
            plan = router.route_question(q_item)
            res = engine.execute_plan(plan)
            is_valid, msg = validator.validate_record(res)
            if not is_valid:
                print(f"[ERROR] Record {idx} ({q_item.get('id')}): {msg}", file=sys.stderr)
                return 1
            t = res.get("type", "unknown")
            type_counts[t] = type_counts.get(t, 0) + 1
            records.append(res)

    with open(sub_file, "w", encoding="utf-8", newline="\n") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    with open(sub_file, "rb") as f:
        sub_sha = hashlib.sha256(f.read()).hexdigest()

    elapsed = time.time() - start_time
    manifest = {
        "version": "v2.0",
        "timestamp": datetime.now().isoformat(),
        "submission_file": "submission.jsonl",
        "sha256": sub_sha,
        "total_records": len(records),
        "statistics": type_counts,
        "elapsed_seconds": round(elapsed, 2)
    }
    with open(manifest_file, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print(f"Inference completed in {elapsed:.2f}s ({len(records)} records). SHA256: {sub_sha}")

    # 4. Independent Validation Gate
    print("[STEP 4/4] Running 12-point submission validator...")
    is_valid, metrics, checklist = validate_submission_file(str(questions_path), str(sub_file))
    print("-" * 80)
    for c in checklist:
        print(f"[{c['status']}] {c['check']:<40} | {c['evidence']}")
    print("-" * 80)

    if not is_valid:
        print("[FAIL] Submission validation gate failed!", file=sys.stderr)
        return 1

    print(f"[PASS] All {len(checklist)} validation checks passed successfully!")
    print(f"Final Artifact: {sub_file}")
    print("=" * 80)
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DataMate V2.0 Master Pipeline")
    parser.add_argument("--questions", type=str, default=str(REPO_ROOT / "public_test" / "public_test" / "questions.jsonl"))
    parser.add_argument("--output-dir", type=str, default=str(REPO_ROOT / "submissions" / "v2_0"))
    parser.add_argument("--db-path", type=str, default=str(REPO_ROOT / "data" / "v2_0" / "canonical_v2.db"))
    parser.add_argument("--rebuild-db", action="store_true", default=False)
    args = parser.parse_args()

    ret = run_pipeline(
        questions_path=Path(args.questions),
        output_dir=Path(args.output_dir),
        db_path=Path(args.db_path),
        rebuild_db=args.rebuild_db
    )
    sys.exit(ret)
