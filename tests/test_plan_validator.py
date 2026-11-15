import os
import sys
import unittest
import json

# Ensure src/ is on path
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(REPO_ROOT, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from validator import PlanValidator, ValidationStatus

class TestPlanValidator(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.validator = PlanValidator(repo_root=REPO_ROOT)

    def _base_plan(self, intent="METRIC_AGGREGATE"):
        return {
            "schema_version": "v1.0",
            "question_id": "q_test_001",
            "business_id": "dev_002",
            "as_of_date": "2025-03-04",
            "target_type": "number",
            "intent": intent,
            "metric": "gross_revenue",
            "aggregation": "SUM",
            "dimension": None,
            "time_window": {
                "type": "TODAY",
                "start_date": "2025-03-04",
                "end_date": "2025-03-04",
                "year": 2025,
                "month": 3,
                "quarter": 1,
                "relative_days": None,
                "calendar_ref": None
            },
            "comparison": None,
            "filters": [],
            "ranking": None,
            "detail_attribute": None,
            "unanswerable_context": None,
            "clarification_state": "NONE",
            "plan_metadata": None
        }

    # 1. Intent Tests (Positive)
    def test_intent_metric_aggregate(self):
        plan = self._base_plan("METRIC_AGGREGATE")
        res = self.validator.validate(plan)
        self.assertTrue(res.is_valid)
        self.assertEqual(res.status, ValidationStatus.VALID)

    def test_intent_group_by_ranking(self):
        plan = self._base_plan("GROUP_BY_RANKING")
        plan["dimension"] = "product"
        plan["target_type"] = "string"
        plan["ranking"] = {
            "criteria": [
                {"field": "METRIC", "direction": "DESC"},
                {"field": "CODE", "direction": "ASC"}
            ],
            "limit": 1
        }
        res = self.validator.validate(plan)
        self.assertTrue(res.is_valid)
        self.assertEqual(res.status, ValidationStatus.VALID)

    def test_intent_group_by_breakdown(self):
        plan = self._base_plan("GROUP_BY_BREAKDOWN")
        plan["dimension"] = "category"
        plan["target_type"] = "table"
        res = self.validator.validate(plan)
        self.assertTrue(res.is_valid)
        self.assertEqual(res.status, ValidationStatus.VALID)

    def test_intent_period_comparison(self):
        plan = self._base_plan("PERIOD_COMPARISON")
        plan["target_type"] = "percent"
        plan["comparison"] = {
            "type": "PERCENT_GROWTH",
            "baseline_period": "PREVIOUS_PERIOD",
            "current_period_override": None
        }
        res = self.validator.validate(plan)
        self.assertTrue(res.is_valid)
        self.assertEqual(res.status, ValidationStatus.VALID)

    def test_intent_cumulative_status(self):
        plan = self._base_plan("CUMULATIVE_STATUS")
        plan["business_id"] = "dev_004"  # Has debt table
        plan["metric"] = "receivables_balance"
        plan["dimension"] = "customer"
        plan["time_window"] = {
            "type": "CUMULATIVE_AS_OF",
            "start_date": None,
            "end_date": "2025-03-04",
            "year": 2025,
            "month": 3,
            "quarter": 1,
            "relative_days": None,
            "calendar_ref": None
        }
        res = self.validator.validate(plan)
        self.assertTrue(res.is_valid)
        self.assertEqual(res.status, ValidationStatus.VALID)

    def test_intent_detail_lookup(self):
        plan = self._base_plan("DETAIL_LOOKUP")
        plan["metric"] = None
        plan["target_type"] = "string"
        plan["dimension"] = "order"
        plan["detail_attribute"] = "order_status"
        plan["filters"] = [
            {"field": "order_id", "operator": "EQUALS", "value": "HD_999"}
        ]
        res = self.validator.validate(plan)
        self.assertTrue(res.is_valid)
        self.assertEqual(res.status, ValidationStatus.VALID)

    def test_intent_unanswerable(self):
        plan = self._base_plan("UNANSWERABLE")
        plan["metric"] = None
        plan["target_type"] = "unanswerable"
        plan["unanswerable_context"] = {
            "reason_category": "FUTURE_DATE_BEYOND_DATA",
            "detail": "Asking for next year's forecast"
        }
        res = self.validator.validate(plan)
        self.assertTrue(res.is_valid)
        self.assertEqual(res.status, ValidationStatus.UNANSWERABLE)

    # 2. Time Window Tests
    def test_time_window_yesterday(self):
        plan = self._base_plan("METRIC_AGGREGATE")
        plan["as_of_date"] = "2025-03-04"
        plan["time_window"] = {
            "type": "YESTERDAY",
            "start_date": "2025-03-03",
            "end_date": "2025-03-03",
            "year": 2025,
            "month": 3,
            "quarter": 1,
            "relative_days": None,
            "calendar_ref": None
        }
        res = self.validator.validate(plan)
        self.assertTrue(res.is_valid)

    def test_time_window_month_active(self):
        plan = self._base_plan("METRIC_AGGREGATE")
        plan["as_of_date"] = "2025-03-15"
        plan["time_window"] = {
            "type": "MONTH",
            "start_date": "2025-03-01",
            "end_date": "2025-03-15",
            "year": 2025,
            "month": 3,
            "quarter": 1,
            "relative_days": None,
            "calendar_ref": None
        }
        res = self.validator.validate(plan)
        self.assertTrue(res.is_valid)

    def test_time_window_month_completed(self):
        plan = self._base_plan("METRIC_AGGREGATE")
        plan["as_of_date"] = "2025-05-10"
        plan["time_window"] = {
            "type": "MONTH",
            "start_date": "2025-02-01",
            "end_date": "2025-02-28",
            "year": 2025,
            "month": 2,
            "quarter": 1,
            "relative_days": None,
            "calendar_ref": None
        }
        res = self.validator.validate(plan)
        self.assertTrue(res.is_valid)

    def test_time_window_tet_holiday(self):
        plan = self._base_plan("METRIC_AGGREGATE")
        plan["time_window"] = {
            "type": "TET_HOLIDAY",
            "start_date": None,
            "end_date": None,
            "year": 2025,
            "month": None,
            "quarter": None,
            "relative_days": None,
            "calendar_ref": "calendar.csv"
        }
        res = self.validator.validate(plan)
        self.assertTrue(res.is_valid)

    # 3. Clarification States
    def test_clarification_needs_clarification(self):
        plan = self._base_plan("METRIC_AGGREGATE")
        plan["clarification_state"] = "NEEDS_CLARIFICATION"
        res = self.validator.validate(plan)
        self.assertTrue(res.is_valid)
        self.assertEqual(res.status, ValidationStatus.NEEDS_CLARIFICATION)

    def test_clarification_unresolved_ambiguity(self):
        plan = self._base_plan("METRIC_AGGREGATE")
        plan["clarification_state"] = "UNRESOLVED_AMBIGUITY"
        res = self.validator.validate(plan)
        self.assertTrue(res.is_valid)
        self.assertEqual(res.status, ValidationStatus.UNRESOLVED_AMBIGUITY)

    # 4. Negative Schema & Context Tests
    def test_neg_missing_metric(self):
        plan = self._base_plan("METRIC_AGGREGATE")
        plan["metric"] = None
        res = self.validator.validate(plan)
        self.assertFalse(res.is_valid)
        self.assertEqual(res.status, ValidationStatus.INVALID_SCHEMA)

    def test_neg_additional_property(self):
        plan = self._base_plan("METRIC_AGGREGATE")
        plan["sql_injection_attempt"] = "DROP TABLE users;"
        res = self.validator.validate(plan)
        self.assertFalse(res.is_valid)
        self.assertEqual(res.status, ValidationStatus.INVALID_SCHEMA)

    def test_neg_temporal_order_violation(self):
        plan = self._base_plan("METRIC_AGGREGATE")
        plan["time_window"]["start_date"] = "2025-03-05"
        plan["time_window"]["end_date"] = "2025-03-02"
        res = self.validator.validate(plan)
        self.assertFalse(res.is_valid)
        self.assertEqual(res.status, ValidationStatus.INVALID_CONTEXT)
        self.assertTrue(any("start_date" in err for err in res.context_errors))

    def test_neg_future_date_violation(self):
        plan = self._base_plan("METRIC_AGGREGATE")
        plan["as_of_date"] = "2025-03-04"
        plan["time_window"]["start_date"] = "2025-03-05"
        plan["time_window"]["end_date"] = "2025-03-05"
        res = self.validator.validate(plan)
        self.assertFalse(res.is_valid)
        self.assertEqual(res.status, ValidationStatus.INVALID_CONTEXT)
        self.assertTrue(any("Future date violation" in err for err in res.context_errors))

    def test_neg_shop_debt_capability_mismatch(self):
        plan = self._base_plan("CUMULATIVE_STATUS")
        plan["business_id"] = "dev_001"  # No debt table!
        plan["metric"] = "receivables_balance"
        plan["time_window"] = {
            "type": "CUMULATIVE_AS_OF",
            "start_date": None,
            "end_date": "2025-03-04",
            "year": 2025,
            "month": 3,
            "quarter": 1,
            "relative_days": None,
            "calendar_ref": None
        }
        res = self.validator.validate(plan)
        self.assertFalse(res.is_valid)
        self.assertEqual(res.status, ValidationStatus.INVALID_CONTEXT)
        self.assertTrue(any("Capability mismatch" in err for err in res.context_errors))

    def test_neg_controlled_identifier_violation(self):
        plan = self._base_plan("METRIC_AGGREGATE")
        plan["filters"] = [
            {"field": "unknown_physical_db_col", "operator": "EQUALS", "value": "test"}
        ]
        res = self.validator.validate(plan)
        self.assertFalse(res.is_valid)
        self.assertEqual(res.status, ValidationStatus.INVALID_SCHEMA)

    def test_neg_contradictory_clarification_unanswerable(self):
        plan = self._base_plan("UNANSWERABLE")
        plan["target_type"] = "unanswerable"
        plan["unanswerable_context"] = {"reason_category": "FUTURE_DATE_BEYOND_DATA"}
        plan["clarification_state"] = "NEEDS_CLARIFICATION"  # Contradictory!
        res = self.validator.validate(plan)
        self.assertFalse(res.is_valid)

if __name__ == "__main__":
    unittest.main()
