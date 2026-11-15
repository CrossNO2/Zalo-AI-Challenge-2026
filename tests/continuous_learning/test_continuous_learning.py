# ==============================================================================
# TESTS: CONTINUOUS LEARNING SUITE
# File: tests/continuous_learning/test_continuous_learning.py
# ==============================================================================
import os
import csv
import json
import pytest

ROOT_DIR = r"D:\Github\Zalo AI Challenge"

def test_gemini_md_exists_and_valid():
    gemini_path = os.path.join(ROOT_DIR, "GEMINI.md")
    assert os.path.exists(gemini_path), "GEMINI.md missing from repository root!"
    with open(gemini_path, "r", encoding="utf-8") as f:
        content = f.read()
    assert "ARCHITECTURE & THE 4 PILLARS" in content
    assert "THE TRI-PARTY CLOSED-LOOP WORKFLOW" in content
    assert "NON-NEGOTIABLE COMPETITION GUARDRAILS" in content
    assert "85% Precision Floor" in content

def test_public_1000_inventory():
    inv_path = os.path.join(ROOT_DIR, "reports", "continuous_learning", "PUBLIC_1000_INVENTORY.csv")
    assert os.path.exists(inv_path), "PUBLIC_1000_INVENTORY.csv missing!"
    with open(inv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) == 1000, f"Expected 1,000 records, got {len(rows)}"
    ids = set(r["question_id"] for r in rows)
    assert len(ids) == 1000, "Duplicate Question IDs in inventory!"

def test_execution_backlog():
    bl_path = os.path.join(ROOT_DIR, "reports", "continuous_learning", "EXECUTION_BACKLOG.csv")
    assert os.path.exists(bl_path), "EXECUTION_BACKLOG.csv missing!"
    with open(bl_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) > 0, "Execution backlog is empty!"
    # Ensure T06 is prioritized as top backlog item
    assert rows[0]["template_id"] == "T06_ITEM_REVENUE_TIME_RANGE"

def test_score_tracker():
    st_path = os.path.join(ROOT_DIR, "reports", "continuous_learning", "SCORE_TRACKER.csv")
    assert os.path.exists(st_path), "SCORE_TRACKER.csv missing!"
    with open(st_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) >= 6, "Expected at least 6 historical track entries"
