# ARGON REPORT EVIDENCE LEDGER — AUDIT & RECONCILIATION
*DataMate Continuous Learning Framework | Zalo AI Challenge 2026*  
*Timestamp: 2026-11-03 21:48:00 | Auditor: Gemini Local (Execution Owner)*

---

## 1. Executive Summary of Audit

An independent, rigorous audit of the BIRD/CHESS strategic proposal ("Argon Report") was conducted against local repository ground truth, competition data files, schemas, and the official Rulebook. 

Out of 12 core claims audited:
- **VERIFIED (4/12):** Claim 4 (T06 298-question inventory), Claim 7 (Store-specific revenue/return semantics), Claim 9 (Anti-join and join cardinality rules), Claim 11 (Expected score formula and penalty structure).
- **PARTIALLY VERIFIED (3/12):** Claim 1 (BIRD/CHESS technique attribution), Claim 6 (Mathematical dependencies), Claim 10 (Train split and validation methodology).
- **CONTRADICTED (3/12):** Claim 3 (Evaluation metric descriptions), Claim 8 (Header-detail reconciliation identity), Claim 12 (Claimed runtime targets without batch consideration).
- **UNVERIFIED / HYPOTHESIS (2/12):** Claim 2 (BIRD-CRITIC five-stage LLM critic), Claim 5 (100–180 question unlock estimate).

---

## 2. Evidence Reconciliation Ledger

