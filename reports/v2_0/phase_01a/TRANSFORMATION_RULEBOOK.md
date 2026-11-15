# DATAMATE V2.0 — PHASE 1A: TRANSFORMATION RULEBOOK & SPECIAL CASE DESIGN

**Project:** DataMate — Zalo AI Challenge 2026  
**Track:** SLM — Small Language Model (≤15B parameters)  
**Milestone:** V2.0 Canonical Architecture & Source Mapping (Phase 1A)  
**Status:** DESIGN ONLY — PENDING ARCHITECTURE APPROVAL  
**Date:** 2026-11-02  

---

## 1. Specification Framework for Controlled Transformations

To guarantee reproducibility and zero data loss, every Silver transformation adheres to an 8-point formal contract:
1. **Input Source & Column:** Fully qualified raw table and column.
2. **Transformation Rule:** Deterministic algorithm / regex / SQL logic.
3. **Preconditions:** Criteria that must be satisfied before execution.
4. **Invalid / Ambiguous Behavior:** Fallback logic when values violate expected formats.
5. **Output Type:** Target canonical physical type.
6. **Rejected / Quarantined Behavior:** Routing rule if unparseable.
7. **Reconciliation Method:** Proof metric comparing Bronze input to Silver output.
8. **Source Lineage:** Retention of raw audit columns (`_source_file`, `_source_row_num`).

---

## 2. Standard Universal Transformation Rules (TR-01 to TR-06)

### TR-01: Temporal Normalization (Date & Datetime)
- **Input:** Any column matching temporal keywords (`Ngay`, `ThoiGian`, `Date`, `Time`).
- **Rule:**
  - If ISO string `YYYY-MM-DD...`: extract substring `(1, 10)`.
  - If Vietnamese slash `DD/MM/YYYY`: reformat to `YYYY-MM-DD`.
  - If Excel Serial Integer `N` (e.g. `45678`): calculate `DATE('1899-12-30', '+' || N || ' days')`.
- **Preconditions:** Value is not null/empty.
- **Invalid Behavior:** Route to `quarantine_records` with error code `ERR_DATE_MALFORMED`.
- **Output Type:** `DATE` (ISO 8601 string `YYYY-MM-DD`).
- **Reconciliation:** `COUNT(silver_rows WHERE order_date IS NOT NULL)` == `COUNT(bronze_rows WHERE raw_date IS NOT NULL - quarantined_count)`.

### TR-02: Currency & Shorthand Multiplier Parsing
- **Input:** Revenue, price, debt, and amount columns (`TongTien`, `ThanhTien`, `Amount`, `GiaTriHang`, `DonGia`).
- **Rule:**
  - Strip non-printable characters, spaces, and currency symbols (`'đ'`, `'VND'`).
  - Replace thousand separator dots (`15.000.000` -> `15000000`).
  - Suffix `'k'` or `'K'`: multiply numeric stem by `1,000` (e.g. `'90k'` -> `90000`).
  - Suffix `'tr'` or `'m'`: multiply numeric stem by `1,000,000` (e.g. `'1.5tr'` -> `1500000`).
  - Parentheses `(N)`: treat as negative `-N`.
- **Preconditions:** String contains at least one numeric character.
- **Invalid Behavior:** Set to `NULL` if blank; if alphanumeric unparseable, quarantine with `ERR_CURRENCY_NAN`.
- **Output Type:** `INTEGER` (VND amounts in whole dong).
- **Reconciliation:** Sum check on clean subsets matching historical verified queries.

### TR-03: Order Status Normalization
- **Input:** Columns representing status (`TrangThai`, `Trạng thái đơn`, `TrangThaiXuLy`).
- **Rule:**
  - Trim, lowercase, strip Vietnamese accents.
  - Map `'da hoan thanh'`, `'hoan thanh'`, `'thanh cong'`, `'xong'`, `'giao thanh cong'` -> `'hoan_thanh'`.
  - Map `'da huy'`, `'huy'`, `'huy don'`, `'khach huy'` -> `'huy'`.
  - Map `'tra hang'`, `'doi tra'`, `'tra don'` -> `'tra_hang'`.
  - Map `'dang giao'`, `'dang van chuyen'`, `'cho giao'` -> `'dang_giao'`.
  - If null/blank: check Rulebook §9: *'Sổ không có cột trạng thái: trạng thái đơn ghi ở cột Ghi chú. Ghi chú không nhắc trạng thái là đơn hoàn thành'* -> default to `'hoan_thanh'`.
