# DATAMATE V2.6-A — DEV_014 REVENUE SEMANTICS ANALYSIS

**Phase:** Independent Post-Execution Technical Audit  
**Scope:** Store `dev_014` (Phone Sales, Trade-in & Installments)  
**Standard:** Strict Rulebook & Source Grain Cross-Examination  
**Audit Target:** All 11 Questions Promoted in V2.6

---

## 1. Executive Context & Objectives

Store `dev_014` presents a hybrid retail business model comprising:
1. **New & Second-Hand Phone Sales** (`SoBanHang.xlsx`).
2. **Phone Trade-In / Buy-Back Operations** (`ThuMayCu.xlsx`).
3. **Installment Financing / Receivable Recovery** (`SoNo.xlsx` sheet `Trả góp`).
4. **Post-Sale Warranty & Repair Service** (`SoNo.xlsx` sheet `Bảo hành`).

This technical audit investigates the exact semantic definitions of **Revenue**, **Cash Collected (`Khách trả`)**, **Trade-In Deductions (`Thu máy cũ`)**, and **Discounts (`Bớt`)** to guarantee complete compliance with the Official Rulebook and store README.

---

## 2. Rulebook vs Local Store Governance Mapping

| Dimension | Official Rulebook Standard (public_test/rulebook.md) | Store Local Governance (dev_014/README.md) | Harmonized Audit Rule |
| :--- | :--- | :--- | :--- |
| **Sales Revenue Definition** | Section 1, Row 15: `Doanh thu một đơn = tổng thành tiền các dòng hàng (đã trừ giảm giá từng dòng). Không trừ giảm giá trên cả đơn, không cộng VAT.` | Sổ bán hàng: Cột `Thành tiền` = Giá dòng hàng. Cột `Bớt` = Giảm giá cả đơn. Cột `Thu máy cũ` = Khấu trừ máy cũ. | General revenue = $\sum \text{Thành tiền}$. Specific customer payable queries = $\sum \text{Khách trả}$. |
| **Revenue vs Cash Collected** | Section 1, Row 11: `Bán được bao nhiêu tiền, thu về bao nhiêu tiền là doanh thu theo mục này, không phải tiền khách đã trả.` | Cột `Khách trả` là số tiền khách trả cho cả đơn, đã trừ bớt và đã trừ tiền thu máy cũ. | **Strict Prohibition:** Do NOT substitute `Khách trả` for generic revenue questions. Any generic "doanh thu" query MUST remain `abstain` or use `Thành tiền`. |
| **Return Handling** | Section 1, Row 10: `Đơn có trả hàng, kể cả chỉ trả một phần, là đơn trả hàng: bỏ cả đơn.` | `Đơn khách trả lại: Ghi chú của đơn ghi khách trả lại.` | Any order with `Ghi chú` containing `khách trả lại` MUST be excluded from standard order/sales metrics. |
| **Trade-In Accounting** | Section 5 (Kho/Nhập hàng): Thu mua máy cũ là giao dịch nhập hàng / mua vào từ khách. | Sổ `ThuMayCu.xlsx`: `Giá thu` trừ vào tiền đơn có `Trừ vào (STT sổ bán)` ở sổ bán; `Khách trả` ở sổ bán đã trừ khoản này. | Trade-in value is an asset acquisition / payment deduction, **never** a negative revenue deduction from total gross sales. |
| **Installment Collections** | Section 4, Row 67: `Trả nợ / thu nợ: các khoản trả sau ngày mua... Tiền trả cùng ngày mua là trả lúc mua.` | Sổ góp: `Đơn trả góp vẫn ghi đủ giá ở sổ bán`. `Sổ góp` theo dõi các kỳ góp. | Monthly installments collected from customers are debt collections, **never** new revenue. |
| **Warranty Intakes** | Section 3, Row 55: Phiếu bảo hành tính vào ngày làm việc của thợ. | Sổ bảo hành: `Bảo hành không thu tiền, không phải đơn bán`. | Warranty events are operational service volume counts, completely segregated from sales revenue. |

---

## 3. Detailed Audit of the 11 Promoted Questions

### Group 1: Trade-In Valuation Queries (3 Questions)
- `q_0b854610073b`: *"9/2025 cộng các khoản tiền thu máy cũ trừ vào đơn, hết nhiêu tiền z?"*
  - **Metric Type:** Trade-In Value credited against orders.
  - **Source:** `ThuMayCu.xlsx` (September 2025).
  - **Audit Finding:** All 18 intake records in Sep 2025 have order linkage (`Trừ vào (STT sổ bán)`). None of the linked orders were returned orders.
  - **Submitted Answer:** `36300000`
  - **Verdict:** `VERIFIED_CORRECT`

- `q_1019063a351e`: *"Tổng tiền thu máy cũ của khách 02/2026?"*
  - **Metric Type:** Total Trade-In Buy-Back Amount.
  - **Source:** `ThuMayCu.xlsx` (February 2026).
  - **Audit Finding:** 19 transactions, exact sum = 54,100,000 VND.
  - **Submitted Answer:** `54100000`
  - **Verdict:** `VERIFIED_CORRECT`