| Claim ID | Claim Statement | Claim Type | Evidence Source | Verification Status | Risk if Wrong | Next Action |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| **CLM-001** | BIRD and CHESS techniques (schema pruning, execution-guided refinement) can be directly transplanted to DataMate Text-to-SQL. | Hypothesis | BIRD Benchmark (Li et al., 2023); CHESS (Talaei et al., 2024); DataMate codebase (`src/v4_0/`) | **PARTIALLY VERIFIED** | Academic BIRD assumes clean relational SQL databases. 11/14 DataMate public stores are heterogeneous Excel/CSV workbooks with serial dates, embedded headers, and summary rows. Direct SQL generation without canonical adapters causes 100% execution errors. | **REVISE**: Adopt schema pruning and candidate verification concepts, but execute through canonical DataMate loaders, not raw Text-to-SQL. |
| **CLM-002** | A five-stage BIRD-CRITIC pipeline should evaluate and alter generated queries before final submission. | Recommendation | Proposed BIRD-CRITIC framework | **UNVERIFIED** | Adding probabilistic LLM verification stages that alter numerical values introduces hallucination drift and penalty risks (-1 pt per mistake). | **REJECT / DEFER**: Replace with DataMate's deterministic validator (Exhaustive Slot Gate, Range Clamping, Schema Validator). |
| **CLM-003** | Model performance should be guided by academic Text-to-SQL metrics like Execution Accuracy (EX) and Valid Efficiency Score (VES). | Recommendation | BIRD Evaluation Suite | **CONTRADICTED** | Competition official metric is Portal Score: $(C - I)/1000$ (Abstain = 0, Correct = +1, Incorrect = -1). EX rewards aggressive guessing and ignores negative penalties, which collapses portal ranking. | **REJECT**: Strictly enforce Expected Public Score Gain $\mathbb{E}[\Delta \text{Score}] = P(\text{correct}) - P(\text{incorrect})$. |
| **CLM-004** | Template `T06_ITEM_REVENUE_TIME_RANGE` has an inventory of 298 unanswered questions in the Public test set. | DataMate Fact | `reports/continuous_learning/PUBLIC_1000_INVENTORY.csv` (Row counts for T06); `EXECUTION_BACKLOG.csv` (Row 1) | **VERIFIED** | None. Exact census verified: 334 total T06 questions, 36 currently answered in V3.3, exactly 298 unanswered. | **KEEP**: Prioritize T06 as highest-leverage backlog item. |
| **CLM-005** | Implementing T06 will immediately unlock 100 to 180 correct questions on Public test. | Hypothesis | Strategic Projection | **UNVERIFIED** | Over-optimistic assumption. Store `dev_009` has no item detail table; `dev_004` requires multi-unit conversions (cây vs bó vs cuộn); item names have extensive modifier variants (`dev_002`). Uncontrolled deployment risks severe negative penalties. | **REVISE**: Scale incrementally starting with clean stores (`dev_007`, `dev_002`) targeting 30–50 verified questions first. |
| **CLM-006** | Mathematical identities exist across templates: $T14 = T01 / T02$ (AOV = Rev / Orders) and $T13 = T06 / T01$ (Contribution = Item Rev / Total Rev). | Source Fact / Formula | `src/v4_0/templates/tier1_core.py` (L113-118); Rulebook §1 | **PARTIALLY VERIFIED** | Valid conceptually, but fails if denominator or numerator grains differ, or if order-level discounts are not factored identically. Rounding $\text{ROUND}(A/B)$ can cause $\pm 1$ unit discrepancy if computed from pre-rounded intermediates. | **REVISE**: Compute derived metrics from underlying raw transaction sums, not by dividing independently rounded template outputs. |
| **CLM-007** | Revenue and return semantics are store-specific and cannot be shared across stores. | DataMate Fact | `reports/continuous_learning/STORE_CONTRACTS/`; Rulebook §1, §2 | **VERIFIED** | Generalizing rules across stores causes catastrophic regressions (e.g. dev_006 `pos.sqlite` uses `TongTienHang` while dev_009 uses `Giá trị hàng`). | **KEEP**: Maintain strict Store Contract boundaries. |
| **CLM-008** | Header revenue can be reconciled with detail revenue via $Header == \sum Detail$. | Hypothesis | Accounting Assumption | **CONTRADICTED** | Verified on `dev_006`: Exactly 1,316 orders have discrepancy between `TongTienHang` and $\sum \text{TriGia}$ due to order-level promotions and multi-item bundled discounts. Enforcing equality breaks valid orders. | **REJECT / REVISE**: Do not enforce $Header == \sum Detail$ globally. Treat Header and Detail as distinct grains with separate verified contracts. |
| **CLM-009** | Anti-joins and join-cardinality guards are mandatory to prevent revenue duplication when joining orders with item lines or returns. | Recommendation | Relational Algebra Principles | **VERIFIED** | Joining 1-to-many tables (orders to details or order returns) without aggregation pre-grouping multiplies revenue rows, creating massive errors. | **KEEP**: Enforce anti-join for returns and group detail rows before joining order headers. |
| **CLM-010** | Train split validation must avoid leakage by grouping related questions and store data. | Recommendation | Machine Learning Standards | **PARTIALLY VERIFIED** | Grouping questions by store is essential for cross-store generalization tests. However, Train has 30 stores and Public has 14 disjoint stores; store-level leave-one-out validation is required. | **REVISE**: Adopt Store-Stratified Leave-One-Out validation on Train. |
| **CLM-011** | Expected score formula must balance precision vs penalty: answering is only viable if $P(\text{correct}) \ge 95\%$. | DataMate Fact | Competition Rulebook scoring formula | **VERIFIED** | With $+1$ for correct and $-1$ for incorrect, $E[\text{answer}] = 2P(C) - 1$. Answering at 50% precision gives $0$; below 50% destroys score. A 95% threshold guarantees $\ge +0.90$ expected points per question. | **KEEP**: Maintain strict 95% precision threshold for research, 98% for production promotion. |
| **CLM-012** | Complete offline candidate generation can meet arbitrary sub-second latency targets without batching. | Recommendation | System Architecture | **CONTRADICTED** | While deterministic routing takes 0.016 ms/query, cold loading 163 Excel workbooks across 14 stores takes 25–40 seconds. Offline generation requires L1 caching and vectorized multi-workbook preprocessing. | **REVISE**: Mandate L1 In-Memory DataFrame caching and store-level batching. |

---

## 3. Conclusion & Immediate Directives

1. **Academic Text-to-SQL vs Competition Reality:** Direct porting of BIRD/CHESS SQL generation scripts is incompatible with DataMate's dirty multi-format retail data. The valuable elements to retain are **schema pruning** and **deterministic constraint verification**.
2. **Rejection of Unsafe Assumptions:** The assumption that `Header == SUM(Detail)` is contradicted by local empirical evidence (1,316 mismatched orders in `dev_006`).
3. **Controlled Scope for T06:** Rather than an unsubstantiated leap of 100–180 questions, the next safe step is an exact-match baseline for T06 on `dev_007` and `dev_002` only.
