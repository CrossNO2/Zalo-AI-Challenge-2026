import sys, csv, json
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
OUT_DIR = REPO_ROOT / "reports" / "v2_4a"

md_text = """# DATAMATE V2.4-A — WP2 CANDIDATE COUNT RECONCILIATION
## Reconciling the 151 vs 170 Question Discrepancy Across V2.2, V2.3, and V2.4

**Execution Mode:** STRICT READ-ONLY RECONCILIATION  
**Lead Role:** Senior Data Engineer + Analytics Architect  
**Baseline Artifacts Reviewed:**
- `reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv`
- `reports/v2_3/V2_2_COVERAGE_RECONCILIATION.md`
- `reports/v2_4/WP2_QUESTION_MAPPING.csv`
- `submissions/v2_4/manifest.json`
**Date:** 2026-11-03  

---

## 1. Executive Summary: Provenance of the Discrepancy

The numerical difference between the **151 WP2 candidates** reported in V2.2 / V2.3 and the **170 questions mapped** in V2.4 is completely resolved.

- **Total Store Census (170 Questions)**: The total number of questions in `public_test` and `ABSTAIN_QUESTION_TAXONOMY.csv` belonging to target businesses `dev_006` and `dev_010` is **exactly 170** (`dev_006`: 111, `dev_010`: 59).
- **V2.2 / V2.3 Filtered Work Package Set (151 Candidates)**: In V2.2 and V2.3, the initial work package scope applied an exclusion filter removing questions flagged as `FEASIBLE_WITH_BUSINESS_RULE_CLARIFICATION` (18 questions) or `MISSING_SOURCE_DATA` (1 question: `q_76bdadbeb802`). This yielded:
  $$170 - 18 - 1 = \mathbf{151 \text{ candidate questions}}$$
- **V2.4 Comprehensive Census Mapping (170 Mapped Questions)**: In V2.4, rather than mapping only the pre-filtered subset, the engineer executed a **100% complete census mapping** of all 170 questions for `dev_006` and `dev_010` to ensure zero questions in target stores were left unclassified.
- **Zero Question Leakage**:
  - **151 / 151** original candidates are present in the 170 mapping (0 omitted).
  - The **19 additional questions** mapped in V2.4 are **100% identical** to the 19 excluded questions from V2.2.
  - In `reports/v2_4/WP2_QUESTION_MAPPING.csv`, **all 19 of these additional questions were classified as `RETAIN_ABSTAIN`**.
  - **All 27 promoted substantive answers** in V2.4 were drawn strictly from the original 151 candidate set. **Zero promoted questions originated from the 19 excluded questions.**

---

## 2. Set Theory & Question-ID Level Comparison

| Category | Question Count | Store Breakdown | Status in V2.4 |
|:---|:---:|:---:|:---|
| **Intersection: Present in both Original 151 and Mapped 170** | **151** | `dev_006`: 97<br>`dev_010`: 54 | 27 Promoted to Substantive Answer<br>124 Retained as Abstain |
| **Omissions: In Original 151 but omitted in Mapped 170** | **0** | None | None |
| **Additions: In Mapped 170 but excluded from Original 151** | **19** | `dev_006`: 14<br>`dev_010`: 5 | **19 Retained as Abstain (0 Promoted)** |
| **Total Census Mapped in V2.4** | **170** | `dev_006`: 111<br>`dev_010`: 59 | 27 Promoted, 143 Retained as Abstain |

---

## 3. Provenance of the 19 Additional Questions

The 19 questions added to the V2.4 mapping table consist of:
1. **1 Hard-Locked Abstain Question** (`q_76bdadbeb802`):
   - Question: *"Khách thân thiện nhất tháng 12/2025 là ai?"* (`dev_010`).
   - Reason in V2.2: `MISSING_SOURCE_DATA`.
   - V2.4 Action: Explicitly mapped and retained as `abstain` due to missing customer sentiment/friendliness ratings in `dev_010`.
2. **18 Clarification-Dependent Questions**:
   - Categorized in V2.2 as `FEASIBLE_WITH_BUSINESS_RULE_CLARIFICATION`.
   - Breakdown:
     - **11 Credit Debt & Repayment Questions** (`q_16e72d67a5f4`, `q_2d5eb3a196b7`, `q_3c935a94dc79`, `q_48b77f4a1b30`, `q_69b7d08012e5`, `q_aacb2ba3f300`, `q_ae44d3539448`, `q_bbfddbd1d363`, `q_ca9e9c233325`, `q_d721d81da2d5`, `q_ee2df6a3e957`): Lack unambiguous customer repayment transaction ledgers. Retained as `abstain`.
     - **4 Gross Profit / Lãi Gộp Questions** (`q_1c2ff6b4820f`, `q_39abf982c56e`, `q_57028085023b`, `q_b24515210e17`): Subject to conflicting inventory cost valuation definitions. Retained as `abstain`.
     - **2 Multi-party Debt Summaries** (`q_bc879c2a6de5`, `q_d2c646bb39ec`): Retained as `abstain`.
     - **1 Top-3 Ranking List** (`q_4c8fda6cf0df`): Retained as `abstain` due to list formatting penalty risks.

---

## 4. Cross-Package Overlap Audit

We audited whether any of the 170 questions overlap with other work packages or categories:

| Target Package / Category | Target Stores | Overlap with V2.4 170 Questions | Impact on Other Packages |
|:---|:---|:---:|:---|
| **Work Package 1 (WP1)** | `dev_001`, `dev_002`, `dev_004`, `dev_005` | **0** | Completely disjoint stores. Zero overlap. |
| **Work Package 3 (WP3)** | `dev_007`, `dev_008`, `dev_009` | **0** | Completely disjoint stores. Zero overlap. |
| **Work Package 4 (WP4)** | `dev_011`, `dev_012`, `dev_013` | **0** | Completely disjoint stores. Zero overlap. |
| **Work Package 5 (WP5)** | `dev_003`, `dev_014` | **0** | Completely disjoint stores. Zero overlap. |
| **13 Hard-Locked Abstains** | Global (all stores) | **1** (`q_76bdadbeb802`) | Maintained as `abstain` in V2.4. Zero regression. |
| **Other Unsupported** | Global | **18** | Maintained as `abstain` in V2.4. Zero regression. |

---

## 5. Provenance of the 27 Promoted Answers

All 27 questions promoted to substantive answers in V2.4 were cross-referenced against the original 151 candidate set:
- **`27 / 27` (100.0%) belong strictly to the original 151 candidate set.**
- **`0 / 27` (0.0%) originate from the 19 excluded questions.**
- **`0 / 27` (0.0%) touch any other store outside `dev_006` and `dev_010`.**

The detailed question-by-question diff is recorded in [`reports/v2_4a/WP2_CANDIDATE_ID_DIFF.csv`](file:///D:/Github/Zalo%20AI%20Challenge/reports/v2_4a/WP2_CANDIDATE_ID_DIFF.csv).
"""

with open(OUT_DIR / "WP2_CANDIDATE_COUNT_RECONCILIATION.md", "w", encoding="utf-8") as f:
    f.write(md_text)

print("Generated reports/v2_4a/WP2_CANDIDATE_COUNT_RECONCILIATION.md")
