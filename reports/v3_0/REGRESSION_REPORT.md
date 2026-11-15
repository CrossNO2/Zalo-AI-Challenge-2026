# DATAMATE V3.0 — REGRESSION TEST & VERIFICATION REPORT

**Date:** 2026-11-03  
**Status:** ALL TESTS PASSED (100%)  
**Test Suite:** `tests/test_v3_0_regression.py`  
**Execution Runtime:** 0.61s  

---

## 1. Test Suite Execution Summary

```
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0
rootdir: D:\Github\Zalo AI Challenge
plugins: anyio-4.15.1, platformdirs-4.14.2
collected 5 items

tests\test_v3_0_regression.py .....                                      [100%]

============================== 5 passed in 0.61s ==============================
```

---

## 2. Gate Verification Details

| Gate ID | Target Verification Dimension | Acceptance Criteria | Test Result |
| :---: | :--- | :--- | :---: |
| **G1** | Line Count & ID Matching | Exactly 1,000 lines; 100% matches `questions.jsonl` sequence | **PASS** |
| **G2** | Key Schema Integrity | Zero occurrences of `"value"` key across all 1,000 lines | **PASS** |
| **G3** | Substantive Answer Integrity | 100% of non-abstain lines contain `"answer"` with non-null value | **PASS** |
| **G4** | Revenue Semantics Correctness | Recomputed values strictly match Rulebook §1 Line 15 | **PASS** |
| **G5** | Ambiguous Question Safety | Question `q_763243ad81fd` safely demoted to `abstain` | **PASS** |

---

## 3. Immutability & Safety Attestation
- All historical submission directories (`submissions/v0` through `submissions/v2_6_1`) remain completely unaltered.
- All raw datasets in `public_test/public_test/data/` remain 100% bitwise intact.
- Zero network requests or unauthorized API calls were made.