- `q_86a32a09633a`: *"8-2025 cộng tiền thu máy cũ của khách được bnhiu?"*
  - **Metric Type:** Total Trade-In Buy-Back Amount.
  - **Source:** `ThuMayCu.xlsx` (August 2025).
  - **Audit Finding:** 33 transactions, exact sum = 117,000,000 VND.
  - **Submitted Answer:** `117000000`
  - **Verdict:** `VERIFIED_CORRECT`

### Group 2: Product Quantity & Volume Queries (4 Questions)
- `q_32b653051a42`: *"Máy cũ 8/25 bán đc mấy chiếc vậy?"*
  - **Metric Type:** Product Quantity (Used phones).
  - **Audit Finding:** 60 line items in `T8-2025` classified as `máy cũ` in `Ghi tắt`. Zero returned orders in `T8-2025`.
  - **Submitted Answer:** `60`
  - **Verdict:** `VERIFIED_CORRECT`

- `q_3fb7bbc8ec8a`: *"Th8/2025 bán được bao nhiêu máy không tính phụ kiện?"*
  - **Metric Type:** Product Quantity (Total phones = New + Used).
  - **Audit Finding:** 129 new phones + 60 used phones = 189 phones. Zero returns in `T8-2025`.
  - **Submitted Answer:** `189`
  - **Verdict:** `VERIFIED_CORRECT`

- `q_b6abccb6b3cb`: *"Th1/2026 Ốp lưng silicon iPhone bán roa tổng cộng bnhiu cái?"*
  - **Metric Type:** Specific Accessory Quantity.
  - **Audit Finding:** 20 rows (1 row SL=2, 19 rows SL=1) = 21 units. Zero returns on this SKU.
  - **Submitted Answer:** `21`
  - **Verdict:** `VERIFIED_CORRECT`

- `q_e4fc0d18d409`: *"1-2026 bán được bao nhiêu chiếc Xiaomi Redmi Note 14?"*
  - **Metric Type:** Specific Phone Model Quantity.
  - **Audit Finding:** 4 rows, each SL=1 = 4 units. Zero returns on this SKU.
  - **Submitted Answer:** `4`
  - **Verdict:** `VERIFIED_CORRECT`

### Group 3: Warranty Service Intake Volume (2 Questions)
- `q_5a9e0b8dce13`: *"Quý 1/2026 tiệm nhận bảo hành bnhiu lượt máy hả?"* -> 47 intakes. `VERIFIED_CORRECT`.
- `q_a883b37bc197`: *"Quý 4/2025 có mấy lượt khách đem máy tới bảo hành z?"* -> 31 intakes. `VERIFIED_CORRECT`.

---

### Group 4: Financial Payable Queries (`Khách trả`) (2 Questions)

#### A. Question `q_78b9ca050ca1`
- **Text:** *"Th này khách phải trả tiệm tổng cộng bnhiu, xau khi trừ tiền bớt và tiền thu máy cũ?"*
- **As of date:** `2026-09-30` (Current month = September 2026 / `T9-2026`).
- **Semantic Analysis:**
  The question explicitly requests the exact net amount payable by customers after deducting discount (`Bớt`) and trade-in allowance (`Thu máy cũ`).
  According to Rulebook Row 1: *"Câu hỏi nói khác thì làm theo câu hỏi"* (When the question explicitly specifies the formula, follow the question).
  In sheet `T9-2026`, there are **0 returned orders** (`Ghi chú` contains "khách trả lại" = 0).
  Sum across all 422 orders: **1,564,225,000 VND**.
  Sum across non-returned orders: **1,564,225,000 VND**.
  Since both interpretations yield identical results, there is zero ambiguity.
- **Submitted Answer:** `1564225000`
- **Verdict:** **`VERIFIED_CORRECT`**

#### B. Question `q_763243ad81fd`
- **Text:** *"thang 12/25 cac don ban ra tru tien bot va tien may cu thu lai thi khach phai tra tong cong bao nhieu"*
- **Target Period:** December 2025 (`T12-2025`).
- **Semantic Analysis & Critical Divergence:**
  Like `q_78b9ca050ca1`, the question explicitly asks for the total customer payable net of discount and trade-in deduction.
  However, in `T12-2025`, there is **1 returned order**:
  - `STT 2455`: `Khách trả = 13,190,000 VND`, `Ghi chú = 'khách trả lại'`.
  
  **Two competing interpretations arise:**
  1. **Interpretation A (Literal Ledger Sum):** The user asks for the sum of `Khách trả` across all sales orders recorded in the December ledger:
     $$\text{Total} = \mathbf{1,560,818,000 \text{ VND}} \quad (\text{Submitted Answer in V2.6})$$
  2. **Interpretation B (Rulebook Return Exclusion):** Rulebook Section 1 (Row 10) mandates that orders with return status must be dropped completely (*"bỏ cả đơn"*):
     $$\text{Total} = 1,560,818,000 - 13,190,000 = \mathbf{1,547,628,000 \text{ VND}}$$
  
- **Audit Conclusion:**
  Because the question specifies "cac don ban ra" without explicitly clarifying whether post-sale returned orders should be excluded from cash payable calculations, this creates an inherent semantic tension between the explicit formula prompt and Rulebook Section 1 return exclusion.
- **Submitted Answer:** `1560818000`
- **Verdict:** **`NEEDS_RULEBOOK_CLARIFICATION`**
