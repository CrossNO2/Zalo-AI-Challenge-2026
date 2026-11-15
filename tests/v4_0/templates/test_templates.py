# ==============================================================================
# UNIT TESTS: TEMPLATE ENGINE
# ==============================================================================
import sys
import unittest

sys.path.insert(0, ".")
from src.v4_0.templates.registry import TemplateRegistry

class TestTemplateEngine(unittest.TestCase):

    def test_registry_registration(self):
        t01 = TemplateRegistry.get("T01_STORE_REVENUE_TIME_RANGE")
        self.assertIsNotNone(t01)
        self.assertEqual(t01.expected_output_type, "number")

        t02 = TemplateRegistry.get("T02_STORE_ORDER_COUNT_TIME_RANGE")
        self.assertIsNotNone(t02)
        self.assertEqual(t02.expected_output_type, "number")

        t09 = TemplateRegistry.get("T09_PEAK_METRIC_DATE")
        self.assertIsNotNone(t09)
        self.assertEqual(t09.expected_output_type, "date")

        t24 = TemplateRegistry.get("T24_UNANSWERABLE_DATA_MISSING")
        self.assertIsNotNone(t24)
        self.assertEqual(t24.expected_output_type, "unanswerable")

    def test_unanswerable_execution(self):
        t24 = TemplateRegistry.get("T24_UNANSWERABLE_DATA_MISSING")
        ans = t24.execute("biz_101", {"original_question": "khách hàng ở đâu"})
        self.assertIsNone(ans)

    def test_dev_009_revenue_execution(self):
        t01 = TemplateRegistry.get("T01_STORE_REVENUE_TIME_RANGE")
        frame = {
            "original_question": "Doanh thu tháng 2/2025 là bao nhiêu?",
            "as_of_date": "2026-06-24"
        }
        rev = t01.execute("dev_009", frame)
        self.assertEqual(rev, 611276000)

    def test_biz_101_order_count_execution(self):
        t02 = TemplateRegistry.get("T02_STORE_ORDER_COUNT_TIME_RANGE")
        frame = {
            "original_question": "e so don hang quy 4/2025 la bao nhiu vay",
            "as_of_date": "2026-08-24"
        }
        cnt = t02.execute("biz_101", frame)
        self.assertEqual(cnt, 4032)

if __name__ == "__main__":
    unittest.main()
