# ==============================================================================
# UNIT & NEGATIVE TESTS: INDEPENDENT VALIDATOR
# ==============================================================================
import sys
import unittest

sys.path.insert(0, ".")
from src.v4_0.validator.schema_validator import validate_prediction_schema

class TestIndependentValidator(unittest.TestCase):

    def test_valid_number(self):
        valid, msg = validate_prediction_schema({"id": "q_123", "type": "number", "answer": 150000})
        self.assertTrue(valid, msg)

    def test_valid_date(self):
        valid, msg = validate_prediction_schema({"id": "q_123", "type": "date", "answer": "2025-06-01"})
        self.assertTrue(valid, msg)

    def test_valid_abstain(self):
        valid, msg = validate_prediction_schema({"id": "q_123", "type": "abstain", "answer": None})
        self.assertTrue(valid, msg)

    def test_valid_unanswerable(self):
        valid, msg = validate_prediction_schema({"id": "q_123", "type": "unanswerable", "answer": None})
        self.assertTrue(valid, msg)

    def test_invalid_nan_number(self):
        valid, msg = validate_prediction_schema({"id": "q_123", "type": "number", "answer": float("nan")})
        self.assertFalse(valid)
        self.assertIn("NaN", msg)

    def test_invalid_date_format(self):
        valid, msg = validate_prediction_schema({"id": "q_123", "type": "date", "answer": "01/06/2025"})
        self.assertFalse(valid)
        self.assertIn("ISO YYYY-MM-DD", msg)

    def test_invalid_abstain_with_value(self):
        valid, msg = validate_prediction_schema({"id": "q_123", "type": "abstain", "answer": 0})
        self.assertFalse(valid)
        self.assertIn("must have answer: null", msg)

if __name__ == "__main__":
    unittest.main()
