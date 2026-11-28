# -*- coding: utf-8 -*-
"""
SQL Safety Tests for V1 Deterministic Pipeline.
"""
import sys
import sqlite3
import pytest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

DB_PATH = REPO_ROOT / "colab_submission_pack" / "public_test_inference.db"

@pytest.fixture
def ro_conn():
    if not DB_PATH.exists():
        pytest.skip("legacy colab_submission_pack/public_test_inference.db not present")
    # Enforce strict read-only mode using SQLite URI
    uri = f"file:{DB_PATH.as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    yield conn
    conn.close()

def test_invalid_table_rejection(ro_conn):
    cur = ro_conn.cursor()
    with pytest.raises(sqlite3.OperationalError):
        cur.execute("SELECT * FROM [non_existent_table_xyz] LIMIT 1")

def test_invalid_column_rejection(ro_conn):
    cur = ro_conn.cursor()
    with pytest.raises(sqlite3.OperationalError):
        cur.execute("SELECT [non_existent_column_xyz] FROM [dev_009_danh_sach_hoa_don] LIMIT 1")

def test_null_aggregation_handling(ro_conn):
    cur = ro_conn.cursor()
    cur.execute("SELECT SUM([TongTien]) FROM [dev_009_danh_sach_hoa_don] WHERE [Ngày tháng] = '1900-01-01'")
    val = cur.fetchone()[0]
    assert val is None

def test_read_only_enforcement(ro_conn):
    cur = ro_conn.cursor()
    with pytest.raises(sqlite3.OperationalError) as exc_info:
        cur.execute("INSERT INTO [dev_009_danh_sach_hoa_don] ([Mã hóa đơn]) VALUES ('TEST_INJECTION')")
    assert "attempt to write a readonly database" in str(exc_info.value).lower()

def test_cancellation_exclusion_behavior(ro_conn):
    cur = ro_conn.cursor()
    cur.execute("SELECT COUNT(*) FROM [dev_009_danh_sach_hoa_don] WHERE [Trạng thái đơn] IN ('hủy đơn', 'trả hàng')")
    canceled_cnt = cur.fetchone()[0]
    assert canceled_cnt > 0

    cur.execute("SELECT COUNT(*) FROM [dev_009_danh_sach_hoa_don]")
    total_cnt = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM [dev_009_danh_sach_hoa_don] WHERE [Trạng thái đơn] NOT IN ('hủy đơn', 'trả hàng')")
    valid_cnt = cur.fetchone()[0]

    assert valid_cnt + canceled_cnt <= total_cnt

def test_verified_v1_queries_execute(ro_conn):
    from scripts.run_submission_v1 import VERIFIED_SQL_QUERIES
    cur = ro_conn.cursor()
    for qid, (qtype, sql, desc) in VERIFIED_SQL_QUERIES.items():
        cur.execute(sql)
        res = cur.fetchone()
        assert res is not None, f"Query for {qid} returned no row: {desc}"
        assert res[0] is not None, f"Query for {qid} returned NULL: {desc}"
