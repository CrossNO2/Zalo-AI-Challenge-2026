# EXP_009 SCORE IMPACT ANALYSIS
## Evaluation of Public T06 Offline Diagnostic against V3.3 Baseline

**Run ID:** `exp_009_20261104_004500`  
**Execution Agent:** Gemini Local (Local Execution Owner)  
**Technical Reviewer:** ChatGPT (Independent Technical Reviewer)  
**Scope:** 288 Frozen T06 Questions in the Public 1,000 Dataset.

---

## 1. Executive Summary

EXP_009 executed an offline diagnostic across all 288 Public questions classified under `T06_ITEM_REVENUE_TIME_RANGE`. 
Using the hardened pipeline (`HardenedEntityResolver` + `VietnameseDateAdapter` + `CurrencyAdapter` + Store Contract validation), the diagnostic identifies:
- **3 VERIFIED high-precision answers** on store `dev_007` with zero calculation delta ($\Delta = 0$).
- **285 SAFE ABSTENTIONS** protecting the submission from false-positive penalty (-1 per incorrect answer).
- **Zero technical errors** and **Zero false-positive entity merges**.

---

## 2. Comparison with V3.3 Candidate Baseline

In the current baseline candidate (`V3.3`):
- Total T06 questions evaluated: **288**
- Questions answered in V3.3: **33 questions**
- Questions abstained in V3.3: **255 questions**

### 2.1 The 3 Verified Targets Analysis

| Question ID | Store ID | Target Menu Item | V3.3 Status | EXP_009 Status | EXP_009 Value | Delta vs GT | Expected Point Delta |
|---|---|---|---|---|---|---|:---:|
| `q_5e195033ee9d` | dev_007 | Bia Sài Gòn Special lon | `abstain` (0 pts) | `VERIFIED` | 8,700,000 VND | 0 | **+1 pt** |
| `q_6a52cddced60` | dev_007 | Sụn gà rang muối | `14,240,000` (-1 pt) | `VERIFIED` | 22,161,000 VND | 0 | **+2 pts** |
| `q_6b6025944b9d` | dev_007 | Trứng chiên thịt bằm | `3,870,000` (-1 pt) | `VERIFIED` | 9,225,000 VND | 0 | **+2 pts** |

* **Critical Architectural Discovery:**
  In V3.3, `q_6a52cddced60` and `q_6b6025944b9d` were answered using a legacy date filter that failed to recognize Excel serial day numbers dumped into POS CSV logs (missing 19 lines on *Sụn gà rang muối*) and missed normalized whitespace variants. These answers were factually incorrect and incurred a **-1 penalty each**.
  By applying `VietnameseDateAdapter` and whitespace-normalized item resolution, both queries achieve exact 100% row parity (128 rows and 107 rows respectively), turning two -1 penalties into two +1 awards (**net gain: +4 points**).
  `q_5e195033ee9d` was previously abstained in V3.3; it is now fully unlocked (**net gain: +1 point**).

---

### 2.2 Why Did 31 Questions Answered in V3.3 Abstain in EXP_009?

In V3.3, 33 questions had answers. Subtracting the 2 corrected targets above leaves 31 questions that abstain in EXP_009. The audit reveals these 31 questions fall into 4 categories:
1. **Misclassified Store Revenue on dev_009 (11 questions):**
   Queries ask for whole-store revenue on single days or ranges (e.g. `q_0b0081426a17`, `q_0bac8c88238d`). They were mislabeled as T06 in the initial keyword triage. In V3.3 they are handled by T01 store revenue logic (`Dedup GiaTriHang`), but in a pure item-revenue diagnostic they abstain because `dev_009` has no item catalog.
2. **Unverified Trade-in / Debt Heuristics on dev_014 (9 questions):**
   Queries ask about trade-in phone deductions (`ThuMayCu.xlsx`). In V3.0 these were answered using ad-hoc column sums without accounting contract verification.
3. **Unverified Mechanic Commission on dev_012 (5 questions):**
   Queries ask about motorcycle repair store revenue. V3.0 applied an unverified 28% commission factor. In accordance with Rulebook Section 1, unverified semantics must abstain.
4. **Provisional Store Heuristics on dev_001 & dev_008 (6 questions):**
   V3.0 answered these using raw column sums with unverified cancellation status filters.

**Verdict:** The abstention of these 31 questions in the T06 pipeline is an intentional, contract-compliant safety behavior.

---

## 3. Score Delta Estimation

### 3.1 Conservative Estimate (Verified-Only Promotion)
Assuming only the 3 verified `dev_007` answers are promoted into candidate generation, while preserving all existing verified T01/T02 answers from V3.3:
- `q_5e195033ee9d`: $0 \to +1$ ($+1$)
- `q_6a52cddced60`: $-1 \to +1$ ($+2$)
- `q_6b6025944b9d`: $-1 \to +1$ ($+2$)
- **Net Point Delta:** **+5 points** on 1,000 questions.
- **Estimated Score Gain:** **+0.005** (e.g., from ~0.413 to ~0.418).

### 3.2 Optimistic Estimate (Cross-Store Unlocking via Contract Audit)
EXP_009 successfully matched 6 additional items across `dev_001` (2 items), `dev_005` (2 items), and `dev_010` (2 items). If store contracts and accounting status filters for these 3 stores are formally audited and approved:
- Potential additional unlocked answers: **6 queries**.
- Potential score gain: **+0.006** additional points.

### 3.3 Explicit Constraints & Governance
- These figures are mathematical estimates based on ground-truth delta analysis, NOT portal-verified scores.
- Under competition directives, Gemini Local does not submit to Portal or generate candidates without explicit Project Owner authorization.