- **Output Type:** `TEXT` enum (`'hoan_thanh'`, `'huy'`, `'tra_hang'`, `'dang_giao'`).

### TR-04: Customer Identity & Walk-in Disambiguation
- **Input:** `KhachHang`, `DoiTac`, `TenKhach`.
- **Rule:**
  - Trim and apply Unicode NFC.
  - If lowercased value in `['le', 'khach le', 'khach vang lai', '']` or NULL: set `is_walkin = 1`, `customer_id = NULL`.
  - If shop has customer ID: use `customer_id`.
  - If shop has only customer names: derive synthetic `customer_id = 'CUST_' || store_id || '_' || MD5(LOWER(UNACCENT(name)))`.
- **Output Type:** `TEXT`.

### TR-05: Deduplication per Rulebook §9
- **Input:** Order line item tables.
- **Rule:**
  - *'Hai dòng của cùng một đơn giống nhau ở mọi ô: lỗi xuất file, tính một lần. Hai dòng giống nhau của hai đơn khác nhau là hai lần bán, tính cả hai.'*
  - Partition by `(order_id, all_line_item_columns)`: assign `row_number()`.
  - Where `row_number > 1`: flag `is_duplicate_export_line = 1`.
- **Output:** Flag column `is_duplicate_export_line (INTEGER 0/1)`.

### TR-06: Header Banner Stripping
- **Input:** Raw Excel sheets (`dev_001`, `biz_105`, `biz_112`).
- **Rule:** Dynamic scanning using `HEADER_KEYWORDS` (from `src/loaders/raw_loader.py`) to find the header row index `H`; rows `< H` are stored in Bronze metadata and excluded from Silver.

---

## 3. Explicit Design for Required Special Cases

### Case 1: `dev_009` Daily Summary Records (`Tổng ngày`)
- **Vulnerability:** Forward-fill in prior pipelines assigned order IDs to 520 summary rows, inflating revenue by ~9.93B VND.
- **Design Specification:**
  1. **Pre-Filter Trigger:** Any row where `LOWER(TRIM([Đối tác])) LIKE 'tổng ngày%'` or `TRIM([Mã hóa đơn]) == ''`.
  2. **Silver Routing:**
     - Matching rows routed to `slv_dev_009_daily_reconciliation`.
     - Non-matching rows routed to `slv_dev_009_orders`.
  3. **Verification Constraint:** Exactly 540 rows must be routed to reconciliation; exactly 22,798 raw rows must remain in orders.
  4. **Deduplication:** Apply TR-05 on the order table (removes 308 export duplicates -> exactly 22,490 transactions).
  5. **Regression Verification:** All 11 revenue dates must match the ground truth verified in Phase 0 (e.g. 2026-04-19 = 15,375,000 VND).

### Case 2: `dev_004` Multi-Line Orders with Blank Continuation & `'90k'` Shorthand
- **Vulnerability:** Unordered or global forward-fill corrupts boundaries; unparsed `'90k'` crashes SQL integer cast.
- **Design Specification:**
  1. **Order Boundary Marker:** A new order begins **only** when `[Ma don]` is not null (e.g. `'ORD000001'`).
  2. **Scoped Forward-Fill:** Within an order boundary, forward-fill `[Ma don]`, `[Thời gian]`, `[Giờ]`, `[Khách hàng (tên)]`, `[Trạng thái xử lý]`.
  3. **Boundary Termination:** If `[Hàng bán]` is null, or if bottom summary marker encountered, forward-fill terminates.
  4. **Currency Translation:** Apply TR-02 to `[Amount]` (`'90k'` -> `90000`).
  5. **Line Item Index:** Generate `line_index` incrementing per line within each `order_id`.
  6. **Reconciliation:** Sum of line item `Amount` must equal `[Tổng phiếu]` on the header row.

