# DATAMATE V2.0 — DATA QUALITY REVALIDATION REPORT

**Audit Date:** 2026-11-02T22:27:29.418782  
**Scope:** Revalidation of Phase 0 findings across all 44 stores (5.3M raw rows, 170 SQLite tables).  

## 1. Summary of Revalidated Issues

| Issue ID | Store | Severity | Defect Type | Root Cause & Impact | Verified Remediation |
|:---|:---|:---:|:---|:---|:---|
| **DQI-001** | `dev_009` | `P0_BLOCKER` | SUMMARY_ROW_FORWARD_FILL | Daily reconciliation rows forward-filled as orders, inflating revenue by ~9.93B VND | Strict filter: [Đối tác] NOT LIKE 'Tổng ngày%' AND [Trạng thái đơn] NOT IN ('hủy đơn', 'trả hàng') |
| **DQI-002** | `dev_004` | `P0_BLOCKER` | BLANK_CONTINUATION_AND_CURRENCY_SHORTHAND | Multi-line orders leave Ma don blank on rows 2..N; Amount contains strings like '90k' | Scoped order-block forward-fill & regex multiplier parser ('90k' -> 90000) |
| **DQI-003** | `dev_002` | `P1_MAJOR` | MONTHLY_PARTITION_FRAGMENTATION | Monthly file fragmentation requires schema-aligned UNION ALL for yearly metrics | Construct unified master table dev_002_banhang_all |
| **DQI-004** | `dev_005` | `P1_MAJOR` | MONTHLY_PARTITION_FRAGMENTATION | Monthly file fragmentation requires schema-aligned UNION ALL for yearly metrics | Construct unified master table dev_005_banhang_all |
| **DQI-005** | `dev_005` | `P1_MAJOR` | MULTI_UNIT_CONVERSION | Medicines sold in multiple units require unit translation before inventory calculation | Join with DanhSachQuyDoi to compute quantity_base = quantity * conversion_factor |
| **DQI-006** | `dev_012` | `P0_BLOCKER` | DOMAIN_SPECIFIC_SERVICE_RULES | Motorcycle tasks require distinguishing engine oil vs gear oil; warranty tickets have amount = 0 | Task classification regex & warranty filter (Rulebook §6) |
| **DQI-007** | `dev_014` | `P0_BLOCKER` | DOMAIN_SPECIFIC_FINANCIAL_STREAMS | Trade-in value must not be deducted from sales revenue; installment repayments are not new revenue | Segregated view v_gold_phone_transactions with isolated revenue and debt streams |

## 2. Revalidation Verdict
All data quality defect mechanisms identified in Phase 0 are independently re-verified against physical source files. The remediation contracts are verified ready for Bronze/Silver pipeline execution.
