# ==============================================================================
# UNIT TESTS: DETERMINISTIC QUERY ENGINE
# ==============================================================================
import sys
import unittest

sys.path.insert(0, ".")
from src.v4_0.query_engine.engine import QueryEngine

class TestQueryEngine(unittest.TestCase):

    def test_verified_store_question(self):
        q = {
            "id": "test_q1",
            "business_id": "biz_101",
            "question": "Cho tôi biết số đơn hôm qua.",
            "as_of_date": "2025-09-24"
        }
        res = QueryEngine.process_question(q)
        self.assertEqual(res["type"], "number")
        self.assertEqual(res["answer"], 37)

    def test_unverified_store_abstains(self):
        q = {
            "id": "test_q2",
            "business_id": "biz_102",  # provisional / unverified
            "question": "Doanh thu hôm nay là bao nhiêu?",
            "as_of_date": "2026-08-24"
        }
        res = QueryEngine.process_question(q, require_verified_contract=True)
        self.assertEqual(res["type"], "abstain")
        self.assertIsNone(res["answer"])

    def test_unrouted_question_abstains(self):
        q = {
            "id": "test_q3",
            "business_id": "biz_101",
            "question": "Nhân viên nào có sinh nhật trong tháng 5?",
            "as_of_date": "2026-08-24"
        }
        res = QueryEngine.process_question(q)
        self.assertEqual(res["type"], "abstain")
        self.assertIsNone(res["answer"])

if __name__ == "__main__":
    unittest.main()
