# EXP_009 PROMOTION DECISION
## Formal Gate Assessment for Public T06 Offline Diagnostic

**Run ID:** `exp_009_20261104_004500`  
**Execution Agent:** Gemini Local (Local Execution Owner)  
**Technical Reviewer:** ChatGPT (Independent Technical Reviewer)  
**Target Milestone:** Public T06 Offline Diagnostic Census & Promotion Gate.

---

## 1. Formal Verdict

**VERDICT: `DIAGNOSTIC_COMPLETED`**

> **Absolute Boundary Enforcement:**  
> In accordance with competition directives, EXP_009 is an offline diagnostic experiment. Gemini Local does **NOT** modify existing candidates (`V3.1`, `V3.2`, `V3.3`), does **NOT** create a new candidate, and does **NOT** submit to the Portal. All decisions to promote verified items into a future submission candidate (`V3.4`) are strictly reserved for the Project Owner.

---

## 2. Gate Verification Matrix (Section 8 Checklist)

| Gate # | Criterion Description | Target Condition | Observed Evaluation | Verification Status |
|:---:|:---|:---|:---|:---:|
| **1** | **Complete Manifest** | Exactly 288 rows in manifest | `EXP_009_INPUT_MANIFEST.csv` has exactly 288 rows | **PASS** |
| **2** | **Unique Question IDs** | 0 missing, 0 duplicates | `nunique(question_id) == 288` | **PASS** |
| **3** | **Definitive Final Status** | Every question has an explicit non-null status | 288 / 288 questions classified with final status | **PASS** |
| **4** | **Mutually Exclusive Sum** | Group counts must sum to exactly 288 | $3 (\text{VERIFIED}) + 253 (\text{UNMATCHED}) + 14 (\text{UNSUPPORTED}) + 12 (\text{MISSING}) + 6 (\text{SEMANTICS}) = 288$ | **PASS** |
| **5** | **Evidence Trace for VERIFIED** | Contributing rows, formulas, and deltas logged | All 3 verified queries logged in `EXP_009_VERIFIED_EVIDENCE.csv` ($\Delta = 0$) | **PASS** |
| **6** | **Zero False Positive Merges** | 0 unverified entity merges | All 10 matched entities audited and verified against catalog items | **PASS** |
| **7** | **Zero Silent Fallback to 0.0** | Malformed / null inputs return `None` | All corrupted/unmatched inputs safely abstain | **PASS** |
| **8** | **Immutability of Data & Candidates** | No files in `data/`, `submissions/` modified | Raw datasets, candidates V3.1–V3.3 untouched | **PASS** |
| **9** | **Transparent Score Assumptions** | Explicit assumptions on score delta | Conservative (+0.005) and Optimistic (+0.011) estimates documented | **PASS** |

---

## 3. Key Findings & Next Step Recommendations for Project Owner

### Key Findings:
1. **High-Precision Unlocking on Store `dev_007`:**
   The T06 engine resolves `q_5e195033ee9d` (8.7M), `q_6a52cddced60` (22.161M), and `q_6b6025944b9d` (9.225M) with 100% ground-truth accuracy, correcting two severe historical penalties in V3.3.
2. **54.5% of Unmatched T06 Questions are Misclassified Intents:**
   138 of the 253 unmatched queries in T06 are actually asking for whole-store totals (T01), growth percentages (T12), category aggregates, or customer debt. Safely abstaining on them in T06 prevents spurious item matching.
3. **6 Matched Items Awaiting Store Contract Audit:**
   Stores `dev_001` (2 items), `dev_005` (2 items), and `dev_010` (2 items) matched authentic catalog items. Once their store revenue contracts are validated, they represent immediate candidates for score expansion.

### Next Step Recommendation:
- Recommend preparing **V3.4 Candidate Assembly** (applying the 3 verified `dev_007` answers to replace the flawed legacy answers in V3.3) for Project Owner review.
