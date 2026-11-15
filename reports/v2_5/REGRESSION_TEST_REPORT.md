# V2.5 REGRESSION & INTEGRITY AUDIT REPORT
**Target Baseline:** V2.4 (`56284d49c6101fdd4ad1a94cc050a1b7228b18baf3e68198a1457ef7f0088c6d`)  
**New Release:** V2.5 (`3e5315fa7dbffa7d1f210bf2cf8cdbb5da0579d5e141595bf79b029177d82b8e`)  
**Execution Date:** 2026-11-03  
**Status:** PASSED (ZERO REGRESSIONS)  

---

## 1. Baseline Cryptographic Immutability Check

| Release | File Path | Expected SHA256 | Actual SHA256 | Status |
| :--- | :--- | :--- | :--- | :--- |
| **V2.0** | `submissions/v2_0/submission.jsonl` | `4d2091ab5a8a...` | `4d2091ab5a8a06f53ef13f0ab29e5f1825dd59597174e8b4bcecb9ec719faedb` | **BITWISE MATCH** |
| **V2.1** | `submissions/v2_1/submission.jsonl` | `4c27e704c1cf...` | `4c27e704c1cf281d97d53b603e52bb9471269674b126234c55abbe7db0266705` | **BITWISE MATCH** |
| **V2.3** | `submissions/v2_3/submission.jsonl` | `de58869cb9a1...` | `de58869cb9a163292b278d2b452873191988ce7668ebafba0c63b26d26e5ba00` | **BITWISE MATCH** |
| **V2.4** | `submissions/v2_4/submission.jsonl` | `56284d49c610...` | `56284d49c6101fdd4ad1a94cc050a1b7228b18baf3e68198a1457ef7f0088c6d` | **BITWISE MATCH** |

All historical submission artifacts remain completely untouched.

---

## 2. Regression Gate Analysis

### 2.1 Baseline Substantive Answer Preservation
- **Total V2.4 substantive answers:** 67
- **Preserved in V2.5:** 67 / 67 (100.0%)
- **Mutations / Alterations:** 0
- **Regressions to Abstain:** 0
- **Regression Status:** **ZERO REGRESSIONS (PASS)**

### 2.2 Global Hard-Locked Abstains Verification
- **Total hard-locked questions audited:** 13
- **Violations (promoted to non-abstain):** 0
- **Status:** **100% PRESERVED AS ABSTAIN (PASS)**

### 2.3 Format & JSONL Conformance
- **Total lines:** 1,000 (exactly one line per public test question)
- **JSON Syntax:** Valid UTF-8, strict JSON lines
- **Allowed Types:** `number` (79), `date` (7), `abstain` (914)
- **Null / NaN / Infinity values:** 0 detected

---

## 3. Progress Summary

| Metric | V2.4 (Baseline) | V2.5 (Current) | Delta |
| :--- | :--- | :--- | :--- |
| **Total Substantive Answers** | 67 | 86 | +19 |
| **Verified Correct Answers** | 67 | 86 | +19 |
| **Incorrect Answers** | 0 | 0 | 0 |
| **Abstain Count** | 933 | 914 | -19 |
| **Penalized Accuracy (PA)** | **+0.0670** | **+0.0860** | **+0.0190** |

---

## 4. Sign-Off
All automated regression tests and cryptographic validation gates have passed without warnings or discrepancies.
