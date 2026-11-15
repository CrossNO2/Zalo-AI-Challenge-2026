# DATAMATE V2.0 — PHASE 1A: BUSINESS VIEW SPECIFICATIONS (GOLD LAYER)

**Project:** DataMate — Zalo AI Challenge 2026  
**Track:** SLM — Small Language Model (≤15B parameters)  
**Milestone:** V2.0 Canonical Architecture & Source Mapping (Phase 1A)  
**Status:** DESIGN ONLY — PENDING ARCHITECTURE APPROVAL  
**Date:** 2026-11-02  

---

## 1. Portfolio of Analytical Business Views

The Gold layer presents clean, standardized analytical views optimized for SQL query generation by our Small Language Model (SLM). Each view encapsulates official Rulebook business logic, preventing the model from having to generate complex filtering logic on the fly.

---

## 2. Core Business View Specifications

### View 1: `v_gold_sales_order_items`
- **Business Description:** Line-item level sales records. Primary view for product rankings, category revenue, and item quantity metrics.
- **Grain:** Exactly one line item per customer order.
- **Primary / Business Key:** `(store_id, order_id, line_index)`
- **Measures:**
  - `quantity`: Number of units sold (in item transaction unit).
  - `quantity_base`: Standardized quantity in base unit (using `DanhSachQuyDoi` where applicable).
  - `unit_price`: Selling price per unit before line discount.
  - `line_amount`: Net line total (`quantity * unit_price - line_discount`).
- **Dimensions:**
  - `store_id`: Store code (`dev_001`–`dev_014`).
  - `order_id`: Invoice identifier.
  - `product_name`: Cleaned product name.
  - `product_id`: Product master code.
  - `category`: Product group / category.
  - `order_date`: Date the order was placed (`YYYY-MM-DD`).
  - `customer_name`: Name of customer.
- **Business Filters (Default Enforced):**
  - `is_summary_row = 0` (Excludes reconciliation rows).
  - `is_duplicate_line = 0` (Excludes duplicate lines per Rulebook §9).
  - `order_status NOT IN ('huy', 'tra_hang')` (Excludes cancelled and returned orders per Rulebook §1).
- **Time Semantics:** Strictly based on `order_date` (`ngày đặt`), not delivery or payment date (Rulebook §1).
- **Source Mapping:** Derived from Silver order detail tables (`slv_*_order_items`, `slv_dev_009_orders`).
- **Known Limitations:** In flat order-header-only shops (`dev_009`, `biz_110`), this view mirrors the order header with `line_index = 1`.

---

### View 2: `v_gold_sales_orders`
- **Business Description:** Order header transaction records. Primary view for order counts, average order value (AOV), daily sales totals, and hourly peak analysis.
- **Grain:** Exactly one order transaction.
- **Primary / Business Key:** `(store_id, order_id)`
- **Measures:**
  - `gross_revenue`: Total order sales revenue (`SUM(line_amount)`).
  - `item_count`: Distinct number of product lines in the order.
  - `total_quantity`: Total quantity of goods sold in the order.
- **Dimensions:**
  - `store_id`: Store code.
  - `order_id`: Invoice code.
  - `order_date`: Order placement date (`YYYY-MM-DD`).
  - `order_time`: Time of order creation (`HH:MM:SS`).
  - `order_hour`: Starting hour of order creation (0–23).
  - `customer_id`: Standardized customer ID (`NULL` for walk-in).
  - `customer_name`: Raw customer name.
  - `customer_group`: Customer tier/group (`'sỉ'`, `'lẻ'`, etc.).
  - `payment_method`: Payment mode recorded on order (`'tien_mat'`, `'chuyen_khoan'`, `'cod'`, `'tra_gop'`).
  - `order_status`: Current status (`'hoan_thanh'`, `'huy'`, `'tra_hang'`, `'dang_giao'`).
- **Business Filters:**
  - When querying revenue or order counts: `order_status NOT IN ('huy', 'tra_hang')`.
  - When querying cancellation rates: Includes all order statuses (Rulebook §1).
- **Time Semantics:** Filtered on `order_date`. Peak hour determined by `order_hour`.
- **Known Limitations:** Shift cash balance (`BaoCaoCa`) is segregated and must not be queried here.

---

### View 3: `v_gold_inventory_balance`
- **Business Description:** Product stock snapshots, stock valuation, and stockout identification.
- **Grain:** Exactly one product stock balance.
- **Primary / Business Key:** `(store_id, product_id)`
- **Measures:**
  - `current_stock`: Stock quantity in transaction unit.
  - `current_stock_base`: Stock quantity in fundamental base unit.
  - `cost_price`: Standardized unit cost price from catalog.
  - `inventory_value`: `current_stock_base * cost_price` (Rulebook §5).
