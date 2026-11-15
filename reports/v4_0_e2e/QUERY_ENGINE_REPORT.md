# DATAMATE V4.0 — PHASE F: DETERMINISTIC QUERY ENGINE REPORT

**Audit Date:** 2026-11-03  
**Package:** `src/v4_0/query_engine/`  
**Status:** IMPLEMENTED & UNIT-TESTED (All Tests Passing)

---

## 1. Query Execution Pipeline & Safeguards

The Deterministic Query Engine coordinates end-to-end question processing without free-form LLM generation:
1. **Contract Gatekeeper:** First checks store status in `data/v4_0/store_contracts/{store_id}.json`. If the store is unverified or provisional, execution is immediately halted, returning `ABSTAIN`.
2. **Intent Routing (`route_question`):** Maps natural language questions to canonical templates (`T01`, `T02`, `T09`, `T14`, `T24`).
   - Safeguards against misrouting: Product-level queries, filtered counts, and item-level nouns are prevented from falling into store-total metrics.
3. **Template Resolution & Execution:** Dispatches to the template registered in `TemplateRegistry`.
4. **Schema Normalization:** Formats answers into official Zalo AI Challenge types (`number`, `date`, `string`, `percent`, `list`, `boolean`, `table`, `unanswerable`).

---

## 2. Unit Testing & Verification Results

Test suite: `tests/v4_0/query_engine/test_engine.py`
- `test_verified_store_question`: PASS (evaluates `biz_101` yesterday's order count -> 37)
- `test_unverified_store_abstains`: PASS (provisional store `biz_102` correctly triggers `ABSTAIN`)
- `test_unrouted_question_abstains`: PASS (out-of-scope question correctly triggers `ABSTAIN`)

**Phase F Verdict:** PASSED. Query Engine operational.
