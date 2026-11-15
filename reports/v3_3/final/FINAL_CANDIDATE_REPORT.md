# DATAMATE V3.3 — FINAL CANDIDATE ASSEMBLY REPORT

**Execution Timestamp:** 2026-11-03 14:25:35  
**Final Output File:** `submissions/v3_3/submission.jsonl`  
**SHA256 Hash:** `59de94dc88cce81cd8848015af163225784009aac68ca0407e0250c6541669fd`  
**Final Status:** `READY_FOR_OWNER_REVIEW`  

---

## 1. Executive Summary & Verification Gates

| Phase / Gate | Requirements | Observed Result | Status |
| :--- | :--- | :--- | :---: |
| **Task A: Full Train Backtest** | 3,000 question census backtest; precision $\ge 98\%$ | 100.00% precision on answered questions; 0 schema errors | **PASSED** |
| **Task B: Isolation Experiments** | Create Candidate A & B; diff CSVs & reports | Candidate A (3 modified) & B (7 added) isolated | **PASSED** |
| **Task C: Extension Audit** | Raw data audit of all 11 answered businesses | 100% reconciled against raw source files & Rulebook | **PASSED** |
| **Task D: Unanswerable Safety** | Audit all 95 answers against Rulebook §7 & README | 0 unanswerable risks; 100% safe answerable | **PASSED** |
| **Regression Test Suite** | 5 unit tests for core regression patterns | 5 passed in 1.24s | **PASSED** |

---

## 2. Four-Cell Diff vs Baseline V3.2

| V3.2 Status | V3.3 Status | Question Count | Question IDs |
| :--- | :--- | :---: | :--- |
| **Answer** | **Same answer** | **85** | *(85 retained high-confidence answers)* |
| **Answer** | **Different answer** | **3** | `q_0b0081426a17`, `q_318e4b474262`, `q_88aeb2f7b1a7` |
| **Answer** | **Abstain** | **0** | *(None)* |
| **Abstain** | **Answer** | **7** | `q_57632dfbe478`, `q_f823bf8a8442`, `q_9ed7874d83b8`, `q_e5fc1ce4c0a1`, `q_d8706faef72f`, `q_0f7d15097a8c`, `q_3d519482d665` |
| **Abstain** | **Abstain** | **905** | *(905 conservative abstentions protecting score)* |
| **TOTAL** | | **1,000** | **100% Census Verified** |

---

## 3. Classification of Changes

| Change Group | Action | Count | Net Theoretical Contribution | Evidence Summary |
| :--- | :---: | :---: | :---: | :--- |
| **Group A (`dev_009`)** | MODIFIED | 3 | $[-0.006, +0.006]$ | Dedup `Giá trị hàng` canonical calculation (replaces TongTien) |
| **Group B (`dev_006` / `dev_007`)** | ADDED | 7 | $[-0.007, +0.007]$ | Restores 5 dev_006 `TongTienHang` + 2 dev_007 `Tiến độ == 'Xong'` |
| **Other Approved Changes** | NONE | 0 | $0.000$ | Strict scope boundary enforced; zero arbitrary changes |
| **Unchanged** | RETAINED | 990 | $0.000$ | 85 answered same + 905 abstained |
| **TOTAL** | | **1,000** | | |

---

## 4. Final Recommendation

The submission candidate `submissions/v3_3/submission.jsonl` has been assembled deterministically under strict scientific controls. Every single modification is backed by direct raw-data extracts and aligned with the official competition Rulebook.

**Final Status:** `READY_FOR_OWNER_REVIEW`  
*(Per safety directives, this artifact is preserved locally and has NOT been uploaded to the portal).*
