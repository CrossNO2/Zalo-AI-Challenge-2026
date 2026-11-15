# -*- coding: utf-8 -*-
"""
Test Suite: End-to-End Submission Integrity (Phase Y)
"""
import sys
import json
import hashlib
from pathlib import Path
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))

from submission_validator import validate_submission_file

Q_FILE = REPO_ROOT / "public_test" / "public_test" / "questions.jsonl"
SUB_FILE = REPO_ROOT / "submissions" / "v2_0" / "submission.jsonl"
MANIFEST_FILE = REPO_ROOT / "submissions" / "v2_0" / "manifest.json"


def test_submission_exists_and_matches_manifest():
    assert SUB_FILE.exists(), f"Submission file missing at {SUB_FILE}"
    assert MANIFEST_FILE.exists(), f"Manifest file missing at {MANIFEST_FILE}"

    with open(MANIFEST_FILE, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    with open(SUB_FILE, "rb") as f:
        actual_sha = hashlib.sha256(f.read()).hexdigest()

    assert actual_sha == manifest["sha256"], f"SHA mismatch! {actual_sha} vs {manifest['sha256']}"
    assert manifest["total_records"] == 1000, f"Record count {manifest['total_records']} != 1000"


def test_all_12_competition_criteria():
    is_valid, metrics, checklist = validate_submission_file(str(Q_FILE), str(SUB_FILE))
    failed = [c for c in checklist if c["status"] != "PASS"]
    assert is_valid is True, f"Validation failed with {len(failed)} errors: {failed}"
    assert metrics["output_records_count"] == 1000
