# ==============================================================================
# UNIT & NEGATIVE TESTS: DATA LAYER PARSERS
# ==============================================================================
import sys
import unittest

sys.path.insert(0, ".")
from src.v4_0.data_layer.parsers import clean_money, parse_iso_date, parse_date_range, round_half_up

class TestDataLayerParsers(unittest.TestCase):

    def test_clean_money_standard(self):
        self.assertEqual(clean_money(150000), 150000.0)
        self.assertEqual(clean_money("560,000"), 560000.0)
        self.assertEqual(clean_money("560.000"), 560000.0)
        self.assertEqual(clean_money("1,250,000.50"), 1250000.50)

    def test_clean_money_vietnamese_units(self):
        self.assertEqual(clean_money("15tr"), 15000000.0)
        self.assertEqual(clean_money("1.5tr"), 1500000.0)
        self.assertEqual(clean_money("200k"), 200000.0)
        self.assertEqual(clean_money("45.5k"), 45500.0)
        self.assertEqual(clean_money("50000 đ"), 50000.0)
        self.assertEqual(clean_money("50000VND"), 50000.0)

    def test_clean_money_negatives_and_nulls(self):
        self.assertEqual(clean_money(None), 0.0)
        self.assertEqual(clean_money(""), 0.0)
        self.assertEqual(clean_money("invalid"), 0.0)
        self.assertEqual(clean_money("-50,000"), -50000.0)

    def test_parse_iso_date(self):
        self.assertEqual(parse_iso_date("2025-06-01"), "2025-06-01")
        self.assertEqual(parse_iso_date("2025-06-01 14:30:00"), "2025-06-01")
        self.assertEqual(parse_iso_date("01/06/2025"), "2025-06-01")
        self.assertEqual(parse_iso_date("1/6/2025"), "2025-06-01")
        self.assertEqual(parse_iso_date("1 thg 6 2025"), "2025-06-01")
        self.assertEqual(parse_iso_date("15 tháng 08 2025"), "2025-08-15")
        self.assertIsNone(parse_iso_date(None))
        self.assertIsNone(parse_iso_date("invalid_date"))

    def test_parse_date_range_relative(self):
        s, e = parse_date_range("Doanh thu hôm nay là bao nhiêu?", "2026-08-24")
        self.assertEqual(s, "2026-08-24")
        self.assertEqual(e, "2026-08-24")

        s, e = parse_date_range("Cho tôi biết số đơn hôm qua", "2026-08-24")
        self.assertEqual(s, "2026-08-23")
        self.assertEqual(e, "2026-08-23")

    def test_parse_date_range_month_and_quarter(self):
        s, e = parse_date_range("Doanh thu tháng 5/2025 là bao nhiêu", "2026-08-24")
        self.assertEqual(s, "2025-05-01")
        self.assertEqual(e, "2025-05-31")

        s, e = parse_date_range("Số đơn quý 4/2025", "2026-08-24")
        self.assertEqual(s, "2025-10-01")
        self.assertEqual(e, "2025-12-31")

    def test_round_half_up(self):
        self.assertEqual(round_half_up(10.4), 10)
        self.assertEqual(round_half_up(10.5), 11)
        self.assertEqual(round_half_up("611276000.0"), 611276000)
        self.assertIsNone(round_half_up(None))

if __name__ == "__main__":
    unittest.main()
