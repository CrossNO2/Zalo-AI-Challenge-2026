# DataMate V2.0 — System Architecture

**Document Version:** 2.0  
**Updated:** 2026-11-02  

---

## 🏛 Medallion Data Architecture (Canonical V2)

```
Raw Sources (CSV, Excel, SQLite)
             │
             ▼
      [ Bronze Layer ]
   - Source Row Lineage (_source_row_num, _source_file)
   - Exact raw text preservation
             │
             ▼
      [ Silver Layer ]
   - Scoped order-boundary ffill (slv_dev_004)
   - Numeric type normalization ('90k' -> 90000)
   - Summary row segregation -> quarantine_records (slv_dev_009)
   - Monthly partition union (slv_dev_002, slv_dev_005)
             │
             ▼
       [ Gold Layer ]
   - Business views: v_gold_sales_orders, v_gold_sales_order_items
   - Dimension conformance with calendar table
```

---

## ⚡ Execution Pipeline Architecture

```
User Query (Vietnamese)
          │
          ▼
   [ NLU Router ] ─────── (Uncertain / Ambiguous) ───► Abstain (PA Guard)
          │
          ▼
 [ StructuredQueryPlan ] (Draft 2020-12 Contract)
          │
          ▼
   [ SQL Compiler ] ────► Allowed table/column verification
          │
          ▼
[ Deterministic Engine ] ─► Read-only SQLite (`canonical_v2.db`)
          │
          ▼
 [ Answer Validator ] ──► 12 Competition Integrity Checks
          │
          ▼
   submission.jsonl
```
