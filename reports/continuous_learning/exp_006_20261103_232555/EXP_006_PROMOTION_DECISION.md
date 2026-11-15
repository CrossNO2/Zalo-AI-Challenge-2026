# EXP_006: PROMOTION GATE DECISION RECORD
**Target Module:** T06 Exact-Match Entity Resolution Engine  
**Stores Evaluated:** `biz_115`, `biz_106`, `biz_104`, `biz_101`, `dev_007`  
**Execution Timestamp:** `2026-11-03 23:25:55`  
**Gate Status:** **BLOCKED**  
**Final Promotion Verdict:** **NOT_PROMOTED**  

---

## 1. Formal Promotion Criteria Assessment

In accordance with the DataMate Continuous Learning Framework and zero-tolerance submission safety policies, promoting an entity resolution module from a bounded pilot (`EXP_005`) to multi-store production requires 100% adherence to all 5 criteria:

| Criterion | Requirement | Target Threshold | Actual Result | Evaluation Evidence | Status |
| :--- | :--- | :---: | :---: | :--- | :---: |
| **Criterion 1** | **Precision on True Exact Matches** | **100.0%** (0 false merges) | **97.8%** (1 false merge in 46 runs) | `ADV_02_SIM_02`: `Matcha latte (M)` falsely matched `Latte (M)` due to substring shadowing. | **FAIL** |
| **Criterion 2** | **Modifier Boundary Preservation** | **100.0%** (0 modifier collisions) | **100.0%** | Size, diameter (`D32` vs `D50`), volume (`19L` vs `500ml`), and unit boundaries remained strictly isolated. | **PASS** |
| **Criterion 3** | **Conservative Abstention on Alien/Ambiguous Queries** | **100.0%** (0 zero-fills, 0 wild guesses) | **100.0%** | All 5 alien or missing entity queries produced safe abstentions (`UNMATCHED` / `candidates=0`). Exactly 0 zero-fill fallbacks. | **PASS** |
| **Criterion 4** | **Zero Regressions on Baseline (`dev_007`)** | **0 Regressions** | **0 Regressions** (3/3 PASS) | `q_5e195033ee9d` (8.7M), `q_6a52cddced60` (22.161M), `q_6b6025944b9d` (9.225M) matched and verified. | **PASS** |
| **Criterion 5** | **Execution Scalability & Determinism** | **< 50 ms / lookup** | **0.033 ms avg** (0.092 ms max) | Evaluated over 46 runs across 5 stores; strictly sub-millisecond, deterministic regex execution. | **PASS** |

---

## 2. Gate Determination & Detailed Rationale

### Final Verdict: `NOT_PROMOTED`

### Rationale:
1. **Critical Safety Violation (Criterion 1):** In `biz_106`, query `ADV_02_SIM_02` asked for *"Tháng 5/2025 bán được bao nhiêu ly Matcha latte (M)?"*. The naive substring containment check matched `'Latte (M)'` because it appeared earlier in the catalog sequence and is a string subset of the query. 
   - On the competitive portal, emitting the revenue of *Latte* instead of *Matcha Latte* results in a **-1 penalty**.
   - Under Rulebook §1.1 (+1 for correct, -1 for incorrect, 0 for abstention), false entity merges are catastrophic to leaderboard ranking.
2. **Train Dataset Generalization (20/20 PASS):** On genuine Train queries where compound name collisions do not occur, the exact matcher achieved **100% precision** across diverse sectors (beverage, bakery, construction pipes, electrical cables, building materials, and retail grocery).
3. **Safety of Abstention Maintained (100%):** Under-specified queries, missing entities, and alien packages (`Lavie 500ml`) were safely abstained. Zero silent 0s were emitted.

---

## 3. Mandatory Remediation Checklist for Promotion

The following architectural updates are required before `EXP_006` can be re-gated for promotion:

1. [ ] **Longest-Match First Rule:** In `ExactMatchResolver`, sort the candidate catalog items by `len(norm_name)` descending so longer compound names (`Matcha latte`) are matched before shorter names (`Latte`).
2. [ ] **Word-Boundary Token Matching:** Replace Python's `raw.lower() in query.lower()` with word-boundary regex (`r"\b" + re.escape(term) + r"\b"`).
3. [ ] **Canonical Modifier Parsing:** Canonicalize `size M`, `(M)`, `- M`, and `M` into a structured dictionary key `{"size": "m"}` and strip it from the lexical comparison string.
4. [ ] **Cross-Store Data Adapters:** Standardize multi-sheet Excel, formatted string currency parsing, and Vietnamese text date parsing into dedicated store data adapters.

---

## 4. Operational Boundaries

- **No Candidate Modification:** The production candidate files (`V3.2`, `V3.3`) and the verified baseline (`reports/public_e2e/20261103_220633/`) remain frozen and intact.
- **No Portal Submission:** No file was submitted to the portal.
- **Isolation Preserved:** The experiment remained strictly local, deterministic, and evidence-grounded.
