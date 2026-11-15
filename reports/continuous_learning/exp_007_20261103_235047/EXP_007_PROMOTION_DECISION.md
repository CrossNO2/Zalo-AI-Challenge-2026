# EXP_007: PROMOTION GATE DECISION RECORD
**Target Module:** Hardened Entity Matcher (`HardenedEntityResolver`)  
**Evaluation Scope:** 60 Test Cases Across 5 Stores (`biz_115`, `biz_106`, `biz_104`, `biz_101`, `dev_007`)  
**Execution Timestamp:** `2026-11-03 23:50:47`  
**Promotion Gate Status:** **CRITERIA SATISFIED — PROPOSED READY_FOR_REVIEW**  
**Final Status:** AWAITING PROJECT OWNER & TECHNICAL REVIEWER APPROVAL (NO SUBMISSION / NO CANDIDATE CREATED)  

---

## 1. Formal Promotion Criteria Assessment (7 Conditions)

| Condition | Requirement | Target Threshold | Actual Result | Verification Evidence | Status |
| :--- | :--- | :---: | :---: | :--- | :---: |
| **Condition 1** | False Positive Merges on Adversarial Suite | **0** | **0** (0.0%) | 0 false entity merges across all 40 adversarial tests | **PASS** |
| **Condition 2** | EXP_006 Base Adversarial Suite Accuracy | **26 / 26** (100.0%) | **26 / 26** (100.0%) | All 26 base test cases achieved expected status and entity | **PASS** |
| **Condition 3** | Real Train Dataset Manifest Accuracy | **20 / 20** (100.0%) | **20 / 20** (100.0%) | 100% ground-truth accuracy across dev and holdout | **PASS** |
| **Condition 4** | Zero Regressions on Public Baseline (`dev_007`) | **0 Regressions** | **0 Regressions** (3/3) | `q_5e195033ee9d`, `q_6a52cddced60`, `q_6b6025944b9d` all pass | **PASS** |
| **Condition 5** | Missing Modifier Guard | **100% Abstention** | **100% Abstention** | Under-specified queries (`Cadivi`, `Latte`, `Pomina`) return `AMBIGUOUS` | **PASS** |
| **Condition 6** | Pre-Fixed Expected Outputs | **Pre-Declared** | **Pre-Declared** | All 14 expanded cases pre-registered in `EXP_007_TEST_CASES.csv` | **PASS** |
| **Condition 7** | Full Decision Traceability | **Deterministic** | **Deterministic** | Every match logs query tokens, catalog core tokens, and modifiers | **PASS** |

---

## 2. Gate Verdict: `PROPOSED: READY_FOR_REVIEW`

### Rationale:
1. **Flaw Elimination:** All 5 failure mechanisms from `EXP_006` have been systematically resolved:
   - `ADV_02_SIM_02`: Solved via strict token subset shadowing elimination. Compound products (`Matcha latte (M)`) take precedence over base items (`Latte (M)`).
   - `ADV_03_SIZE_01` & `02`: Solved via canonical modifier parsing that bridges `size M` to `(M)`.
   - `ADV_06_ALIAS_01` & `02`: Solved via the Sibling Ambiguity Guard, properly withholding execution when distinguishing modifiers are omitted.
2. **Zero Regressions:** The 20 real-world Train and Public baseline cases preserved 100% accuracy without modifying any underlying data or candidate files.
3. **Sub-Millisecond Speed:** Mean latency is 0.054 ms, ensuring zero performance bottlenecks.

---

## 3. Mandatory Boundaries Maintained

- **No Candidate Modified:** Baseline candidates `v3_1`, `v3_2`, `v3_3` and diagnostic E2E outputs remain completely untouched.
- **No Portal Submission:** In accordance with directives, no candidate file was created or submitted.
- **Strict Isolation:** All hardened code is isolated in `src/v4_0/query_engine/entity_matcher_hardened.py`.
- **Awaiting Review:** The engine is marked `READY_FOR_REVIEW` pending explicit Project Owner instruction before integration into production pipelines.
