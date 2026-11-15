# DATAMATE V2.6 — REGRESSION TEST REPORT

**Execution Phase:** WP4 Controlled Integration  
**Baseline Submission:** `submissions/v2_5/submission.jsonl`  
**Target Submission:** `submissions/v2_6/submission.jsonl`  
**Execution Timestamp:** 2026-11-03 00:54:15  
**Evaluation Standard:** Zero Tolerance for Historical Regressions (\(\Delta = 0\))

---

## 1. Executive Summary

This report provides rigorous cryptographic and analytical verification that DataMate V2.6 achieves zero regressions against all historical baselines while cleanly expanding substantive answer coverage across `dev_012` and `dev_014`.

- **Baseline Verified Answers (V2.5):** 86 substantive answers
- **Baseline Preserved in V2.6:** 86 / 86 (100.0% bitwise identical)
- **New Answers Promoted (WP4):** 30 substantive answers
- **Total Substantive Answers (V2.6):** 116 substantive answers
- **Abstain Count (V2.6):** 884 questions
- **New Penalized Accuracy (PA):** **+0.1160** (an improvement of +0.0300 over V2.5)
- **Verified Regressions:** **0**

---

## 2. Cryptographic Immutability Audit

All historical submissions have been cryptographically audited and confirmed bitwise untouched:

| Version | Submission File | Expected SHA256 | Actual SHA256 | Status |
| :--- | :--- | :--- | :--- | :--- |
| **V2.0** | `submissions/v2_0/submission.jsonl` | `4d2091ab5a8a...` | `4d2091ab5a8a06f53ef13f0ab29e5f1825dd59597174e8b4bcecb9ec719faedb` | **BITWISE MATCH** |
| **V2.1** | `submissions/v2_1/submission.jsonl` | `4c27e704c1cf...` | `4c27e704c1cf281d97d53b603e52bb9471269674b126234c55abbe7db0266705` | **BITWISE MATCH** |
| **V2.3** | `submissions/v2_3/submission.jsonl` | `de58869cb9a1...` | `de58869cb9a163292b278d2b452873191988ce7668ebafba0c63b26d26e5ba00` | **BITWISE MATCH** |
| **V2.4** | `submissions/v2_4/submission.jsonl` | `56284d49c610...` | `56284d49c6101fdd4ad1a94cc050a1b7228b18baf3e68198a1457ef7f0088c6d` | **BITWISE MATCH** |
| **V2.5** | `submissions/v2_5/submission.jsonl` | `3e5315fa7dbf...` | `3e5315fa7dbffa7d1f210bf2cf8cdbb5da0579d5e141595bf79b029177d82b8e` | **BITWISE MATCH** |
| **V2.6** | `submissions/v2_6/submission.jsonl` | `(New Release)` | `94a4e3bd4735b658094de9721c0033d8af4bd2a8aa2dd787dc89f991b7bad9b6` | **GENERATED** |

---

## 3. Substantive Answer Preservation (86/86 Preserved)

Every single substantive answer established in V2.1 (40), V2.4 (27), and V2.5 (19) was compared between `submissions/v2_5/submission.jsonl` and `submissions/v2_6/submission.jsonl`.

- **Total Baseline Substantive Items:** 86
- **Matching Items:** 86
- **Mismatch / Mutated Items:** 0
- **Regression Count:** **0**

---

## 4. Hard-Locked Abstain Verification (13/13 Preserved)

All 13 globally hard-locked questions (subjective questions, missing raw data, unanswerable questions) remain strictly `abstain`:

| Question ID | Store | Question Summary | V2.5 Status | V2.6 Status | Verified |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `q_15711c61bb0d` | `dev_007` | Subjective staff performance | abstain | abstain | PASS |
| `q_1669e4f5146c` | `dev_001` | Missing data / unanswerable | abstain | abstain | PASS |
| `q_35b891c4eebe` | `dev_012` | Subjective staff punctuality | abstain | abstain | PASS |
| `q_45e9986b24d9` | `dev_002` | Missing data / unanswerable | abstain | abstain | PASS |
| `q_700b0e5055b8` | `dev_004` | Subjective staff inquiry | abstain | abstain | PASS |
| `q_8177894aa428` | `dev_005` | Unanswerable / outside grain | abstain | abstain | PASS |
| `q_87fca7c28e82` | `dev_002` | Missing data / unanswerable | abstain | abstain | PASS |
| `q_889d150ae2e1` | `dev_001` | Missing data / unanswerable | abstain | abstain | PASS |
| `q_af08945cf45a` | `dev_010` | Subjective staff question | abstain | abstain | PASS |
| `q_b588383f5cb7` | `dev_004` | Missing data / unanswerable | abstain | abstain | PASS |
| `q_bd86fbce982e` | `dev_001` | Missing data / unanswerable | abstain | abstain | PASS |
| `q_e2e4e0639619` | `dev_008` | Subjective customer sentiment | abstain | abstain | PASS |
| `q_fe79fa3a99fa` | `dev_013` | Missing data / unanswerable | abstain | abstain | PASS |

---

## 5. Scope Boundary Control

- **Target Stores:** `dev_012` (Motorbike Repair Shop), `dev_014` (Phone Sales & Installments).
- **Out of Scope Stores:** WP5 stores (`dev_003`, `dev_011`, `dev_013`) and historical stores (`dev_001`, `dev_002`, `dev_004`, `dev_005`, `dev_006`, `dev_007`, `dev_008`, `dev_010`).
- **Out of Scope Modifications:** 0 questions outside `dev_012` and `dev_014` were modified.
- **WP5 Isolation:** Exactly 0 WP5 questions were modified.

---

## 6. Conclusion and Certification

DataMate V2.6 passes all regression gates with zero regressions, zero mutated historical answers, zero violated hard-locks, and 100% cryptographic integrity.
