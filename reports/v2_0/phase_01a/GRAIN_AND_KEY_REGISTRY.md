# DATAMATE V2.0 — PHASE 1A: GRAIN & KEY REGISTRY

**Project:** DataMate — Zalo AI Challenge 2026  
**Track:** SLM — Small Language Model (≤15B parameters)  
**Milestone:** V2.0 Canonical Architecture & Source Mapping (Phase 1A)  
**Status:** DESIGN ONLY — PENDING ARCHITECTURE APPROVAL  
**Date:** 2026-11-02  

---

## 1. Registry Purpose

A frequent failure mode in automated SQL generation is **Grain Confusion** (e.g. summing line item amounts as order counts, or counting customer mentions across multiple orders as distinct customers). 

This registry formally establishes the **Grain** (what exactly one row represents) and the **Key Hierarchy** (Primary Key, Candidate Key, Foreign Key) for every layer in the DataMate V2.0 Canonical Architecture.

---

## 2. Multi-Layer Grain & Key Hierarchy

| Layer | Entity | Entity Grain (What 1 Row Represents) | Primary Key (PK) | Foreign Keys (FK) | Candidate / Business Keys |
|:---|:---|:---|:---|:---|:---|
| **Bronze** | `brz_*` (All) | Exactly one physical line in source CSV / Excel / SQLite | `(_store_id, _source_file, _source_row_num)` | None | Source natural keys (unvalidated) |
| **Silver** | `slv_sales_order_items` | One purchased product item within an order | `(store_id, order_id, line_index)` | `order_id -> slv_sales_orders`, `product_id -> slv_products` | `(order_id, product_name)` |
| **Silver** | `slv_sales_orders` | One distinct sales order transaction | `(store_id, order_id)` | `customer_id -> slv_customers` | `order_id` |
| **Silver** | `slv_inventory_balance` | Snapshot stock quantity for one product | `(store_id, product_id, as_of_date)` | `product_id -> slv_products` | `(store_id, barcode)` |
| **Silver** | `slv_purchase_items` | One purchased product line in a procurement batch | `(store_id, purchase_id, line_index)` | `supplier_id -> slv_suppliers` | `purchase_id` |
| **Silver** | `slv_customers` | One registered customer entity | `(store_id, customer_id)` | None | `(store_id, normalized_customer_name)` |
| **Silver** | `slv_repair_tickets` (`dev_012`) | One vehicle service ticket (`lượt xe / phiếu`) | `(store_id, ticket_id)` | `technician_id -> slv_technicians` | `(license_plate, service_date, ticket_id)` |
| **Silver** | `slv_phone_installments` (`dev_014`) | One installment payment schedule / record | `(store_id, installment_id)` | `order_id -> slv_sales_orders` | `installment_id` |
| **Gold** | `v_gold_sales_order_items` | One valid, non-cancelled sale line item | `(store_id, order_id, line_index)` | `order_id`, `product_name` | Line revenue = `quantity * unit_price` |
| **Gold** | `v_gold_sales_orders` | One valid, completed order header | `(store_id, order_id)` | `customer_name` | Order revenue = `SUM(line_amounts)` |
| **Gold** | `v_gold_inventory_balance` | Standardized stock in base units | `(store_id, product_name)` | `product_name` | `base_unit_quantity` |
| **Gold** | `v_gold_repair_tickets` | One vehicle repair visit | `(store_id, ticket_id)` | `license_plate`, `technician_name` | Service task breakdown |

---

## 3. Store-Specific Grain Anomalies & Key Resolutions

### A. Store `dev_009` (Mixed Grain in Single Raw CSV)
- **Raw Physical Grain:** 23,338 rows.
  - 22,798 rows are individual customer orders.
  - 540 rows are **Daily Reconciliation Summaries** (`Mã hóa đơn = null`, `Đối tác = 'Tổng ngày dd/mm'`).
