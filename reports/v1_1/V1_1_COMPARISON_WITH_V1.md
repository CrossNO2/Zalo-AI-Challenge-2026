# DATAMATE V1.1 vs V1 vs V0 COMPARISON REPORT

**Project:** DataMate — Zalo AI Challenge 2026  
**Track:** SLM — Small Language Model (≤15B parameters)  
**Date:** 2026-11-02  
**Status:** COMPLETE & INDEPENDENTLY VERIFIED  

---

## 1. Executive Summary

DataMate V1.1 successfully resolves the root-cause data ingestion flaw in `dev_009_danh_sach_hoa_don` (where 540 POS daily reconciliation summary rows were forward-filled into SQLite as transaction rows). By applying the non-destructive, evidence-backed filter `[Đối tác] NOT LIKE 'Tổng ngày%'`, all 11 revenue queries have been corrected to match ground truth raw CSV transactions exactly to the dong.

Zero penalties remain. All 19 previously verified correct predictions from V1 are 100% preserved.

---

## 2. Benchmark & Performance Progression

| Metric | Submission V0 | Submission V1 | Submission V1.1 (Current) | Delta (V1.1 vs V1) |
|:---|---:|---:|---:|---:|
| **Total Test Questions** | 1,000 | 1,000 | 1,000 | 0 |
| **Total Substantive Answers** | 0 | 24 | 24 | 0 |
| **Verified Correct Substantive** | 0 | 13 | 24 | **+11** |
| **Verified Incorrect Substantive** | 0 | 11 | 0 | **-11 (100% eliminated)** |
| **Unanswerable Predictions** | 20 | 6 | 6 | 0 |
| **Verified Correct Unanswerable** | 6 | 6 | 6 | 0 |
| **False Unanswerable (Penalties)** | 14 | 0 | 0 | 0 |
| **Abstain Predictions** | 980 | 970 | 970 | 0 |
| **Gross Correct Predictions ($N_{\text{correct}}$)** | 6 | 19 | **30** | **+11** |
| **Gross Incorrect / Penalty ($N_{\text{incorrect}}$)** | 14 | 11 | **0** | **-11** |
| **Net Score ($N_{\text{correct}} - N_{\text{incorrect}}$)** | -8 | +8 | **+30** | **+22** |
| **Verified Public Accuracy (PA)** | **-0.008** | **+0.008** | **+0.030** | **+0.022 (+275%)** |

---

## 3. Cryptographic Provenance & Change Control

All historical submissions remain strictly unaltered and preserved in their respective directories.

| Artifact Version | File | SHA256 Checksum | Integrity Status |
|:---|:---|:---|:---|
| **V0** | `submissions/v0/submission.jsonl` | `f258da965b559919d8184b06ad25c00480c437702ac8d3f877cf01e78a9ae9bd` | Unchanged / Preserved |
| **V0** | `submissions/v0/manifest.json` | `0e09910e3a4b46a64957881b85c53e6ccde008e5d0d0c0720b40ac373ecd81b4` | Unchanged / Preserved |
| **V1** | `submissions/v1/submission.jsonl` | `390ded5e94206fa5b5d0eac56aaf5ea5d0e510fe3950db3ff44f6b200cbd849a` | Unchanged / Preserved |
| **V1** | `submissions/v1/manifest.json` | `5099428a2ff682acb81e948ef6e72d6869a0ba89190057f0125ebe45f836b20c` | Unchanged / Preserved |
| **V1.1** | `submissions/v1_1/submission.jsonl` | `5a850ca7ca7c93f8f8d7248d513f44a555a5844a3626cdbcf45857d4226e13cf` | **Official V1.1 Output** |
| **V1.1** | `submissions/v1_1/manifest.json` | `f0de6af67ac8b68e05664a095bb857f848cfbe3114979a891de3524aaa60f18f` | **Official V1.1 Manifest** |

---

## 4. Itemized Diff of All 11 Modified Predictions

Only the 11 affected `dev_009` revenue questions were modified. Exactly 989 questions remain byte-for-byte identical to V1.

| # | Question ID | Target Metric / Question Topic | V1 Answer (Double Counted) | V1.1 Answer (Clean Orders) | Status & Verification |
|---|:---|:---|:---|:---|:---|
| 1 | `q_0b0081426a17` | Revenue on 2026-04-03 | 26368000 | **12718000** | Verified (SQLite & Raw CSV match) |
| 2 | `q_0bac8c88238d` | Revenue on 2026-04-19 | 30750000 | **15375000** | Verified (SQLite & Raw CSV match) |
| 3 | `q_318e4b474262` | Revenue on 2026-04-11 | 32176000 | **15613000** | Verified (SQLite & Raw CSV match) |
| 4 | `q_5cb9576befc6` | Revenue in 2026-04 (April) | 1019741500 | **496397000** | Verified (SQLite & Raw CSV match) |
| 5 | `q_8620011d3670` | Revenue in 2026-05 (May) | 1234873000 | **605636000** | Verified (SQLite & Raw CSV match) |
| 6 | `q_88aeb2f7b1a7` | Revenue on 2026-04-25 | 37619000 | **17772000** | Verified (SQLite & Raw CSV match) |
| 7 | `q_a13017cca903` | Total Revenue completed | 3965295000 | **1989283000** | Verified (SQLite & Raw CSV match) |
| 8 | `q_acfd51bb9870` | Revenue on 2026-04-07 | 21683000 | **10601000** | Verified (SQLite & Raw CSV match) |
| 9 | `q_c04e8d3d46b0` | Revenue in 2026-03 (March) | 1120153000 | **553833500** | Verified (SQLite & Raw CSV match) |
| 10 | `q_c4b294bc0479` | Revenue in 2026-01 (January) | 2985715000 | **1467067000** | Verified (SQLite & Raw CSV match) |
| 11 | `q_d29c19d6d13e` | Revenue in 2026-02 (February) | 3581294000 | **1798595000** | Verified (SQLite & Raw CSV match) |

---

## 5. Composition of V1.1 Predictions

The 1,000 predictions in `submissions/v1_1/submission.jsonl` are strictly partitioned as follows:

1. **Substantive Correct Answers (24):**
   - 13 non-revenue/other verified substantive answers from V1 (e.g. order counts, order IDs, min/max values).
   - 11 corrected `dev_009` revenue answers matching clean CSV ground truth.
2. **True Unanswerable Predictions (6):**
   - Verified unanswerable questions where information is fundamentally absent from the schemas.
3. **Strategic Abstentions (970):**
   - Exactly `"answer": null` to protect against false predictions and preserve positive scoring.