### Case 3: `dev_002` & `dev_005` Monthly Partitions & Unit Conversion
- **Vulnerability:** Data split across 17–24 monthly Excel workbooks; medicines sold in pills, blisters, boxes.
- **Design Specification:**
  1. **Partition Unification:**
     - Bronze loads each monthly file (`BanHang_T1_2025.xlsx` to `BanHang_T5_2026.xlsx`).
     - Silver executes an automated `UNION ALL` creating `slv_dev_002_orders_all` and `slv_dev_005_orders_all`.
  2. **Unit Conversion Pipeline (`DanhSachQuyDoi`):**
     - Load `DanhSachQuyDoi.xlsx` into `slv_dev_002_unit_conversions`.
     - Join condition: `ON order_items.product_id = conversions.product_id AND order_items.unit = conversions.sub_unit`.
     - Standardized quantity: `quantity_base = quantity * conversion_factor`.
     - Standardized price: `price_base = unit_price / conversion_factor`.
  3. **Reconciliation:** If conversion factor missing, flag `ERR_MISSING_UNIT_CONVERSION` and quarantine for manual review.

### Case 4: `dev_012` Repair-Shop Service Records (Sổ Sửa Xe)
- **Vulnerability:** Vehicle repair terminology (`Làm gì`), warranty visits vs paid visits.
- **Design Specification:**
  1. **Entity Separation:**
     - Each line in `SoSuaXe.xlsx` maps to a service ticket `slv_dev_012_repair_tickets`.
     - Warranty classification: If `[Tiền]` is null or 0, or `[Ghi chú]` contains `'bảo hành'`, set `is_warranty = 1`.
  2. **Service Task Parser (`Làm gì`):**
     - Task keyword classifier:
       - `'nhớt'` (trơn, không có láp) -> `service_type = 'engine_oil'`.
       - `'nhớt láp'` -> `service_type = 'gear_oil'`.
       - `'ruột'` (trơn, không có vá) -> `service_type = 'tube_replacement'`.
       - `'vá ruột'` / `'vá'` -> `service_type = 'tube_patch'`.
       - `'sửa điện'` (loại trừ thay bóng, ắc quy) -> `service_type = 'electrical_repair'`.
  3. **Gold Rulebook §6 Enforcement:**
     - Paid visits (`phiếu có thu tiền`): `is_warranty = 0 AND amount > 0`.
     - Average ticket spend: `SUM(amount) / COUNT(tickets WHERE is_warranty = 0)`.
     - Loyal customer: Vehicles (`Biển số`) with `>= 2` paid visits.

### Case 5: `dev_014` Trade-in (`Thu máy cũ`) & Installment Transactions (`Trả góp`)
- **Vulnerability:** Deducting trade-ins from revenue, or counting installments as new revenue.
- **Design Specification:**
  1. **Revenue Insulation:**
     - Sales orders in `SoBanHang.xlsx` record full device selling price (`gia_ban`).
     - Trade-in records from `ThuMayCu.xlsx` are stored in `slv_dev_014_trade_ins` as a separate acquisition stream.
     - **Constraint:** Trade-in value is NEVER subtracted from `v_gold_sales_orders.gross_revenue`.
  2. **Installment & Debt Stream (`SoNo.xlsx`):**
     - Installment purchases are flagged `payment_type = 'tra_gop'`.
     - Repayment logs are classified as debt collections (`thu_no`), not sales revenue.
     - Overdue flag: `due_date < as_of_date AND remaining_debt > 0`.

### Case 6: `biz_122` Pharmacy Unit Conversion (Train Domain Benchmark)
- **Vulnerability:** Complex multi-tier unit conversions (thùng -> hộp -> vỉ -> viên).
- **Design Specification:**
  1. Mirror the unit conversion pipeline established for `dev_005`.
  2. Maintain `conversion_level` hierarchy in `slv_biz_122_unit_conversions`.
  3. Provide gold view `v_gold_biz_122_inventory_base` computing stock strictly in fundamental base units.
