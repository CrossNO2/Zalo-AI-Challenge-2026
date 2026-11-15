# DATAMATE V2.0 — PHASE 1A: DATA QUARANTINE & ANOMALY HANDLING POLICY

**Project:** DataMate — Zalo AI Challenge 2026  
**Track:** SLM — Small Language Model (≤15B parameters)  
**Milestone:** V2.0 Canonical Architecture & Source Mapping (Phase 1A)  
**Status:** DESIGN ONLY — PENDING ARCHITECTURE APPROVAL  
**Date:** 2026-11-02  

---

## 1. Quarantine Philosophy & Zero-Loss Objective

In enterprise production data systems, data cleaning must never be destructive. When raw data contains malformed, ambiguous, or corrupted values:
1. **Never Silently Drop:** Unexplained record deletion invalidates auditability and conceals system defects.
2. **Never Force Invalid Types:** Forcing a corrupted date string into `NULL` without notification creates silent calculation errors.
3. **Isolate with Full Lineage:** Corrupted rows are routed to structured **Quarantine Tables**, logged with explicit error codes, and audited against raw totals.

---

## 2. Quarantine Table Schema (`quarantine_records`)

Every quarantined record is stored in a dedicated table preserving its full raw contents:

| Column Name | Physical Type | Description |
|:---|:---|:---|
| `quarantine_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` | Unique quarantine event ID |
| `store_id` | `TEXT` | Store code (e.g. `'dev_009'`) |
| `source_table` | `TEXT` | Raw Bronze table name |
| `source_file` | `TEXT` | Relative path to source file |
| `source_row_num` | `INTEGER` | 1-based physical line index in source file |
| `error_code` | `TEXT` | Standardized anomaly code (e.g. `ERR_DATE_MALFORMED`) |
| `error_column` | `TEXT` | Specific column triggering the quarantine |
| `raw_value` | `TEXT` | Raw text value that failed validation |
| `raw_payload_json` | `TEXT` | Complete JSON serialization of the raw row |
| `quarantine_reason` | `TEXT` | Detailed diagnostic explanation |
| `quarantined_at` | `TIMESTAMP` | UTC timestamp of quarantine event |

---

## 3. Quarantine Trigger Matrix & Error Code Taxonomy

| Error Code | Trigger Condition | Example Raw Value | Severity | Quarantine Action |
|:---|:---|:---|:---:|:---|
| **`ERR_DATE_MALFORMED`** | Date string cannot be parsed into a valid calendar date between 2020-01-01 and 2030-12-31 | `'31/02/2025'`, `'invalid_date'`, `'-'` | High | Row routed to quarantine; order excluded from time-sliced queries |
| **`ERR_CURRENCY_UNPARSEABLE`** | Revenue, price, or amount field contains letters without recognized multiplier (`'k'`, `'tr'`) | `'chưa rõ'`, `'hàng tặng'`, `'xyz123'` | High | Row routed to quarantine; prevents SQL cast failure |
| **`ERR_SUMMARY_ROW_DETECTED`** | Row matches POS reconciliation summary pattern (`'Tổng ngày'`, `'Cộng ngày'`, etc.) | `Đối tác: 'Tổng ngày 19/04'` in `dev_009` | Medium | Segregated to `slv_*_daily_reconciliations`; excluded from sales orders |
| **`ERR_ORPHAN_ORDER_BOUNDARY`** | Multi-line continuation row found with `order_id = NULL` without any preceding valid order header | Row 1 in sheet has `order_id = NULL` | High | Quarantined; prevents orphan items from adopting arbitrary orders |
| **`ERR_MISSING_UNIT_CONVERSION`** | Product sold in a unit not defined in `DanhSachQuyDoi.xlsx` | Medicine sold in `'lọ'` but conversion table only lists `'viên'` and `'vỉ'` | Medium | Default conversion factor = 1.0; logged to quarantine audit for verification |
| **`ERR_DUPLICATE_EXPORT_LINE`** | Exact byte-for-byte duplicate line item within the same order | Line 20614 in `dev_009_danh_sach_hoa_don.csv` | Low | Kept in Silver with `is_duplicate_line = 1`; filtered out in Gold views |
| **`ERR_CORRUPT_ZERO_BYTE_FILE`** | Database file is 0 bytes | `train/train/data/biz_101/pos.sqlite` | Low | Flagged in ingestion manifest; database connection aborted safely |

---

## 4. Reconciliation & Audit Verification Contract

At the conclusion of any ingestion and standardization run:

$$\text{Total Bronze Rows} = \text{Clean Silver Rows} + \text{Quarantined Rows} + \text{Segregated Summary Rows}$$

An automated reconciliation script must verify this equation to the exact integer. Any discrepancy aborts the deployment gate immediately.
