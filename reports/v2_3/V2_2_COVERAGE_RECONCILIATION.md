# DATAMATE V2.3 — V2.2 COVERAGE RECONCILIATION REPORT
## Comprehensive Census and Mathematical Reconciliation of Abstain Question Dispositions

**Execution Mode:** STRICT READ-ONLY PREFLIGHT RECONCILIATION  
**Repository:** `D:\Github\Zalo AI Challenge`  
**Input Baseline:** `reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv`  
**Target Output:** `reports/v2_3/V2_2_COVERAGE_RECONCILIATION.md`  
**Date:** 2026-11-02  

---

## 1. Executive Summary & Verification [VERIFIED]

A strict verification of `reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv` confirms:
- **Total rows**: exactly **976**.
- **Unique question IDs**: exactly **976**.
- Zero duplicate question IDs.
- Zero missing records.

This preflight audit resolves the structural counting discrepancy identified in the V2.2 discovery documentation, provides the mathematical proof explaining the **187 unaccounted questions**, documents the overlap between raw store aggregates and classification categories, and establishes an exhaustive, mutually exclusive primary disposition for all 976 questions.

---

## 2. Root Cause Analysis: The 187 Unaccounted Questions [VERIFIED]

In the preliminary summary of V2.2 (`ANSWERABILITY_OPPORTUNITY_RANKING.md`), work package totals were presented as:
- **WP1**: 108 questions (defined strictly by `feasibility == 'FEASIBLE_EXISTING_SCHEMA'`)
- **WP2**: 170 questions (defined by store IDs `dev_006` [111] + `dev_010` [59])
- **WP3**: 159 questions (defined by store IDs `dev_007` [60] + `dev_008` [99])
- **WP4**: 113 questions (defined by store IDs `dev_012` [50] + `dev_014` [63])
- **WP5**: 226 questions (defined by store IDs `dev_003` [129] + `dev_011` [40] + `dev_013` [57])
- **Hard-Locked Abstains**: 13 questions (defined by `feasibility == 'MISSING_SOURCE_DATA'`)

Summing these preliminary figures produced:
$$108 + 170 + 159 + 113 + 226 + 13 = 789 \text{ questions}$$
$$976 - 789 = 187 \text{ questions unaccounted for}$$

### Mathematical Decomposition of the 187-Question Gap:

1. **The 192 Unassigned Questions in Existing Stores**:
   Stores `dev_001`, `dev_002`, `dev_004`, and `dev_005` contain a combined total of **308 abstained questions**:
   - `dev_001`: 84 questions
   - `dev_002`: 41 questions
   - `dev_004`: 96 questions
   - `dev_005`: 87 questions
   $$\text{Total in existing stores} = 84 + 41 + 96 + 87 = 308$$

   In the preliminary V2.2 table, WP1 only ingested the 108 questions classified as `FEASIBLE_EXISTING_SCHEMA`. 8 questions in these stores were classified as `MISSING_SOURCE_DATA` (4 in `dev_001`, 4 in `dev_005`).
   The remaining $308 - 108 - 8 = \mathbf{192 \text{ questions}}$ for `dev_001` (49), `dev_002` (24), `dev_004` (63), and `dev_005` (56) were classified as `FEASIBLE_WITH_SCHEMA_MAPPING` or complex general analytics. Because WP2 through WP5 only covered stores `dev_003`, `dev_006`, `dev_007`, `dev_008`, `dev_010`, `dev_011`, `dev_012`, `dev_013`, and `dev_014`, **these 192 questions in existing stores were omitted from any work-package total**.

2. **The 5 Double-Counted Hard-Locked Questions**:
   The 13 `MISSING_SOURCE_DATA` questions are distributed across stores as follows:
   - `dev_001`: 4 (gender, address)
   - `dev_005`: 4 (gender)
   - `dev_007`: 1 (subjective staff question)
   - `dev_008`: 1 (subjective staff question)
   - `dev_010`: 1 (subjective staff question)
   - `dev_012`: 1 (subjective staff question)
   - `dev_013`: 1 (gender)

   Notice that 5 of these questions (`dev_007`: 1, `dev_008`: 1, `dev_010`: 1, `dev_012`: 1, `dev_013`: 1) were already included inside the raw store-level totals for WP2, WP3, WP4, and WP5, but were also counted a second time in the standalone "13 Hard-Locked Abstains" line item.

3. **Reconciliation Formula**:
   $$\text{Unassigned Existing Store Questions} - \text{Double-Counted Hard-Locked Questions} = 192 - 5 = \mathbf{187 \text{ questions}}$$

