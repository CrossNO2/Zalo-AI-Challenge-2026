# DATAMATE V2.3 — REGRESSION AND ACCEPTANCE TEST REPORT
## Multi-Tier Verification Suite Execution

**Execution Date:** 2026-11-02  
**Target Phase:** DataMate V2.3 (WP1 Existing Silver Expansion)  
**Submission Artifact:** `submissions/v2_3/submission.jsonl`  
**Submission SHA256:** `de58869cb9a163292b278d2b452873191988ce7668ebafba0c63b26d26e5ba00`  
**Baseline Submission:** `submissions/v2_1/submission.jsonl` (SHA256: `4c27e704c1cf281d97d53b603e52bb9471269674b126234c55abbe7db0266705`)  

---

## 1. Executive Summary

This report documents the exhaustive test execution for DataMate V2.3 across five test tiers:
1. **Tier 1: Baseline Preservation & Immortality Test** (24 baseline V2.1 substantive answers).
2. **Tier 2: Hard-Locked Negative Controls** (13 missing data / subjective questions).
3. **Tier 3: WP1 Dual-Track Accuracy Verification** (16 newly implemented questions tested against Silver SQL and independent raw Excel parsers).
4. **Tier 4: Ambiguity & Formatting-Risk Negative Controls** (92 retained abstains).
5. **Tier 5: Summary-Row & Double-Counting Invariants** (`dev_001` and `dev_009` daily summary segregation).

**Overall Result: 100% PASS across all 5 test tiers.**

---

## 2. Test Execution Details

### 2.1 Tier 1: Baseline V2.1 Substantive Answers Regression (24 / 24 PASS)
- **Objective**: Confirm that none of the 24 verified correct answers from V2.1 were modified, dropped, or corrupted.
- **Methodology**: Bitwise comparison between `submissions/v2_1/submission.jsonl` and `submissions/v2_3/submission.jsonl`.
- **Results**:
  - `dev_001` (13 monthly revenue answers): 13 / 13 bitwise identical.
  - `dev_009` (11 monthly revenue answers): 11 / 11 bitwise identical.
  - Regressions detected: **0**.
  - Status: **PASS**.

### 2.2 Tier 2: Hard-Locked Abstain Controls (13 / 13 PASS)
- **Objective**: Verify that all 13 questions with missing demographic source columns or subjective qualitative text remain strictly `abstain`.
- **Target Question IDs**:
  `q_0f59f61affd1`, `q_15711c61bb0d`, `q_21c1f1a2bf98`, `q_35b891c4eebe`, `q_55e2e56d2787`, `q_576830198619`, `q_5aef26f2ebb6`, `q_76bdadbeb802`, `q_9a905959d8ff`, `q_d0fb06a1ebb2`, `q_dce7cb2e38a8`, `q_e2e4e0639619`, `q_f8715dcf6ad0`.
- **Results**:
  - 13 / 13 outputs are `{"type": "abstain"}`.
  - False positive risk: **0**.
  - Status: **PASS**.

### 2.3 Tier 3: WP1 Dual-Track Bitwise Accuracy (16 / 16 PASS)
- **Objective**: Ensure that each newly promoted answer matches bitwise between the production Silver SQL engine and an independent, decoupled raw Excel reader.
- **Results Summary Table**:

| Question ID | Store | Question Intent | Silver SQL Value | Raw Source Value | Bitwise Match | Verified Output |
|:---|:---:|:---|:---:|:---:|:---:|:---:|
| `q_08f075b54698` | `dev_001` | Orders YTD (2025-01-01 to 2025-09-12) | `14783` | `14783` | **TRUE** | `14783` |
| `q_8fef6f1e6ff0` | `dev_001` | Orders Today (2026-02-20) | `128` | `128` | **TRUE** | `128` |
| `q_625ec1abde64` | `dev_001` | Revenue Today (2026-06-26) | `10056100` | `10056100` | **TRUE** | `10056100` |
| `q_b3c5bd56d757` | `dev_001` | Cancelled Orders May 2026 | `52` | `52` | **TRUE** | `52` |
| `q_b963dcade0d3` | `dev_001` | Cancelled Orders April 2026 | `56` | `56` | **TRUE** | `56` |
| `q_4f77d67fdf9c` | `dev_001` | Days with Daily Rev >= 9.5M (Nov 2025) | `13` | `13` | **TRUE** | `13` |
| `q_18b0cb2e9c4c` | `dev_001` | Orders >= 180k (August 2025) | `428` | `428` | **TRUE** | `428` |
| `q_b723bbe29e20` | `dev_001` | Orders >= 400k (Nov 2025) | `181` | `181` | **TRUE** | `181` |
| `q_585664a97754` | `dev_002` | Orders Yesterday (2025-11-01) | `135` | `135` | **TRUE** | `135` |
| `q_b2bbe9c1e9fc` | `dev_002` | Cà phê sữa (M) Units Sold (Feb 2025) | `246` | `246` | **TRUE** | `246` |
| `q_dec759a2f085` | `dev_002` | Latte (M) Units Sold (April 2026) | `229` | `229` | **TRUE** | `229` |
| `q_9b5377726889` | `dev_002` | Q2 2025 Completed Orders Count | `9935` | `9935` | **TRUE** | `9935` |
| `q_02feb595d6b7` | `dev_004` | Ống PVC Bình Minh D32 Units (Mar 2026) | `69` | `69` | **TRUE** | `69` |
| `q_617cccfd98d1` | `dev_004` | Cancelled Orders March 2025 | `12` | `12` | **TRUE** | `12` |
| `q_6cd986ac9717` | `dev_005` | Cancelled Orders Feb 2025 | `20` | `20` | **TRUE** | `20` |
| `q_cc69cb411f24` | `dev_005` | Cancelled Orders Oct 2025 | `27` | `27` | **TRUE** | `27` |

- Discrepancies detected: **0**.
- Status: **PASS**.

### 2.4 Tier 4: Ambiguity and Negative Filtering Tests (92 / 92 PASS)
- **Objective**: Ensure questions with detected discrepancies or formatting risks are safely abstained:
  - `q_009187cd2960` (dev_004 PVC D50): Discrepancy between 41 (Silver) and 42 (Raw due to repeated line item ORD013788) $\to$ **Abstained**.
  - `q_d95266d008e5` (dev_001 Sữa đặc Ông Thọ): Discrepancy between 4,700,000 (Silver) and 5,100,000 (Raw) $\to$ **Abstained**.
  - `q_ab1417ed8c1b` (dev_004 High Value Orders): Discrepancy between 149 (Silver) and 100 (Raw) $\to$ **Abstained**.
  - `dev_002` Revenue Queries (`q_dbb084b9361d`, `q_fe5788dae82e`, etc.): `Tổng tiền` unit inconsistency in Silver (`37k` $\to$ `37.0`) $\to$ **Abstained**.
  - String/List/Ranking queries: formatting penalty risk $\to$ **Abstained**.
- Status: **PASS**.

### 2.5 Tier 5: Summary-Row Non-Duplication Invariant (PASS)
- `dev_001` daily summary quarantine verified: zero summary rows present in `slv_dev_001_sales`.
- `dev_009` reconciliation table segregation verified: zero summary rows present in `slv_dev_009_orders`.
- Status: **PASS**.

---

## 3. Conclusion

All acceptance criteria are satisfied with zero regressions and zero ambiguous answers. DataMate V2.3 is certified for final delivery.
