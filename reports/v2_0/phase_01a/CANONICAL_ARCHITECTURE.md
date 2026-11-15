# DATAMATE V2.0 — PHASE 1A: CANONICAL DATABASE ARCHITECTURE SPECIFICATION

**Project:** DataMate — Zalo AI Challenge 2026  
**Track:** SLM — Small Language Model (≤15B parameters)  
**Milestone:** V2.0 Canonical Architecture & Source Mapping (Phase 1A)  
**Author:** Local Implementation Agent  
**Reviewer / Authority:** ChatGPT (Technical Lead)  
**Status:** DESIGN ONLY — PENDING ARCHITECTURE APPROVAL  
**Date:** 2026-11-02  

---

## 1. Architectural Mission & Principles

The mission of the DataMate V2.0 Canonical Data Architecture is to bridge heterogeneous, messy raw retail exports (Excel sheets with decorative banners, CSV files with POS summary rows, SQLite tables, handwritten notebooks) and deterministic SQL querying required by our Small Language Model (Qwen3.5-4B).

### Non-Negotiable Architectural Principles:
1. **Separation of Concerns (Bronze–Silver–Gold):**
   - **Bronze (Preservation):** Raw values and source layout preserved verbatim with forensic lineage metadata.
   - **Silver (Standardization):** Strongly-typed, parsed, deduplicated, and scoped-forward-filled tables where anomalies are quarantined or segregated.
   - **Gold (Consumption):** Business-ready analytical views aligned strictly with the official Rulebook (§1–§9).
2. **Strict Invariance of Raw Data:** Raw sources are treated as immutable read-only media.
3. **No Uncalibrated Forward-Fill:** Global forward-fill (`df.ffill()`) is explicitly forbidden. Forward-fill is scoped strictly within verified multi-line order boundaries.
4. **Idempotency & Determinism:** Every step from Bronze to Gold must be 100% reproducible via declarative transformation rules.

---

## 2. High-Level Data Flow & Architecture

```mermaid
flowchart TD
    subgraph Raw_Sources ["Raw Multi-Store Sources (44 Stores, 5.3M Rows)"]
        CSV["Raw CSV Files (e.g. dev_009)"]
        XLSX["Excel Workbooks (e.g. dev_004, dev_002)"]
        SQLITE["POS SQLite DBs (e.g. dev_006, biz_123)"]
    end

    subgraph Bronze_Layer ["Bronze Layer (Verbatim Ingestion)"]
        B_Raw["bronze_* tables\n+ _source_file\n+ _source_sheet\n+ _source_row_num\n+ _source_sha256\n+ _ingested_at"]
    end

    subgraph Silver_Layer ["Silver Layer (Cleansed & Typed)"]
        S_Clean["silver_* tables\n- ISO YYYY-MM-DD Dates\n- INTEGER/REAL Currencies (parsed '90k')\n- Scoped Order-Boundary ffill\n- Rulebook §9 Deduplication\n- Partition-Merged Tables (_all)"]
        S_Quar["quarantine_* tables\n- Unparseable rows\n- Isolated summary rows (dev_009)"]
    end

    subgraph Gold_Layer ["Gold Layer (Business Views)"]
        V_OrderItems["v_gold_sales_order_items (Line Item Grain)"]
        V_Orders["v_gold_sales_orders (Order Header Grain)"]
        V_Inventory["v_gold_inventory_balance (Stock Balance Grain)"]
        V_Purchases["v_gold_purchase_items (Procurement Grain)"]
        V_Customers["v_gold_customers (Customer Master Grain)"]
        V_Repair["v_gold_repair_tickets (dev_012 Vehicle Grain)"]
        V_Phone["v_gold_phone_transactions (dev_014 Trade-in/Installment)"]
    end

    subgraph SLM_Execution ["SLM Inference Engine"]
        Qwen["Qwen3.5-4B StructuredQueryPlan"] --> DeterministicSQL["Deterministic SQL Query Generator"]
        DeterministicSQL --> Gold_Layer
    end

    CSV --> B_Raw
    XLSX --> B_Raw
    SQLITE --> B_Raw
    B_Raw --> S_Clean
    B_Raw --> S_Quar
    S_Clean --> V_OrderItems
    S_Clean --> V_Orders
    S_Clean --> V_Inventory
    S_Clean --> V_Purchases
    S_Clean --> V_Customers
    S_Clean --> V_Repair
    S_Clean --> V_Phone
```

---

## 3. Bronze Layer Specification (Raw Preservation)

### Objective:
Store every raw cell exactly as exported, attaching audit lineage to verify data provenance.

