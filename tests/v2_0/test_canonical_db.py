# -*- coding: utf-8 -*-
"""
Test Suite: Canonical Database Integrity (Phase Y)
"""
import sqlite3
import pytest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DB_PATH = REPO_ROOT / "data" / "v2_0" / "canonical_v2.db"


@pytest.fixture
def db_conn():
    assert DB_PATH.exists(), f"Database missing at {DB_PATH}"
    conn = sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode=ro", uri=True)
    yield conn
    conn.close()


def test_required_tables_exist(db_conn):
    cur = db_conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type IN ('table', 'view')")
    tables = {r[0] for r in cur.fetchall()}
    
    expected = {
        "calendar",
        "quarantine_records",
        "slv_dev_009_orders",
        "slv_dev_009_daily_reconciliation",
        "slv_dev_004_sales_order_items",
        "slv_dev_002_orders_all",
        "slv_dev_005_orders_all",
        "v_gold_sales_orders",
        "v_gold_sales_order_items"
    }
    missing = expected - tables
    assert not missing, f"Missing required tables/views: {missing}"


def test_dev_009_no_summary_rows(db_conn):
    cur = db_conn.cursor()
    cur.execute("SELECT COUNT(*) FROM slv_dev_009_orders WHERE customer_name LIKE '%Tổng ngày%'")
    count = cur.fetchone()[0]
    assert count == 0, f"slv_dev_009_orders contains {count} summary rows!"


def test_quarantine_has_summary_rows(db_conn):
    cur = db_conn.cursor()
    cur.execute("SELECT COUNT(*) FROM quarantine_records WHERE quarantine_reason LIKE '%POS daily reconciliation row%'")
    count = cur.fetchone()[0]
    assert count == 540, f"Expected 540 quarantined summary rows, found {count}"


def test_calendar_row_count(db_conn):
    cur = db_conn.cursor()
    cur.execute("SELECT COUNT(*) FROM calendar")
    count = cur.fetchone()[0]
    assert count == 1461, f"Expected 1461 calendar dates, found {count}"
