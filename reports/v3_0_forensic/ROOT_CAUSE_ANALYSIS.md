# DATAMATE V3.0 — ROOT CAUSE ANALYSIS

**Project:** DataMate — Zalo AI Challenge 2026 (SLM Track)  
**Subject:** Post-Mortem Root Cause Analysis for Official Submission #5 Score Discrepancy  
**Auditor Role:** Senior Data Engineer + Analytics Architect  
**Audit Mode:** STRICT READ-ONLY  

---

## 1. Problem Statement

Internal validation reported:
- **115 Substantive Answers**
- **0 Incorrect Answers**
- **Expected Score:** `0.11500`

Official Zalo AI Challenge Leaderboard Score:
- **Public Score:** `0.04500` ($C = 80$, $I = 35$, $A = 885$)
- **Deficit:** $-70$ net points compared to expectation.

---

## 2. Five Structural Root Causes

### 1. Tautological Validation Fallacy
- **Mechanism:** In the V3.0 overnight workflow, validation tests verified whether candidate answers matched the output of `MetricEngine`. Because `MetricEngine` generated the answers, this constituted a tautology ($A \equiv A$).
- **Impact:** Systemic misinterpretations of dataset columns (such as changing `TongTien` to `Giá trị hàng`) passed all automated tests with 100% internal confidence.

### 2. Retrospective Mutation of Proven Baselines
- **Mechanism:** In V2.0, all 21 questions in `dev_009` were proven 100% correct by official portal scoring. Instead of treating these 21 answers as immutable ground truth for the competition benchmark's conventions, the V3.0 development modified 8 of them based on a theoretical reading of Rulebook §1 Line 15.
- **Impact:** 8 guaranteed correct answers were converted into 8 penalized incorrect answers, inflicting a 16-point net penalty on the leaderboard.

### 3. Disregard for Dataset-Level Benchmark Conventions
- **Mechanism:** Across `dev_009`, `dev_006`, and `dev_010`, the benchmark ground truth consistently evaluates the actual settlement amount (`TongTien`, `TongThanhToan`, `Thành tiền`), whereas the engineering pipeline attempted to enforce catalog pre-discount totals (`Giá trị hàng`, `TongTienHang`, `chi_tiet_don.Cộng`).
- **Impact:** 15 questions across 3 stores were uniformly graded as incorrect.

### 4. Overly Permissive Entity Resolution (Fuzzy Matching)
- **Mechanism:** When matching product names, SQL `LIKE` and substring matching were employed without strict token-level validation. For example, matching `%latte%` in `dev_002` aggregated both `Latte (M)` and `Matcha latte (M)`.
- **Impact:** Introduced factual counting errors into otherwise straightforward product aggregation queries.

### 5. Static Approximations for Dynamic Temporal Concepts
- **Mechanism:** In `dev_007` and `dev_008`, questions asking for inventory value on specific dates ("Cuối ngày 19/09/2026", "Hết ngày 22/07/2026") were evaluated using static snapshots of the catalog table (`Giá vốn * Tồn kho`) rather than dynamic temporal stock reconciliation.
- **Impact:** Produced incorrect valuations for time-bounded inventory questions.

---

## 3. Preventive Governance for V3.1

1. **Monotonic Baseline Gate:** No answer previously verified by portal feedback may be modified under any circumstances.
2. **True Dual-Track Decoupling:** Recomputations must be implemented by independent scripts using distinct data structures, never sharing metric classes.
3. **Conservative Promotion:** Any question involving ungrounded business heuristics (e.g., technician commission percentage) must be hard-locked as abstain.