- **Dimensions:**
  - `store_id`, `product_id`, `product_name`, `base_unit`.
  - `is_out_of_stock`: Boolean flag (`current_stock_base <= 0`).
- **Business Filters:**
  - Excludes kitchen-prepared / on-demand food items (Rulebook §5).
- **Source Mapping:** Derived from `TonKho`, `BaoCaoTonKho`, and `DanhSachSanPham`.

---

### View 4: `v_gold_purchase_items`
- **Business Description:** Inbound inventory procurement batches. Primary view for purchase spending and supplier rankings.
- **Grain:** One line item per purchase order.
- **Primary / Business Key:** `(store_id, purchase_id, line_index)`
- **Measures:**
  - `purchase_amount`: Total purchase cost (`quantity * purchase_price`).
  - `quantity_received`: Units delivered.
- **Dimensions:**
  - `purchase_id`, `purchase_date`, `supplier_id`, `supplier_name`, `product_name`.
- **Business Filters:**
  - `purchase_status != 'huy'` (Excludes cancelled purchase orders per Rulebook §5).
  - Includes opening inventory import records (`phiếu nhập đầu kỳ`) per Rulebook §5.

---

### View 5: `v_gold_customers`
- **Business Description:** Registered customer master, customer rankings, and debt balance.
- **Grain:** Exactly one unique registered customer.
- **Primary / Business Key:** `(store_id, customer_id)`
- **Measures:**
  - `lifetime_revenue`: Sum of completed order revenue.
  - `completed_order_count`: Total valid orders placed.
  - `active_shopping_days`: Number of distinct calendar dates with at least 1 completed order (Rulebook §3).
  - `outstanding_debt`: Total outstanding debt balance as of current date.
- **Dimensions:**
  - `customer_id`, `customer_name`, `phone_number`, `registration_date`.
- **Business Filters:**
  - Strictly excludes walk-in customers (`'khách lẻ'`) per Rulebook §3.
- **Known Limitations:** In stores without customer IDs, customers are resolved by unaccented name matching.

---

## 3. Specialized Domain Views

### View 6: `v_gold_repair_tickets` (`dev_012` Motorcycle Repair)
- **Business Description:** Specialized view for motorcycle repair service tickets, technician performance, and vehicle history.
- **Grain:** Exactly one vehicle service visit (`lượt xe / phiếu`).
- **Primary / Business Key:** `(store_id, ticket_id)`
- **Measures:**
  - `service_fee`: Total service amount collected (`0` for warranty).
- **Dimensions:**
  - `ticket_id`, `service_date`, `license_plate` (`biển số`), `technician_name` (`thợ làm`).
  - `service_task_raw`: Original text in `Làm gì`.
  - `is_engine_oil`: Boolean (`1` if task involves engine oil).
  - `is_tube_replacement`: Boolean (`1` if task involves new tube).
  - `is_warranty`: Boolean (`1` if warranty visit).
- **Business Filters (Rulebook §6):**
  - Average ticket spend: `is_warranty = 0 AND service_fee > 0`.
  - Technician workload: Includes both warranty and paid tickets.
  - Loyal customer: `COUNT(ticket_id WHERE is_warranty = 0) >= 2`.

---

### View 7: `v_gold_phone_transactions` (`dev_014` Phone Store)
- **Business Description:** Specialized view for phone sales, installments, and trade-in acquisitions.
- **Grain:** One transaction record (Sale, Trade-in, or Installment).
- **Measures:**
  - `device_price`: Official sale price of device.
  - `trade_in_value`: Allowance credited for customer trade-in (Acquisition cost, not revenue deduction).
  - `customer_payable`: Amount customer must pay (`device_price - discount - trade_in_value`).
  - `remaining_debt`: Unpaid balance on installment.
- **Dimensions:**
  - `device_model`: Model name extracted prior to storage capacity (e.g. `'iPhone 13'` from `'iPhone 13 128GB'`).
  - `brand`: Manufacturer name (`'Apple'` for iPhone).
  - `is_installment`: Boolean (`1` if paid via installments).
  - `is_overdue`: Boolean (`1` if installment due date < as_of_date and unpaid).

---

### View 8: `v_gold_cash_shift_logs` (`dev_003` Cash Register Logs)
- **Business Description:** Cash drawer reconciliation logs per register shift.
- **Grain:** Exactly one register shift closing.
- **Measures:**
  - `cash_collected`: Actual cash collected in register.
- **Dimensions:**
  - `shift_date`, `shift_id`, `cashier_name`.
- **Rulebook Constraint:** Excluded from sales revenue and order counts.
