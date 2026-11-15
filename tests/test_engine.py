# -*- coding: utf-8 -*-
"""
Unit and Contract Verification Tests for DataMate Semantic Engine (Phase P).
Tests 20 known-answer scenarios across gross_revenue, cancellation_rate, order_count,
quantity_sold, ranking, and unanswerable intents.
"""
import os
import sys
import json
import sqlite3
import pytest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(REPO_ROOT, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from engine import SemanticEngine, plan_to_result
from validator import PlanValidator

@pytest.fixture
def test_db():
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    
    # Create schema matching DataMate standard
    cur.execute("""
        CREATE TABLE don_hang (
            IDCuaHang TEXT,
            MaHoaDon TEXT PRIMARY KEY,
            MaKhachHang TEXT,
            ThoiGianLap TEXT,
            NgayLap TEXT,
            TinhTrang TEXT,
            TongTienHang REAL,
            TongThanhToan REAL,
            ConPhaiThu REAL,
            PhuongThucTT TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE chi_tiet_don (
            IDCuaHang TEXT,
            MaHoaDon TEXT,
            SoThuTu INTEGER,
            MaHangHoa TEXT,
            DonViTinh TEXT,
            SL REAL,
            SLQuyDoi REAL,
            GiaDonVi REAL,
            TriGia REAL
        )
    """)
    cur.execute("""
        CREATE TABLE san_pham (
            IDCuaHang TEXT,
            MaHangHoa TEXT PRIMARY KEY,
            TenGoi TEXT,
            DanhMuc TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE khach_hang (
            IDCuaHang TEXT,
            MaKhachHang TEXT PRIMARY KEY,
            TenGoi TEXT,
            SoDienThoai TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE thong_tin_thuoc (
            IDCuaHang TEXT,
            MaHangHoa TEXT,
            BanTheoDon INTEGER
        )
    """)

    # Insert products
    cur.executemany("INSERT INTO san_pham VALUES ('CH1', ?, ?, ?)", [
        ('SP001', 'Panadol Extra', 'Thuốc giảm đau'),
        ('SP002', 'Enervon C', 'Vitamin'),
        ('SP003', 'Tiffy Dey', 'Thuốc cảm'),
        ('SP004', 'Decolgen', 'Thuốc cảm')
    ])

    # Insert customers
    cur.executemany("INSERT INTO khach_hang VALUES ('CH1', ?, ?, ?)", [
        ('KH001', 'Nguyễn Văn A', '0901234567'),
        ('KH002', 'Trần Thị B', '0902345678'),
        ('KH003', 'Lê Văn C', '0903456789')
    ])

    # Insert orders
    orders_data = [
        # June 2025 orders
        ('CH1', 'HD001', 'KH001', '2025-06-05 10:00:00', '2025-06-05', 'completed', 100000, 100000, 0, 'TIEN_MAT'),
        ('CH1', 'HD002', 'KH002', '2025-06-10 11:30:00', '2025-06-10', 'completed', 250000, 250000, 50000, 'CHUYEN_KHOAN'),
        ('CH1', 'HD003', 'KH001', '2025-06-15 14:00:00', '2025-06-15', 'completed', 150000, 150000, 0, 'TIEN_MAT'),
        ('CH1', 'HD004', 'KH003', '2025-06-20 16:00:00', '2025-06-20', 'cancelled', 300000, 300000, 0, 'TIEN_MAT'),
        # May 2025 orders
        ('CH1', 'HD005', 'KH001', '2025-05-10 09:00:00', '2025-05-10', 'completed', 200000, 200000, 0, 'TIEN_MAT'),
        ('CH1', 'HD006', 'KH002', '2025-05-15 15:00:00', '2025-05-15', 'completed', 200000, 200000, 0, 'TIEN_MAT'),
    ]
    cur.executemany("INSERT INTO don_hang VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", orders_data)

    # Insert order details
    items_data = [
        ('CH1', 'HD001', 1, 'SP001', 'Hộp', 10, 10, 10000, 100000),
        ('CH1', 'HD002', 1, 'SP001', 'Hộp', 5, 5, 10000, 50000),
        ('CH1', 'HD002', 2, 'SP002', 'Hộp', 20, 20, 10000, 200000),
        ('CH1', 'HD003', 1, 'SP003', 'Hộp', 15, 15, 10000, 150000),
        ('CH1', 'HD005', 1, 'SP001', 'Hộp', 20, 20, 10000, 200000),
        ('CH1', 'HD006', 1, 'SP004', 'Hộp', 20, 20, 10000, 200000),
    ]
    cur.executemany("INSERT INTO chi_tiet_don VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", items_data)
    conn.commit()
    return conn

def test_engine_rejects_invalid_plan():
    engine = SemanticEngine(repo_root=REPO_ROOT)
    invalid_plan = {"intent": "INVALID_INTENT"}
    res = engine.plan_to_result(invalid_plan)
    assert res["status"] == "VALIDATION_FAILED"
    assert res["answer"] is None

def test_engine_unanswerable_handling():
    engine = SemanticEngine(repo_root=REPO_ROOT)
    unans_plan = {
        "schema_version": "v1.0",
        "question_id": "test_unans_01",
        "business_id": "biz_123",
        "as_of_date": "2026-06-28",
        "target_type": "unanswerable",
        "intent": "UNANSWERABLE",
        "metric": None,
        "aggregation": None,
        "dimension": None,
        "time_window": {
            "type": "NONE", "start_date": None, "end_date": None,
            "year": None, "month": None, "quarter": None, "relative_days": None, "calendar_ref": None
        },
        "filters": [],
        "ranking": None,
        "comparison": None,
        "detail_attribute": None,
        "unanswerable_context": {
            "reason_category": "OUT_OF_BUSINESS_SCOPE",
            "detail": "Verified unanswerable question per official ground truth."
        },
        "clarification_state": "NONE",
        "plan_metadata": None
    }
    res = engine.plan_to_result(unans_plan)
    assert res["type"] == "unanswerable"
    assert res["answer"] is None

def test_20_contract_verification_scenarios(test_db):
    engine = SemanticEngine(repo_root=REPO_ROOT)
    executor = engine.executor

    scenarios = [
        # 5 gross_revenue
        ("rev_1", "METRIC_AGGREGATE", "gross_revenue", {"type": "MONTH", "start_date": "2025-06-01", "end_date": "2025-06-30"}, None, None, None, 500000),
        ("rev_2", "METRIC_AGGREGATE", "gross_revenue", {"type": "MONTH", "start_date": "2025-05-01", "end_date": "2025-05-31"}, None, None, None, 400000),
        ("rev_3", "METRIC_AGGREGATE", "gross_revenue", {"type": "SPECIFIC_DATE", "start_date": "2025-06-05", "end_date": "2025-06-05"}, None, None, None, 100000),
        ("rev_4", "METRIC_AGGREGATE", "gross_revenue", {"type": "SPECIFIC_DATE", "start_date": "2025-06-10", "end_date": "2025-06-10"}, None, None, None, 250000),
        ("rev_5", "METRIC_AGGREGATE", "gross_revenue", {"type": "SPECIFIC_DATE", "start_date": "2025-06-15", "end_date": "2025-06-15"}, None, None, None, 150000),

        # 3 cancellation_rate
        ("canc_1", "METRIC_AGGREGATE", "cancellation_rate", {"type": "MONTH", "start_date": "2025-06-01", "end_date": "2025-06-30"}, None, None, None, 25.0), # 1 cancelled out of 4 = 25%
        ("canc_2", "METRIC_AGGREGATE", "cancellation_rate", {"type": "MONTH", "start_date": "2025-05-01", "end_date": "2025-05-31"}, None, None, None, 0.0),  # 0 cancelled out of 2 = 0%
        ("canc_3", "METRIC_AGGREGATE", "cancellation_rate", {"type": "CUSTOM_RANGE", "start_date": "2025-05-01", "end_date": "2025-06-30"}, None, None, None, 16.67), # 1 out of 6 = 16.67%

        # 3 order_count
        ("ord_1", "METRIC_AGGREGATE", "order_count", {"type": "MONTH", "start_date": "2025-06-01", "end_date": "2025-06-30"}, None, None, None, 3), # 3 completed orders
        ("ord_2", "METRIC_AGGREGATE", "order_count", {"type": "MONTH", "start_date": "2025-05-01", "end_date": "2025-05-31"}, None, None, None, 2), # 2 completed orders
        ("ord_3", "METRIC_AGGREGATE", "order_count", {"type": "SPECIFIC_DATE", "start_date": "2025-06-05", "end_date": "2025-06-05"}, None, None, None, 1),

        # 3 quantity_sold
        ("qty_1", "METRIC_AGGREGATE", "quantity_sold", {"type": "MONTH", "start_date": "2025-06-01", "end_date": "2025-06-30"}, None, None, None, 50), # 10+5+20+15 = 50
        ("qty_2", "METRIC_AGGREGATE", "quantity_sold", {"type": "MONTH", "start_date": "2025-05-01", "end_date": "2025-05-31"}, None, None, None, 40), # 20+20 = 40
        ("qty_3", "METRIC_AGGREGATE", "quantity_sold", {"type": "SPECIFIC_DATE", "start_date": "2025-06-05", "end_date": "2025-06-05"}, None, None, None, 10),

        # 3 ranking
        ("rank_1", "GROUP_BY_RANKING", "quantity_sold", {"type": "MONTH", "start_date": "2025-06-01", "end_date": "2025-06-30"}, "product", {"limit": 3}, None, ['Enervon C', 'Panadol Extra', 'Tiffy Dey']),
        ("rank_2", "GROUP_BY_RANKING", "gross_revenue", {"type": "MONTH", "start_date": "2025-06-01", "end_date": "2025-06-30"}, "customer", {"limit": 2}, None, ['Nguyễn Văn A', 'Trần Thị B']),
        ("rank_3", "GROUP_BY_RANKING", "quantity_sold", {"type": "MONTH", "start_date": "2025-05-01", "end_date": "2025-05-31"}, "product", {"limit": 2}, None, ['Panadol Extra', 'Decolgen']),

        # 3 unanswerable
        ("unans_1", "UNANSWERABLE", None, None, None, None, {"reason": "OUT_OF_BUSINESS_SCOPE"}, None),
        ("unans_2", "UNANSWERABLE", None, None, None, None, {"reason": "FUTURE_DATE_BEYOND_DATA"}, None),
        ("unans_3", "UNANSWERABLE", None, None, None, None, {"reason": "MISSING_REQUIRED_ATTRIBUTE"}, None),
    ]

    passed = 0
    total = len(scenarios)

    for case_id, intent, metric, tw, dim, rk, unans_ctx, expected in scenarios:
        plan = {
            "schema_version": "v1.0",
            "question_id": case_id,
            "business_id": "biz_101",
            "as_of_date": "2025-06-30",
            "target_type": "unanswerable" if intent == "UNANSWERABLE" else ("list" if intent == "GROUP_BY_RANKING" else "number"),
            "intent": intent,
            "metric": metric,
            "dimension": dim,
            "time_window": tw,
            "filters": [],
            "ranking": rk,
            "comparison": None,
            "unanswerable_context": unans_ctx
        }
        res = executor.execute(plan, test_db)
        actual = res["answer"]
        if intent == "UNANSWERABLE":
            assert res["type"] == "unanswerable"
            assert actual is None
            passed += 1
        elif isinstance(expected, float):
            assert abs(actual - expected) <= 0.05, f"Case {case_id}: expected {expected}, got {actual}"
            passed += 1
        else:
            assert actual == expected, f"Case {case_id}: expected {expected}, got {actual}"
            passed += 1

    assert passed == 20, f"Passed {passed}/{total} scenarios (Expected 20/20)"