- **Resolution in Silver & Gold:**
  - **Quarantine / Segregation:** The 540 summary rows are partitioned into `slv_dev_009_daily_reconciliations` (Grain: One business day summary, PK: `reconciliation_date`).
  - **Order Entity:** The remaining rows form `slv_dev_009_orders` (Grain: One order, PK: `order_id`).

### B. Store `dev_004` (Sổ Bán Hàng — Handwritten Multi-Line Order Grain)
- **Raw Physical Grain:** Single Excel worksheet with multi-line orders.
  - Row 1: `(Khách hàng: 'lẻ', Giờ: '06:09:24', Ma don: 'ORD000001', Hàng bán: 'Bóng LED', Amount: '90k', Tổng phiếu: 6367500)`
  - Row 2: `(Khách hàng: 'lẻ', Giờ: '06:09:24', Ma don: null, Hàng bán: 'Gạch thẻ', Amount: '7500', Tổng phiếu: null)`
  - Row 3: `(Khách hàng: 'lẻ', Giờ: '06:09:24', Ma don: null, Hàng bán: 'Sơn Maxilite', Amount: '750000', Tổng phiếu: null)`
- **Resolution in Silver & Gold:**
  - Scoped order-boundary ffill associates Row 2 and Row 3 with `order_id = 'ORD000001'`, generating synthetic `line_index = 2` and `line_index = 3`.
  - Silver Line Items PK: `('dev_004', 'ORD000001', 1)`, `('dev_004', 'ORD000001', 2)`, `('dev_004', 'ORD000001', 3)`.
  - Silver Order Header PK: `('dev_004', 'ORD000001')` with `total_amount = 6,367,500`.

### C. Store `dev_012` (Sổ Sửa Xe — Vehicle Service Ticket Grain)
- **Raw Physical Grain:** One line per vehicle service ticket (`lượt xe`).
- **Key Definitions:**
  - Natural PK: `(Tháng, Ngày, Biển số xe, Thợ làm)`.
  - Synthetic PK: `ticket_id = 'TKT_' || UPPER(REPLACE(biển_số, ' ', '')) || '_' || order_date || '_' || row_num`.
  - Grain Semantics: A vehicle visiting twice on different dates constitutes 2 tickets; warranty tickets (`phiếu bảo hành`) count as service visits for technician workload, but count as 0 in revenue and paid visits (Rulebook §6).

### D. Store `dev_014` (Phone Store — Multi-Stream Financial Grain)
- **Raw Physical Grain:** Distributed across 3 notebooks: `SoBanHang.xlsx`, `SoNo.xlsx`, `ThuMayCu.xlsx`.
- **Grain Disambiguation:**
  - `SoBanHang`: One device sale (Grain: Device Sold, PK: `order_id` or `imei`).
  - `ThuMayCu`: One used device acquired from a customer (Grain: Trade-in Acquisition, PK: `trade_in_id`). Trade-in value is an acquisition cost, not a revenue deduction (Rulebook §6).
  - `SoNo`: Installment repayment ledger (Grain: Scheduled Payment, PK: `schedule_id`).

### E. Store `dev_003` (Multi-Source Retail — Shift Log vs Sales Order Grain)
- **Raw Physical Grain:**
  - `BanHang_TongHop_2025/2026.xlsx`: Order line items (Grain: Line Item).
  - `BaoCaoCa.xlsx`: Register closing per cashier shift (Grain: Cash Shift, PK: `(shift_date, shift_number, cashier_id)`).
- **Rulebook §1 Precedence:** Doanh thu and order counts are derived **exclusively from `BanHang_TongHop`**, never from `BaoCaoCa`.

---

## 4. Key Integrity & Referential Rules

1. **Rulebook §3 Walk-in Customer Key Policy:**
   - Walk-in customers (`'khách lẻ'`) do not possess a customer key (`customer_id = NULL`).
   - They are excluded from customer counts, customer rankings, and customer loyalty queries.
2. **Rulebook §3 Unaccented Name Disambiguation:**
   - Two customer names differing only in case or accents (`'Nguyen Van A'` vs `'nguyễn văn a'`) resolve to the **same customer key**.
   - Names differing by numbers or characters are distinct customer keys.