### Ingestion Contract:
1. **Zero Transformation:** No column renaming, no trimming, no type casting, no row filtering.
2. **All Columns as TEXT:** In SQLite/parquet, all incoming values are stored as raw text strings to prevent silent precision truncation.
3. **Mandatory Audit Lineage Envelope:** Every Bronze table appends 5 audit columns:
   - `_store_id`: Business identifier (e.g. `'dev_009'`).
   - `_source_file`: Relative file path from repo root (e.g. `'public_test/public_test/data/dev_009/danh_sach_hoa_don.csv'`).
   - `_source_sheet`: Worksheet name (for Excel) or table name (for SQLite) or `'default'` (for CSV).
   - `_source_row_num`: 1-based original line/row number in the physical file.
   - `_source_sha256`: SHA256 checksum of the source file.
   - `_ingested_at`: UTC timestamp of ingestion.

---

## 4. Silver Layer Specification (Controlled Standardization)

### Objective:
Transform raw Bronze records into structurally sound, typed, relational tables with documented handling of data anomalies.

### Core Processing Directives:
1. **Date Standardization:**
   - All temporal fields converted to ISO 8601 `YYYY-MM-DD` (and optional `HH:MM:SS`).
   - Validated against the `calendar` lookup table.
2. **Numeric & Currency Parsing:**
   - Shorthand multipliers parsed: `'90k'` -> `90000`, `'1.5tr'` -> `1500000`.
   - Thousands separators (dots and commas) stripped cleanly.
   - Output types: `INTEGER` for currency/dong amounts, `REAL` for fractional quantities.
3. **Scoped Order-Boundary Forward-Fill:**
   - Forward-fill is executed **only within verified order groups** delimited by an explicit starting order key (`Mã đơn`, `Số phiếu`).
   - Forward-fill terminates immediately upon encountering a summary marker (`Tổng ngày`, `Cộng`, `Tổng cộng`) or an empty order boundary.
4. **Summary Row Segregation:**
   - Reconciliation rows are tagged with `is_summary_row = 1` or routed to `quarantine_*`.
   - Never mixed with regular transaction rows.
5. **Rulebook §9 Deduplication:**
   - Exact duplicate lines within the same order are flagged `is_duplicate_line = 1` and excluded from primary analytical measures.
6. **Partition Merging (`_all`):**
   - Monthly partitioned tables (`dev_002_banhang_t1..t12`, `dev_005_banhang_thang01..thang12`) are unified via schema-aligned `UNION ALL` into single master tables (`silver_dev_002_orders_all`).

---

## 5. Gold Layer Specification (Business Analytical Views)

### Objective:
Expose standardized analytical views designed to answer competition questions deterministically, encapsulating all Rulebook business rules.

### Standard Gold Views Portfolio:
1. **`v_gold_sales_order_items` (Grain: One line item per order):**
   - Base for: Gross revenue, item quantities, product rankings, category breakdowns.
   - Pre-filtered by default: `is_summary_row = 0 AND order_status NOT IN ('huy', 'tra_hang')`.
2. **`v_gold_sales_orders` (Grain: One order header):**
   - Base for: Total order counts, average order value (AOV), daily customer volume, peak hours.
3. **`v_gold_inventory_balance` (Grain: One product snapshot):**
   - Base for: Current stock, out-of-stock items, inventory asset valuation.
   - Incorporates `DanhSachQuyDoi` unit conversion to base units.
4. **`v_gold_purchase_items` (Grain: One purchase order line item):**
   - Base for: Procurement spending, main suppliers, incoming stock volume.
5. **`v_gold_customers` (Grain: One customer entity):**
   - Base for: Loyal customer ranking, debt tracking, member registrations.
   - Excludes walk-in customers (`'khách lẻ'`) per Rulebook §3.
6. **Domain-Specific Views:**
   - `v_gold_repair_tickets` (`dev_012` motorcycle shop).
   - `v_gold_phone_transactions` (`dev_014` phone trade-ins & installments).
   - `v_gold_cash_shift_logs` (`dev_003` POS shift cash register logs).

---

## 6. Physical Storage & Schema Isolation

- **Database File:** `colab_submission_pack/canonical_v2.db` (Prototype target, isolated from legacy DB).
- **Table Naming Convention:**
  - Bronze: `brz_<store_id>_<source_entity>`
  - Silver: `slv_<store_id>_<entity_name>`
  - Gold: `v_gold_<domain_entity>` (Views with `store_id` filter column).
- **Index Strategy:**
  - B-Tree indexes on `(store_id, order_date)`, `(store_id, order_id)`, and `(store_id, product_name)`.

---

## 7. Change Control & Verification Plan

```
[DESIGN-ONLY GATE CONFIRMATION]
- Database construction will NOT commence until Technical Lead approves this architecture.
- Full SQL DDL scripts and ingestion pipelines will be developed in Phase 1B under strict sandbox validation.
- All 11 repaired dev_009 queries and 19 existing correct queries from V1.1 will serve as mandatory regression benchmarks.
```
