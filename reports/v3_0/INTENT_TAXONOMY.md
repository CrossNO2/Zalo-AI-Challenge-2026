# DATAMATE V3.0 — INTENT TAXONOMY & QUESTION UNDERSTANDING SPECIFICATION

**Date:** 2026-11-03  
**Status:** COMPLETE & INDEPENDENTLY VERIFIED  
**Scope:** 1,000 Public Test Questions & 3,000 Permitted Training Samples  

---

## 1. Intent Taxonomy Hierarchy

```
INTENT HIERARCHY
├── AGGREGATION
│   ├── SUM (Revenue, Merchandise Total, Product Quantity, Trade-in Value, Commission)
│   ├── COUNT (Completed Orders, Cancelled Orders, Return Orders, Repair Tickets)
│   ├── AVG (Average Order Value, Average Daily Tickets)
│   └── THRESHOLD_AGG (Days with Revenue >= X, Orders with Value >= Y)
├── LOOKUP
│   ├── DATE_LOOKUP (Max Revenue Date, Earliest Date)
│   ├── ENTITY_LOOKUP (Mechanic Tickets, Specific Product Count)
│   └── INVENTORY_LOOKUP (Ending Stock, Total Inventory Cost)
├── TEMPORAL_BOUNDS
│   ├── EXACT_DAY ("hôm nay", "hôm qua", "bữa qua", specific date)
│   ├── RELATIVE_RANGE ("tháng này", "từ đầu năm tới nay", "7 ngày gần nhất")
│   ├── CALENDAR_PERIOD (Specific month, quarter, year)
│   └── PERIOD_COMPARISON ("hơn hay kém bao nhiêu %", "tăng trưởng")
└── COMPLEX_UNSUPPORTED
    ├── AGING_BUCKET (Debt aging 0-7, 8-15, >15 days)
    ├── EXPIRATION_BUCKET (Batches expiring in 90 days)
    └── MULTI_CRITERIA_JOIN (Uncalibrated multi-sheet join)
```

---

## 2. Vietnamese Language Pattern & Normalization Mapping

| Pattern In Question | Resolved Intent | Resolved Temporal Type | Semantic Guardrail |
| :--- | :--- | :--- | :--- |
| `"hôm nay"`, `"hnay"`, `"bữa nay"` | Single Day Aggregation | `EXACT_DAY` | Resolves strictly to `as_of_date` |
| `"hôm qua"`, `"hqua"`, `"bữa qua"` | Single Day Aggregation | `EXACT_DAY` | Resolves strictly to `as_of_date - 1 day` |
| `"tháng này"`, `"tháng ni"` | Period Aggregation | `RELATIVE_MONTH` | Clamps strictly from 1st of month to `as_of_date` (Rulebook Line 33) |
| `"từ đầu năm tới nay"`, `"từ đầu năm tới hết hôm nay"` | Cumulative Aggregation | `YTD` | Clamps strictly from Jan 1st to `as_of_date` (Rulebook Line 34) |
| `"7 ngày gần nhất"` | Rolling Aggregation | `DATE_RANGE` | Clamps to `[as_of_date - 6, as_of_date]` inclusive |
| `"bị huỷ mấy đơn"`, `"đếm đơn huỷ"` | Count Orders | `COUNT` | Target status = `cancelled` |
| `"bán được bnhiu tiền"`, `"dthu"` | Sum Revenue | `SUM` | Target metric = `gross_revenue` (merchandise lines before order discount) |
| `"ngày bán nhiều tiền nhất"` | Max Lookup | `TOP_1_DATE` | Resolves date `"YYYY-MM-DD"`, tie-breaks by date ascending |
