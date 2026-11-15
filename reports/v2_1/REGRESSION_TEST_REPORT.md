# DATAMATE V2.1 — REGRESSION TEST REPORT

**Document ID:** `REP-V21-REG-001`  
**Test Suite:** `tests/v2_1/test_regression_v2_1.py`  
**Framework:** `pytest 9.2.0`  
**Execution Runtime:** Python 3.12.10 (Windows 11)  
**Overall Verdict:** **`PASS` (8 / 8 Tests Passed in 0.08s)**  

---

## 1. Test Execution Summary

```
tests/v2_1/test_regression_v2_1.py::test_v20_immutability PASSED         [ 12%]
tests/v2_1/test_regression_v2_1.py::test_dev001_revenue_november_2025 PASSED [ 25%]
tests/v2_1/test_regression_v2_1.py::test_dev001_revenue_january_2026 PASSED [ 37%]
tests/v2_1/test_regression_v2_1.py::test_dev001_heineken_revenue PASSED  [ 50%]
tests/v2_1/test_regression_v2_1.py::test_dev009_summary_isolation PASSED [ 62%]
tests/v2_1/test_regression_v2_1.py::test_dev001_summary_quarantine PASSED [ 75%]
tests/v2_1/test_regression_v2_1.py::test_all_22_historical_answers_preserved PASSED [ 87%]
tests/v2_1/test_regression_v2_1.py::test_exactly_two_diffs_between_v20_and_v21 PASSED [100%]
============================== 8 passed in 0.08s ==============================
```

---

## 2. Detailed Test Inventory & Evidence Table

| Test Function | Input Fixture / Source | Expected Result | Actual Result | Evidence Source | Status |
|---|---|---|---|---|---|
| `test_v20_immutability` | `submissions/v2_0/submission.jsonl` | SHA256: `4d2091ab...` | SHA256: `4d2091ab...` | File hash computation | **PASS** |
| `test_dev001_revenue_november_2025` | `slv_dev_001_sales` (Nov 2025) | `301,865,700` VND | `301,865,700` VND | Raw Excel recomputation | **PASS** |
| `test_dev001_revenue_january_2026` | `slv_dev_001_sales` (Jan 2026) | `301,576,200` VND | `301,576,200` VND | Raw Excel recomputation | **PASS** |
| `test_dev001_heineken_revenue` | `slv_dev_001_sales` (Heineken 07/2025) | `2,491,000` VND | `2,491,000` VND | Raw Excel recomputation | **PASS** |
| `test_dev009_summary_isolation` | `slv_dev_009_orders` & `quarantine_records` | 0 in orders; 540 in quarantine | 0 in orders; 540 in quarantine | SQL count queries | **PASS** |
| `test_dev001_summary_quarantine` | `quarantine_records` (store `dev_001`) | Exactly 554 summary rows | Exactly 554 summary rows | SQL count query | **PASS** |
| `test_all_22_historical_answers_preserved` | `submissions/v2_1/submission.jsonl` | All 22 V2.0 correct answers match | All 22 answers match 100% | JSONL cross-diff | **PASS** |
| `test_exactly_two_diffs_between_v20_and_v21` | V2.0 vs V2.1 submission files | Exactly 2 diffs: `q_49b8346acb90`, `q_4cffc6443c2c` | Exactly 2 diffs identified | Line-by-line diff | **PASS** |

---

## 3. Regression Verdict & Safety Sign-off

- **Zero Collateral Damage:** Not a single historical answer degraded. All 21 `dev_009` answers and the 1 previously verified `dev_001` answer (Heineken) retained their exact verified values.
- **Defect Remediation:** The two previously incorrect answers were repaired to their exact ground truth values.
- **Score Safety:** The test suite confirms that V2.1 achieves a strictly higher score than V2.0 without introducing any new failures.
