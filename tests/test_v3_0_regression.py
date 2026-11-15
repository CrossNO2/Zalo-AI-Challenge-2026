"""
DataMate V3.0 — Comprehensive Regression Test Suite
Validates all forensic bug fixes and output compliance per Rulebook §9.
"""
import os
import json
import pytest
import pandas as pd

SUBMISSION_PATH = "submissions/v3_0/submission.jsonl"
QUESTIONS_PATH = "public_test/public_test/questions.jsonl"

def test_submission_line_count_and_unique_ids():
    assert os.path.exists(SUBMISSION_PATH), "Submission file does not exist!"
    with open(SUBMISSION_PATH, "r", encoding="utf-8") as f:
        lines = [json.loads(line.strip()) for line in f]
    assert len(lines) == 1000, f"Expected 1000 lines, got {len(lines)}"
    
    ids = [x["id"] for x in lines]
    assert len(set(ids)) == 1000, "Question IDs are not 100% unique!"
    
    # Check matching with questions.jsonl
    with open(QUESTIONS_PATH, "r", encoding="utf-8") as f:
        pub_ids = [json.loads(l)["id"] for l in f]
    assert ids == pub_ids, "Question IDs do not match questions.jsonl sequence!"

def test_no_value_keys():
    """Confirms no record uses the deprecated 'value' key."""
    with open(SUBMISSION_PATH, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f):
            rec = json.loads(line.strip())
            assert "value" not in rec, f"Line {idx+1} contains illegal 'value' key: {rec}"

def test_substantive_records_have_answer_key():
    """Confirms every non-abstain record has an 'answer' key."""
    with open(SUBMISSION_PATH, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f):
            rec = json.loads(line.strip())
            if rec.get("type") != "abstain":
                assert "answer" in rec, f"Non-abstain record missing 'answer' key: {rec}"
                assert rec["answer"] is not None, f"Answer is None: {rec}"

def test_revenue_semantics_corrections():
    """Confirms known revenue questions use corrected merchandise totals."""
    with open(SUBMISSION_PATH, "r", encoding="utf-8") as f:
        sub_dict = {json.loads(l)["id"]: json.loads(l) for l in f}
        
    # dev_006: q_57632dfbe478 should be 275,770,400 (TongTienHang), NOT 276,585,400 (TongThanhToan)
    assert sub_dict["q_57632dfbe478"]["answer"] == 275770400
    
    # dev_009: q_0bac8c88238d should be 15,582,000 (Giá trị hàng), NOT 15,535,000 (TongTien)
    assert sub_dict["q_0bac8c88238d"]["answer"] == 15582000
    
    # dev_010: q_7e293cd1013a should be 15,120,000 (Cộng), NOT 14,768,000 (Thành tiền)
    assert sub_dict["q_7e293cd1013a"]["answer"] == 15120000

def test_dev014_ambiguous_question_abstains():
    """Confirms q_763243ad81fd is safely abstained."""
    with open(SUBMISSION_PATH, "r", encoding="utf-8") as f:
        sub_dict = {json.loads(l)["id"]: json.loads(l) for l in f}
    assert sub_dict["q_763243ad81fd"]["type"] == "abstain"
