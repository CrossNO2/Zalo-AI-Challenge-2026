# DATAMATE V4.0 — PHASE D: CANONICAL DATA LAYER REPORT

**Audit Date:** 2026-11-03  
**Package:** `src/v4_0/data_layer/`  
**Status:** IMPLEMENTED & UNIT-TESTED (All Tests Passing)

---

## 1. Overview & Architecture

The V4.0 Canonical Data Layer provides a deterministic, zero-guesswork ingestion and transformation layer:
1. **Source Preservation:** Raw files are read strictly in read-only mode (`r` or URI `file:...mode=ro`). No in-place modification or destructive mutation.
2. **Deterministic Normalization:**
   - **Monetary Values (`clean_money`):** Handles complex Vietnamese formatting including comma/dot currency permutations, shorthand suffixes (`k`, `tr`), and trailing currency symbols (`đ`, `VND`). All edge cases verified by negative and positive unit tests.
   - **Temporal Normalization (`parse_iso_date`):** Standardizes ISO (`YYYY-MM-DD`), slash (`DD/MM/YYYY`), dash (`DD-MM-YYYY`), and natural Vietnamese text (`1 thg 6 2025`) into canonical ISO dates.
   - **Boundary Enforcement (`parse_date_range`):** Strictly anchors temporal boundaries against the question's `as_of_date` anchor.
3. **Contract-Driven Loader (`DataLoader`):**
   - Automatically resolves file and database paths across Train and Public store locations.
   - Dynamically loads store configurations from `data/v4_0/store_contracts/{store_id}.json`.
   - Filters out cancelled and returned orders according to the store's verified contract.
   - Strips summary and aggregation rows (e.g. `Tổng ngày`) prior to metric calculation.
   - Implements thread-safe caching to avoid disk re-reads.

---

## 2. Unit & Negative Test Results

Test suite: `tests/v4_0/data_layer/test_parsers.py`
- `test_clean_money_standard`: PASS
- `test_clean_money_vietnamese_units`: PASS
- `test_clean_money_negatives_and_nulls`: PASS
- `test_parse_iso_date`: PASS
- `test_parse_date_range_relative`: PASS
- `test_parse_date_range_month_and_quarter`: PASS
- `test_round_half_up`: PASS

**Phase D Verdict:** PASSED. Canonical Data Layer operational.