The 187-question discrepancy is thus completely explained and mathematically resolved.

---

## 3. Raw vs. Mutually Exclusive Counts [VERIFIED]

The table below contrasts the raw overlapping counts against the rigorous, mutually exclusive primary dispositions:

| Category / Work Package | Raw Overlapping Count | Excluded Overlaps (Hard-Lock / Clarification / Unassigned) | Mutually Exclusive Unique Count | % of All 976 Abstains |
|:---|:---:|:---|:---:|:---:|
| **WP1 (Existing Silver Expansion)** | 108 | 0 (Strictly `FEASIBLE_EXISTING_SCHEMA`) | **108** | 11.07% |
| **WP2 (Clean Relational: dev_006, 010)** | 170 | -18 (14 dev_006 clarif, 4 dev_010 clarif, 1 dev_010 hard-lock) | **151** | 15.47% |
| **WP3 (Retail Summary: dev_007, 008)** | 159 | -7 (5 dev_008 clarif, 1 dev_007 hard-lock, 1 dev_008 hard-lock)| **152** | 15.57% |
| **WP4 (Specialized Ops: dev_012, 014)** | 113 | -12 (11 dev_014 clarif, 1 dev_012 hard-lock) | **101** | 10.35% |
| **WP5 (Multi-Store F&B: dev_003, 011, 013)**| 226 | -19 (18 dev_003 clarif, 1 dev_013 hard-lock) | **207** | 21.21% |
| **HARD_LOCKED_ABSTAIN** | 13 | 0 (Strictly `MISSING_SOURCE_DATA`) | **13** | 1.33% |
| **NEEDS_CLARIFICATION** | 52 | 0 (Strictly `FEASIBLE_WITH_BUSINESS_RULE_CLARIFICATION`) | **52** | 5.33% |
| **OTHER_UNSUPPORTED** | 192 | 0 (dev_001 [49], dev_002 [24], dev_004 [63], dev_005 [56]) | **192** | 19.67% |
| **TOTAL** | **1,033** | **-57** | **976** | **100.00%** |

*Verification Check*: $108 + 151 + 152 + 101 + 207 + 13 + 52 + 192 = 976$. Exact 100.0% census achieved.

---

## 4. Primary Disposition Mapping Rules

Every question in DataMate V2.3 is mapped to exactly one primary disposition following this precedence hierarchy:

1. **`HARD_LOCKED_ABSTAIN`** (13 questions):
   - Wording requests subjective opinions without factual fields ("thân thiện nhất", "ngon nhất", "thích nhất") or demographic fields that do not exist in the source store per Rulebook §7 & §17 (customer gender in `dev_001`, `dev_005`, `dev_013`; customer group in `dev_003`; address in `dev_001`).
   - Disposition: Permanently abstain. Never attempt answer generation.
2. **`NEEDS_CLARIFICATION`** (52 questions):
   - Queries involving complex financial logic without standardized consensus (e.g. gross/net profit requiring explicit COGS matching rules, customer debt aging boundaries with partial repayments).
   - Disposition: Abstain until formal business rules are codified.
3. **`WP1`** (108 questions):
   - Questions belonging to existing Silver stores (`dev_001`, `dev_002`, `dev_004`, `dev_005`) that can be answered using verified existing Silver tables in `canonical_v2_1.db`.
   - Primary scope for Phase V2.3 implementation.
4. **`OTHER_UNSUPPORTED`** (192 questions):
   - Questions for stores `dev_001`, `dev_002`, `dev_004`, `dev_005` that query attributes not yet modeled in Silver (e.g. detailed prescription drug catalog matching, multi-period comparative growth, customer purchase frequency distribution).
   - Disposition: Deferred to post-WP1 canonical enhancements.
5. **`WP2`** (151 questions):
   - Clean relational questions for stores `dev_006` (SQLite) and `dev_010` (CSV), excluding clarification/hard-locked items.
6. **`WP3`** (152 questions):
   - Retail transaction questions for stores `dev_007` and `dev_008`, excluding clarification/hard-locked items.
7. **`WP4`** (101 questions):
   - Specialized operations questions for stores `dev_012` and `dev_014`, excluding clarification/hard-locked items.
8. **`WP5`** (207 questions):
   - Multi-sheet retail and F&B questions for stores `dev_003`, `dev_011`, and `dev_013`, excluding clarification/hard-locked items.

---

## 5. Conclusion & Preflight Sign-Off

The V2.2 taxonomy is fully reconciled with zero unassigned questions and zero ambiguous overlaps. Phase V2.3 now proceeds strictly to the **108 candidate questions assigned to WP1**.
