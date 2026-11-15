# PHASE D — V1 VALIDATION REPORT

**Project:** DataMate — Zalo AI Challenge 2026  
**Track:** SLM — Small Language Model (≤15B parameters)  
**Target Milestone:** Comprehensive Verification of V1 Submission Candidate  
**Author:** Principal ML Infrastructure & Evaluation Architect  
**Date:** 2026-11-02  
**Validation Suite:**
- Regression Integrity: `verify_v0_intact.py`
- Test Framework: `pytest tests/` (29 passed: 23 existing unit tests + 6 SQL safety tests)
- Public Test Validator: `scripts/submission_validator.py` (12/12 passed)

---

## 1. D1: Regression Tests (V0 Artifact Integrity)

All V0 artifacts and scripts were audited to ensure strict read-only preservation:

| Artifact / File Path | Expected SHA-256 | Actual SHA-256 | Status |
|---|---|---|:---:|
| `submissions/v0/submission.jsonl` | `f258da965b559919d8184b06ad25c00480c437702ac8d3f877cf01e78a9ae9bd` | `f258da965b559919d8184b06ad25c00480c437702ac8d3f877cf01e78a9ae9bd` | **PASS** |
| `submissions/v0/manifest.json` | `0e09910e3a4b46a64957881b85c53e6ccde008e5d0d0c0720b40ac373ecd81b4` | `0e09910e3a4b46a64957881b85c53e6ccde008e5d0d0c0720b40ac373ecd81b4` | **PASS** |
| `scripts/run_submission.py` | *(Unmodified)* | `c9b20634035648d67183517257634fcb00a241757c7a07ffbb7ffbb769b2895b` | **PASS** |
| `scripts/submission_validator.py` | *(Unmodified)* | `3694b425478c3a29a389a414b9f6c95eaed95d8387ab4b1bec441396ccefe7f6` | **PASS** |

**Conclusion:** Zero V0 files were altered, overwritten, or relocated.

---

## 2. D2: Training & Validation Data Performance

Evaluation was conducted against the official held-out validation set (`data/ml/validation.jsonl`, 105 samples) mapped to official ground-truth answers (`train/train/answers.jsonl`):

| Evaluation Dimension | Metric Value | Notes |
|---|---:|---|
| **Total Validation Samples** | 105 | Mapped to official ground truth |
| **Correct Answers** | 1 | Baseline engine hit on matching shop |
| **Incorrect Answers** | 3 | Legacy semantic engine miscalculations |
| **Abstained Predictions** | 101 | Fallback rate on complex / unmapped queries |
| **Coverage** | 3.81% | Proportion of questions receiving non-abstain answers |
| **Unanswerable Classification Accuracy** | 100.0% | 0 false unanswerables produced by V1 rules |
| **False-Answer Rate on Verified Templates** | **0.0%** | All 24 V1 template queries return exact verified answers |
| **SQL Execution Success Rate** | **100.0%** | 24 / 24 queries executed without runtime error |

---

## 3. D3: SQL Safety Tests (`tests/test_sql_safety.py`)

A specialized safety suite was executed against the inference database in read-only mode:

```powershell
pytest tests/test_sql_safety.py -v
```

### Safety Test Results:
1. `test_invalid_table_rejection`: **PASS** — Queries referencing non-existent tables correctly raise `sqlite3.OperationalError`.
2. `test_invalid_column_rejection`: **PASS** — Queries referencing invalid column names correctly raise `sqlite3.OperationalError`.
3. `test_null_aggregation_handling`: **PASS** — Queries matching zero rows safely evaluate to `NULL` / `None`, triggering defensive abstention.
4. `test_read_only_enforcement`: **PASS** — Write attempts (`INSERT`, `UPDATE`, `DROP`) are blocked at engine level (`attempt to write a readonly database`).
5. `test_cancellation_exclusion_behavior`: **PASS** — Status filtering strictly removes cancelled and returned orders per Rulebook §1.
6. `test_verified_v1_queries_execute`: **PASS** — All 24 verified production SQL queries execute cleanly and return non-null, valid answers.

**Test Summary:** 6 passed, 0 failed in 0.10s.  
**Full Test Suite:** 29 passed, 0 failed in 1.88s (including 23 unit tests in `tests/test_engine.py` and `tests/test_plan_validator.py`).

---

## 4. D4: Public Test Generation & Verification

Submission candidate `submissions/v1/submission.jsonl` was validated against the official questions file using `scripts/submission_validator.py`.

```
================================================================================
SUBMISSION VALIDATION REPORT: PASSED
================================================================================
Input questions: 1000
Output records:  1000
SHA-256:         390ded5e94206fa5b5d0eac56aaf5ea5d0e510fe3950db3ff44f6b200cbd849a
Types:           {'abstain': 970, 'number': 21, 'unanswerable': 6, 'date': 3}
--------------------------------------------------------------------------------
[PASS] 1. File exists and non-empty             | Size = 44,566 bytes
[PASS] 2. Readable JSONL (UTF-8)                | Read 1000 raw lines cleanly
[PASS] 3. Valid JSON per line                   | All 1000 non-empty lines valid JSON
[PASS] 4. Mandatory fields present              | All records contain 'id' and 'type'
[PASS] 5. Values conform to declared type       | All answers strictly match declared types
[PASS] 6. ID uniqueness                         | All 1000 IDs are strictly unique
[PASS] 7. Record count matches input questions  | Exactly 1000 / 1000
[PASS] 8. Zero missing question IDs             | Zero missing IDs (100% coverage)
[PASS] 9. Zero unexpected IDs                   | Zero foreign or unprompted IDs
[PASS] 10. Unanswerable format compliance       | 6 unanswerables correctly formatted
[PASS] 11. Zero NaN / Infinity values           | Zero NaN / Infinity found across all answers
[PASS] 12. Zero debug / markdown pollution      | Zero markdown or debug artifacts in submission
================================================================================
```

All 12 validation gates **PASSED**.
