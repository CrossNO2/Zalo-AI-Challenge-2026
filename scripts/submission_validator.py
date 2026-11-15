# -*- coding: utf-8 -*-
"""
Standalone Submission Validator for DataMate — Zalo AI Challenge 2026.
Audits all 12 submission integrity checkpoints against official public test questions.
"""
import os
import sys
import json
import math
import pathlib
import hashlib
from typing import Dict, Any, List, Set, Tuple, Optional

VALID_TYPES = {"number", "percent", "string", "date", "boolean", "list", "table", "unanswerable", "abstain"}

def validate_submission_file(
    questions_path: str,
    submission_path: str,
    expected_count: Optional[int] = None
) -> Tuple[bool, Dict[str, Any], List[Dict[str, str]]]:
    """
    Validates a submission JSONL file against all 12 competition criteria.
    Returns: (is_valid, summary_metrics, checklist_table)
    """
    q_file = pathlib.Path(questions_path)
    s_file = pathlib.Path(submission_path)

    checklist: List[Dict[str, str]] = []
    metrics: Dict[str, Any] = {
        "submission_exists": False,
        "file_size_bytes": 0,
        "input_questions_count": 0,
        "output_records_count": 0,
        "type_breakdown": {},
        "sha256": "",
        "passed_checks": 0,
        "failed_checks": 0
    }

    # 1. File exists and not empty
    if not s_file.exists() or s_file.stat().st_size == 0:
        checklist.append({"check": "1. File exists and non-empty", "status": "FAIL", "evidence": f"File missing or empty: {s_file}"})
        return False, metrics, checklist

    file_size = s_file.stat().st_size
    metrics["file_size_bytes"] = file_size
    metrics["submission_exists"] = True

    with open(s_file, "rb") as f:
        metrics["sha256"] = hashlib.sha256(f.read()).hexdigest()

    checklist.append({"check": "1. File exists and non-empty", "status": "PASS", "evidence": f"Size = {file_size:,} bytes"})

    # Load expected questions
    if not q_file.exists():
        checklist.append({"check": "Input questions file", "status": "FAIL", "evidence": f"Missing input file: {q_file}"})
        return False, metrics, checklist

    expected_ids: List[str] = []
    with open(q_file, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f, 1):
            if line.strip():
                item = json.loads(line)
                expected_ids.append(item["id"])
                if expected_count and len(expected_ids) >= expected_count:
                    break

    expected_id_set: Set[str] = set(expected_ids)
    metrics["input_questions_count"] = len(expected_ids)

    # 2. Read full JSONL
    submission_lines: List[str] = []
    try:
        with open(s_file, "r", encoding="utf-8") as f:
            submission_lines = f.readlines()
        checklist.append({"check": "2. Readable JSONL (UTF-8)", "status": "PASS", "evidence": f"Read {len(submission_lines)} raw lines cleanly"})
    except Exception as e:
        checklist.append({"check": "2. Readable JSONL (UTF-8)", "status": "FAIL", "evidence": f"Read error: {e}"})
        return False, metrics, checklist

    # 3. Each line is valid JSON
    parsed_records: List[Dict[str, Any]] = []
    json_errors: List[str] = []
    for line_idx, line in enumerate(submission_lines, 1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
            parsed_records.append(obj)
        except Exception as e:
            json_errors.append(f"Line {line_idx}: {e}")

    if json_errors:
        checklist.append({"check": "3. Valid JSON per line", "status": "FAIL", "evidence": f"{len(json_errors)} JSON syntax errors"})
    else:
        checklist.append({"check": "3. Valid JSON per line", "status": "PASS", "evidence": f"All {len(parsed_records)} non-empty lines valid JSON"})

    metrics["output_records_count"] = len(parsed_records)

    # 4. Mandatory fields
    mandatory_errors: List[str] = []
    type_counts: Dict[str, int] = {}
    found_ids: List[str] = []

    for idx, rec in enumerate(parsed_records, 1):
        if "id" not in rec or not rec["id"]:
            mandatory_errors.append(f"Record {idx} missing 'id'")
        if "type" not in rec or not rec["type"]:
            mandatory_errors.append(f"Record {idx} missing 'type'")
        found_ids.append(rec.get("id", ""))
        t = rec.get("type", "UNKNOWN")
        type_counts[t] = type_counts.get(t, 0) + 1

    metrics["type_breakdown"] = type_counts

    if mandatory_errors:
        checklist.append({"check": "4. Mandatory fields present", "status": "FAIL", "evidence": f"{len(mandatory_errors)} missing fields"})
    else:
        checklist.append({"check": "4. Mandatory fields present", "status": "PASS", "evidence": "All records contain 'id' and 'type'"})

    # 5. All values have valid type
    type_errors: List[str] = []
    for idx, rec in enumerate(parsed_records, 1):
        t = rec.get("type")
        ans = rec.get("answer")
        if t not in VALID_TYPES:
            type_errors.append(f"Record {idx} invalid type '{t}'")
        elif t == "number" and not isinstance(ans, (int, float)):
            type_errors.append(f"Record {idx} type 'number' has non-numeric answer: {type(ans)}")
        elif t == "percent" and not isinstance(ans, (int, float)):
            type_errors.append(f"Record {idx} type 'percent' has non-numeric answer: {type(ans)}")
        elif t == "string" and not isinstance(ans, str):
            type_errors.append(f"Record {idx} type 'string' has non-string answer: {type(ans)}")
        elif t == "date" and not isinstance(ans, str):
            type_errors.append(f"Record {idx} type 'date' has non-string answer: {type(ans)}")
        elif t == "boolean" and not isinstance(ans, bool):
            type_errors.append(f"Record {idx} type 'boolean' has non-bool answer: {type(ans)}")
        elif t == "list" and not isinstance(ans, list):
            type_errors.append(f"Record {idx} type 'list' has non-list answer: {type(ans)}")
        elif t == "table" and not isinstance(ans, dict):
            type_errors.append(f"Record {idx} type 'table' has non-dict answer: {type(ans)}")

    if type_errors:
        checklist.append({"check": "5. Values conform to declared type", "status": "FAIL", "evidence": f"{len(type_errors)} type violations"})
    else:
        checklist.append({"check": "5. Values conform to declared type", "status": "PASS", "evidence": "All answers strictly match declared types"})

    # 6. ID uniqueness
    unique_ids: Set[str] = set()
    duplicate_ids: List[str] = []
    for qid in found_ids:
        if qid in unique_ids:
            duplicate_ids.append(qid)
        unique_ids.add(qid)

    if duplicate_ids:
        checklist.append({"check": "6. ID uniqueness", "status": "FAIL", "evidence": f"{len(duplicate_ids)} duplicate IDs: {duplicate_ids[:3]}"})
    else:
        checklist.append({"check": "6. ID uniqueness", "status": "PASS", "evidence": f"All {len(unique_ids)} IDs are strictly unique"})

    # 7. Record count matches input questions
    if len(parsed_records) == len(expected_ids):
        checklist.append({"check": "7. Record count matches input questions", "status": "PASS", "evidence": f"Exactly {len(parsed_records)} / {len(expected_ids)}"})
    else:
        checklist.append({"check": "7. Record count matches input questions", "status": "FAIL", "evidence": f"{len(parsed_records)} records vs {len(expected_ids)} questions"})

    # 8. No missing question IDs
    missing_ids = expected_id_set - unique_ids
    if missing_ids:
        checklist.append({"check": "8. Zero missing question IDs", "status": "FAIL", "evidence": f"{len(missing_ids)} missing IDs: {list(missing_ids)[:3]}"})
    else:
        checklist.append({"check": "8. Zero missing question IDs", "status": "PASS", "evidence": "Zero missing IDs (100% coverage)"})

    # 9. No unexpected IDs
    unexpected_ids = unique_ids - expected_id_set
    if unexpected_ids:
        checklist.append({"check": "9. Zero unexpected IDs", "status": "FAIL", "evidence": f"{len(unexpected_ids)} unexpected IDs: {list(unexpected_ids)[:3]}"})
    else:
        checklist.append({"check": "9. Zero unexpected IDs", "status": "PASS", "evidence": "Zero foreign or unprompted IDs"})

    # 10. Unanswerable format
    unans_violations: List[str] = []
    for idx, rec in enumerate(parsed_records, 1):
        if rec.get("type") == "unanswerable":
            if rec.get("answer") is not None:
                unans_violations.append(f"Record {idx} unanswerable has non-null answer: {rec.get('answer')}")

    if unans_violations:
        checklist.append({"check": "10. Unanswerable format compliance", "status": "FAIL", "evidence": f"{len(unans_violations)} format violations"})
    else:
        checklist.append({"check": "10. Unanswerable format compliance", "status": "PASS", "evidence": f"{type_counts.get('unanswerable', 0)} unanswerables correctly formatted"})

    # 11. No NaN or Infinity
    float_errors: List[str] = []
    for idx, rec in enumerate(parsed_records, 1):
        ans = rec.get("answer")
        if isinstance(ans, float):
            if math.isnan(ans) or math.isinf(ans):
                float_errors.append(f"Record {idx} contains NaN/Inf float: {ans}")
        elif isinstance(ans, list):
            for elem in ans:
                if isinstance(elem, float) and (math.isnan(elem) or math.isinf(elem)):
                    float_errors.append(f"Record {idx} list element contains NaN/Inf: {elem}")

    if float_errors:
        checklist.append({"check": "11. Zero NaN / Infinity values", "status": "FAIL", "evidence": f"{len(float_errors)} invalid floats"})
    else:
        checklist.append({"check": "11. Zero NaN / Infinity values", "status": "PASS", "evidence": "Zero NaN / Infinity found across all answers"})

    # 12. No debug / markdown text in output
    debug_artifacts: List[str] = []
    for idx, rec in enumerate(parsed_records, 1):
        for k, v in rec.items():
            if isinstance(v, str):
                if any(tag in v for tag in ["```", "<think>", "Traceback", "Exception", "DEBUG"]):
                    debug_artifacts.append(f"Record {idx} key '{k}' contains debug string")

    if debug_artifacts:
        checklist.append({"check": "12. Zero debug / markdown pollution", "status": "FAIL", "evidence": f"{len(debug_artifacts)} debug leaks"})
    else:
        checklist.append({"check": "12. Zero debug / markdown pollution", "status": "PASS", "evidence": "Zero markdown or debug artifacts in submission"})

    passed_cnt = sum(1 for c in checklist if c["status"] == "PASS")
    failed_cnt = sum(1 for c in checklist if c["status"] == "FAIL")
    metrics["passed_checks"] = passed_cnt
    metrics["failed_checks"] = failed_cnt
    is_valid = (failed_cnt == 0)

    return is_valid, metrics, checklist

if __name__ == "__main__":
    q_file = sys.argv[1] if len(sys.argv) > 1 else r"D:\Github\Zalo AI Challenge\public_test\public_test\questions.jsonl"
    s_file = sys.argv[2] if len(sys.argv) > 2 else r"D:\Github\Zalo AI Challenge\submissions\v0\submission.jsonl"
    is_valid, metrics, checklist = validate_submission_file(q_file, s_file)
    print("=" * 80)
    print(f"SUBMISSION VALIDATION REPORT: {'PASSED' if is_valid else 'FAILED'}")
    print("=" * 80)
    print(f"Input questions: {metrics['input_questions_count']}")
    print(f"Output records:  {metrics['output_records_count']}")
    print(f"SHA-256:         {metrics['sha256']}")
    print(f"Types:           {metrics['type_breakdown']}")
    print("-" * 80)
    for c in checklist:
        print(f"[{c['status']}] {c['check']:<40} | {c['evidence']}")
    print("=" * 80)
    sys.exit(0 if is_valid else 1)
