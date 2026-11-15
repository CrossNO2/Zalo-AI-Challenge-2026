# DATAMATE V3.0 — SYSTEM ARCHITECTURE SPECIFICATION

**Project:** DataMate V3.0 — Zalo AI Challenge 2026 (SLM Track)  
**Date:** 2026-11-03  
**Status:** COMPLETE & INDEPENDENTLY VERIFIED  
**Architectural Authority:** Orchestrator / Principal Analytics Architect  

---

## 1. Architectural Philosophy & Guiding Principles

DataMate V3.0 executes a fundamental architectural pivot from speculative generative inference to a **Deterministic Parameterized Analytics Engine**.

### Core Guiding Directive
> **"Thà abstain không mất điểm còn hơn đoán mò bị trừ điểm."**  
> Under asymmetric penalized scoring, an incorrect guess imposes $-1.000$, wiping out the reward of a correct answer. Therefore, every promoted answer must be backed by independently verifiable raw data evidence.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           DATAMATE V3.0 PIPELINE                            │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
                      ┌─────────────────────────────┐
                      │    Input Question (JSONL)   │
                      └─────────────────────────────┘
                                     │
                                     ▼
                      ┌─────────────────────────────┐
                      │  Date & Temporal Resolver   │
                      │  (Rulebook §0 & §2 Bounds)  │
                      └─────────────────────────────┘
                                     │
                                     ▼
                      ┌─────────────────────────────┐
                      │   Business Metric Engine    │
                      │ (Rulebook §1 Revenue Grain) │
                      └─────────────────────────────┘
                                     │
                                     ▼
                      ┌─────────────────────────────┐
                      │ Parameterized Query Engine  │
                      │   (SQL / In-Memory Stream)  │
                      └─────────────────────────────┘
                                     │
                                     ▼
                      ┌─────────────────────────────┐
                      │  Dual-Track QA & Validator  │
                      │   (Bitwise Consistency)     │
                      └─────────────────────────────┘
                                     │
                                     ▼
                      ┌─────────────────────────────┐
                      │ Strict Official Serializer  │
                      │   (Rulebook §9 Schema)      │
                      └─────────────────────────────┘
```

---

## 2. Core Architectural Subsystems

### A. Strict Submission Serializer (`src/v3_0/serializer.py`)
- Strictly enforces Rulebook §9 Line 150:
  `{"id": "...", "type": "...", "answer": ...}`
- **Elimination of `"value"` Key Bug:** Permanently blocks the regression where WP1 emitted `"value"`, which caused portal parsing failure and -16 points in penalties.
- Type enforcement:
  - `number`: Integer VND for currency, integer for discrete items, float only for percentages and non-integer averages.
  - `date`: `"YYYY-MM-DD"` or `"YYYY-MM"`.
  - `abstain`: `{"id": "...", "type": "abstain"}`.

### B. Precision Date Resolution Engine (`src/v3_0/date_engine.py`)
- Authoritative reference date is exclusively `as_of_date` from `questions.jsonl` (never local system time).
- Implements Rulebook §2 Line 33: "Tháng này" $\equiv$ from `YYYY-MM-01` to `as_of_date`.
- Implements Rulebook §2 Line 34: "Từ đầu năm tới nay" $\equiv$ from `YYYY-01-01` to `as_of_date`.
- Implements Rulebook §2 Line 29: "N ngày gần nhất" $\equiv$ $N$ consecutive days ending on `as_of_date`.

### C. Standardized Business Metric Engine (`src/v3_0/metric_engine.py`)
- Standardizes metrics across 11 audited businesses.
- Strictly adheres to Rulebook §1 Line 15 for revenue:
  - `dev_009`: Uses `Giá trị hàng` (line-item sum before whole-order discount).
  - `dev_006`: Uses `TongTienHang` (line-item sum before `ChietKhau`).
  - `dev_010`: Uses `chi_tiet_don.Cộng` (line-item sum).
- Strictly adheres to Rulebook §1 Line 10 for returns:
  - Drops entire order if returned (even partially).
  - Keeps orders in transit (`Đang xử lý` / `shipping`).

### D. Parameterized Query Templates (`src/v3_0/template_engine.py`)
- Pre-compiled, SQL-injection-safe parameterized query templates.
- Generic templates for Aggregation (SUM, COUNT, AVG, MIN, MAX), Lookup, Thresholding, and Period Comparison.

---

## 3. Data Flow & Security Boundaries
1. **Immutable Storage:** `data/`, `public_test/`, and all historical `submissions/` are mounted read-only.
2. **Deterministic Execution:** Pure CPU SQLite / in-memory pandas stream iterators guarantee identical bitwise outputs on every execution.
3. **Zero Untrusted Execution:** No arbitrary LLM SQL text is executed at any stage.
