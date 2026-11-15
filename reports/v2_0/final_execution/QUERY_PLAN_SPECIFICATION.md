# DATAMATE V2.0 — STRUCTURED QUERY PLAN SPECIFICATION (PHASE M)

**Timestamp:** 2026-11-02T22:30:45.947104  
**JSON Schema Standard:** Draft 2020-12  
**Specification Artifact:** `reports/v2_0/final_execution/STRUCTURED_QUERY_PLAN_SCHEMA.json`  

---

## 1. Objective & Purpose
The `StructuredQueryPlan` serves as the formal boundary contract between natural language parsing (SLM / Rule Engine) and the Deterministic SQL Execution Engine. By decoupling language understanding from database execution, it guarantees:
1. **Deterministic Execution:** Eliminates hallucinatory SQL syntax or non-existent column queries.
2. **Schema Isolation:** Strictly verifies queries against Gold analytical views (`v_gold_sales_orders`, `v_gold_sales_order_items`) and Silver sanitized tables (`slv_dev_009_orders`, etc.).
3. **Defensive Abstention:** Explicitly supports `abstain: true` when confidence < 0.95 or when queries require unverified columns, preventing negative score penalties.

---

## 2. Core Fields & Semantics

| Field | Type | Description |
|-------|------|-------------|
| `question_id` | `string` | Unique identifier matching input question (`q_*`). |
| `store_id` | `string` | Store code (`dev_001` through `dev_014`). |
| `target_table` | `string` | Target Silver table or Gold view in `canonical_v2.db`. |
| `intent` | `enum` | High-level business intent (`revenue_aggregate`, `order_count`, `unanswerable`, `abstain`, etc.). |
| `query_type` | `enum` | Official output type (`number`, `date`, `percent`, `unanswerable`, `abstain`, etc.). |
| `metric` | `string` | Aggregated field name (e.g., `TongTien`, `order_id`). |
| `dimensions` | `array[string]` | Grouping columns (e.g., `order_date`). |
| `filters` | `array[FilterCondition]` | Parameterized filter conditions (`field`, `operator`, `value`). |
| `sort` | `SortSpec` | Ordering specification (`field`, `direction`). |
| `limit` | `integer` | Row limit for ranking queries. |
| `confidence` | `float` | Estimated confidence [0.0, 1.0]. |
| `abstain` | `boolean` | Flag triggering defensive fallback. |
| `abstain_reason` | `string` | Explanation for abstaining. |
| `raw_sql` | `string` | Pre-validated canonical SQL (optional override). |

---

## 3. Example Valid Plans

### A. Daily Revenue Query (dev_009)
```json
{
  "question_id": "q_0b0081426a17",
  "store_id": "dev_009",
  "target_table": "slv_dev_009_orders",
  "intent": "revenue_aggregate",
  "query_type": "number",
  "metric": "TongTien",
  "filters": [
    {"field": "order_date", "operator": "=", "value": "2025-02-25"},
    {"field": "order_status", "operator": "NOT IN", "value": ["hủy đơn", "trả hàng"]}
  ],
  "confidence": 1.0,
  "abstain": false
}
```

### B. Unanswerable Query (Missing Column per Rulebook §7)
```json
{
  "question_id": "q_5aef26f2ebb6",
  "store_id": "dev_001",
  "intent": "unanswerable",
  "query_type": "unanswerable",
  "confidence": 1.0,
  "abstain": false,
  "abstain_reason": "Store dev_001 has no gender tracking column in dataset (Rulebook §7)"
}
```
