# -*- coding: utf-8 -*-
"""
DataMate V2.1-A: Automated Regression Test Suite
Validates fix of known defects, summary isolation, and non-regression of all 22 historical answers.
"""
import sys
import json
import sqlite3
import hashlib
from pathlib import Path
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DB_V20 = REPO_ROOT / "data" / "v2_0" / "canonical_v2.db"
DB_V21 = REPO_ROOT / "data" / "v2_1" / "canonical_v2_1.db"
SUB_V20 = REPO_ROOT / "submissions" / "v2_0" / "submission.jsonl"
SUB_V21 = REPO_ROOT / "submissions" / "v2_1" / "submission.jsonl"
MANIFEST_V21 = REPO_ROOT / "submissions" / "v2_1" / "manifest.json"


# 1. Test Immutability of V2.0
def test_v20_immutability():
    expected_v20_sha = "4d2091ab5a8a06f53ef13f0ab29e5f1825dd59597174e8b4bcecb9ec719faedb"
    assert SUB_V20.exists(), "V2.0 submission file missing!"
    with open(SUB_V20, "rb") as f:
        actual_sha = hashlib.sha256(f.read()).hexdigest()
    assert actual_sha == expected_v20_sha, f"V2.0 was modified! {actual_sha} != {expected_v20_sha}"


# 2. Test dev_001 Fixes
def test_dev001_revenue_november_2025():
    conn = sqlite3.connect(f"file:{DB_V21.as_posix()}?mode=ro", uri=True)
    cur = conn.cursor()
    cur.execute("""
        SELECT SUM(line_total) FROM slv_dev_001_sales
        WHERE order_date LIKE '2025-11-%'
          AND (order_status IS NULL OR order_status NOT IN ('Huỷ', 'hủy', 'Đã hủy', 'trả hàng'))
    """)
    val = cur.fetchone()[0]
    conn.close()
    assert val == 301865700, f"Expected 301,865,700, got {val}"


def test_dev001_revenue_january_2026():
    conn = sqlite3.connect(f"file:{DB_V21.as_posix()}?mode=ro", uri=True)
    cur = conn.cursor()
    cur.execute("""
        SELECT SUM(line_total) FROM slv_dev_001_sales
        WHERE order_date LIKE '2026-01-%'
          AND (order_status IS NULL OR order_status NOT IN ('Huỷ', 'hủy', 'Đã hủy', 'trả hàng'))
    """)
    val = cur.fetchone()[0]
    conn.close()
    assert val == 301576200, f"Expected 301,576,200, got {val}"


# 3. Test dev_001 Heineken
def test_dev001_heineken_revenue():
    conn = sqlite3.connect(f"file:{DB_V21.as_posix()}?mode=ro", uri=True)
    cur = conn.cursor()
    cur.execute("""
        SELECT SUM(line_total) FROM slv_dev_001_sales
        WHERE product_name LIKE '%Bia Heineken 330ml%'
          AND order_date LIKE '2025-07-%'
          AND (order_status IS NULL OR order_status NOT IN ('Huỷ', 'hủy', 'Đã hủy', 'trả hàng'))
    """)
    val = cur.fetchone()[0]
    conn.close()
    assert val == 2491000, f"Expected 2,491,000, got {val}"


# 4. Test dev_009 Isolation
def test_dev009_summary_isolation():
    conn = sqlite3.connect(f"file:{DB_V21.as_posix()}?mode=ro", uri=True)
    cur = conn.cursor()
    # Orders table has 0 summary rows
    cur.execute("SELECT COUNT(*) FROM slv_dev_009_orders WHERE customer_name LIKE '%Tổng ngày%'")
    assert cur.fetchone()[0] == 0
    # Quarantine table has exactly 540 summary rows
    cur.execute("SELECT COUNT(*) FROM quarantine_records WHERE store_id = 'dev_009'")
    assert cur.fetchone()[0] == 540
    conn.close()


# 5. Test dev_001 Quarantine
def test_dev001_summary_quarantine():
    conn = sqlite3.connect(f"file:{DB_V21.as_posix()}?mode=ro", uri=True)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM quarantine_records WHERE store_id = 'dev_001'")
    assert cur.fetchone()[0] == 554
    conn.close()


# 6. Test Non-Regression of All 22 Historical Correct Answers
def test_all_22_historical_answers_preserved():
    HISTORICAL_VERIFIED = {
        "q_01d1fc600b26": 2491000,
        "q_0329c9711c55": 108,
        "q_0b0081426a17": 12823000,
        "q_0bac8c88238d": 15535000,
        "q_128fd07d838e": 44,
        "q_318e4b474262": 15753000,
        "q_37a4aca072a6": 3316,
        "q_48469d4fc5d1": "2025-08-30",
        "q_545c34b86eb0": 4080,
        "q_599dbed4790f": 39,
        "q_5cb9576befc6": 500782000,
        "q_66ee0467ce9e": 55,
        "q_7dbd343490cd": 4205,
        "q_8620011d3670": 611276000,
        "q_88aeb2f7b1a7": 17912000,
        "q_a13017cca903": 2007153000,
        "q_acfd51bb9870": 10706000,
        "q_c04e8d3d46b0": 558558500,
        "q_c4b294bc0479": 1480662000,
        "q_d29c19d6d13e": 1815020000,
        "q_dfe6c970b819": "2025-01-29",
        "q_eb7f3881e7e9": "2025-06-28"
    }
    sub_records = {json.loads(line)["id"]: json.loads(line) for line in open(SUB_V21, encoding="utf-8") if line.strip()}
    for qid, exp_ans in HISTORICAL_VERIFIED.items():
        act_ans = sub_records[qid]["answer"]
        assert act_ans == exp_ans, f"Regression on {qid}: expected {exp_ans}, got {act_ans}"


# 7. Test Exactly 2 Diffs Between V2.0 and V2.1
def test_exactly_two_diffs_between_v20_and_v21():
    v20 = {json.loads(l)["id"]: json.loads(l) for l in open(SUB_V20, encoding="utf-8") if l.strip()}
    v21 = {json.loads(l)["id"]: json.loads(l) for l in open(SUB_V21, encoding="utf-8") if l.strip()}
    diffs = [k for k in v20 if v20[k] != v21[k]]
    assert set(diffs) == {"q_49b8346acb90", "q_4cffc6443c2c"}
