# DATAMATE V4.0 — TASK 4: DEV_006 REVENUE & ORDER SEMANTICS AUDIT

**Audit Date:** 2026-11-03 12:13:09  
**Target Store:** `dev_006` (Pharmacy SQLite Store)  
**Primary Database:** `data/public_test/data/dev_006/pos.sqlite`  
**Primary Table:** `don_hang`

---

## 1. Schema & Semantic Analysis of `dev_006`

- **Database Structure:** `pos.sqlite` contains relational tables: `don_hang` (order headers), `chi_tiet_don_hang` (line items), `khach_hang` (customers), `nhan_vien` (staff).
- **Settlement Field:** `TongThanhToan` in `don_hang` represents the verified final settlement revenue.
- **Cancellation Filter:** Orders with `TinhTrang = 'cancelled'` must strictly be excluded.

---

## 2. Audit of All 7 Answers Generated for `dev_006`

All 7 public questions answered for `dev_006` were subjected to line-by-line semantic reconciliation against raw SQLite data:

| Question ID | Question Text | Predicted Type | Predicted Answer | Intended Type | Intended Semantics | Audit Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `q_0641a621b596` | Kể giúp dthu 3 tháng liền từ T4/2025 tới T6/2025... | `number` | 237,299,900 | `list` | Sequential 3 months array `[237M, 248M, 252M]` | **INCORRECT** |
| `q_113d86c3eb6a` | Dthu th8/2025 hơn hay kém tháng trước mấy %? | `number` | 256,004,700 | `percent` | MoM percentage growth | **INCORRECT** |
| `q_35c586d5d831` | Th9/2025 khách nhóm sỉ trung bình mỗi đơn bao nhiêu... | `number` | 118,731 | `number` | AOV filtered to wholesale customer group | **INCORRECT** |
| `q_3b70619cf8cc` | ...nv Từ Hùng Hằng bán trog th4/2025 jùm mik nha | `number` | 237,299,900 | `number` | Sales revenue of staff Từ Hùng Hằng | **INCORRECT** |
| `q_cfa36137a14a` | Th4 dthu khách nhóm thân thiết chiếm mấy phần trăm... | `number` | 269,395,700 | `percent` | Loyalty group revenue share (%) | **INCORRECT** |
| `q_d41b61e31b85` | Tháng 6/25, tháng 7/25 hay tháng 8/25, tháng nào dthu cao nhất? | `number` | 267,077,600 | `string` | Month string identifier with peak sales | **INCORRECT** |
| `q_ff354156a3c4` | Dthu nhóm khách sỉ chiếm mấy % tổng dthu tháng 6/26? | `number` | 267,077,600 | `percent` | Wholesale group revenue share (%) | **INCORRECT** |

### Root Cause of Failures on `dev_006`:
1. **Linguistic Misrouting:** The router detected keywords like `"dthu"` or `"trung binh"` and dispatched queries directly to generic whole-store templates (`T01` and `T14`).
2. **Missing Entity & Dimension Filtering:** Specific constraints (staff member `Từ Hùng Hằng`, customer tier `nhóm sỉ`, `nhóm thân thiết`, sequential periods) were ignored by the store-wide templates.
3. **Verdict:** All 7 `dev_006` predictions are **INCORRECT**.
