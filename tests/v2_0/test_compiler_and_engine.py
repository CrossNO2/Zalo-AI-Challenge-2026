# -*- coding: utf-8 -*-
"""
Test Suite: Compiler, Engine, and Answer Validator (Phase Y)
"""
import sys
import pytest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from datamate_v2.schemas.query_plan import StructuredQueryPlan, IntentEnum, QueryTypeEnum, FilterCondition, SortSpec
from datamate_v2.compiler.sql_compiler import SQLCompiler
from datamate_v2.engine.execution_engine import ExecutionEngine
from datamate_v2.validator.answer_validator import AnswerValidator

DB_PATH = REPO_ROOT / "data" / "v2_0" / "canonical_v2.db"


def test_sql_compiler_whitelist_rejection():
    compiler = SQLCompiler()
    # Plan attempting to query unauthorized table
    plan = StructuredQueryPlan(
        question_id="test_injection",
        store_id="dev_009",
        target_table="sqlite_master",
        intent=IntentEnum.REVENUE,
        query_type=QueryTypeEnum.NUMBER,
        metric="sql",
        confidence=1.0
    )
    with pytest.raises(ValueError, match="not in allowed canonical tables"):
        compiler.compile(plan)


def test_engine_read_only_execution():
    engine = ExecutionEngine(DB_PATH)
    plan = StructuredQueryPlan(
        question_id="q_test_date",
        store_id="dev_009",
        target_table="slv_dev_009_orders",
        intent=IntentEnum.DATE_LOOKUP,
        query_type=QueryTypeEnum.DATE,
        metric="order_date",
        dimensions=["order_date"],
        filters=[
            FilterCondition(field="order_date", operator="BETWEEN", value=["2025-08-01", "2025-08-31"]),
            FilterCondition(field="order_status", operator="NOT IN", value=["hủy đơn", "trả hàng"])
        ],
        sort=SortSpec(field="SUM(item_value)", direction="DESC"),
        limit=1,
        confidence=1.0
    )
    res = engine.execute_plan(plan)
    assert res["id"] == "q_test_date"
    assert res["type"] == "date"
    assert res["answer"] == "2025-08-30"


def test_answer_validator_checks():
    validator = AnswerValidator()
    
    # Valid number
    valid, _ = validator.validate_record({"id": "q1", "type": "number", "answer": 12345})
    assert valid is True
    
    # Invalid null number
    valid, msg = validator.validate_record({"id": "q2", "type": "number", "answer": None})
    assert valid is False
    
    # Valid abstain
    valid, _ = validator.validate_record({"id": "q3", "type": "abstain"})
    assert valid is True
