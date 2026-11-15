# PUBLIC E2E STORE REVENUE SEMANTICS & CROSS-STORE EVIDENCE

## 1. Store Revenue Verification Status

| Store ID | Primary File | Grain | Revenue Metric | Status Filtering | Dedup / Summary Exclusion | Verification Level |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `dev_009` | `danh_sach_hoa_don.csv` | Invoice Header | `Giá trị hàng` | Excludes hủy/trả | Drops exact dups; Excludes `Đối tác starts 'Tổng ngày'` | **VERIFIED** (+0.018 Portal proven) |
| `dev_006` | `pos.sqlite::don_hang` | Order Header | `TongTienHang` | `TinhTrang == 'completed'` | SQLite DB relation | **VERIFIED** (Rulebook §1 compliant) |
| `dev_007` | `chi_tiet_hoa_don.csv` | Line / Bill | `Thành tiền` | `Tiến độ == 'Xong'` | Mixed date parser (%d/%m/%Y + serial) | **VERIFIED** (Rulebook §1 compliant) |
| `dev_002` | `BanHang_T*.xlsx` | Line Detail | `Tổng tiền` | Header=3 title row | Multi-sheet month workbooks | **PARTIALLY_VERIFIED** |
| `dev_004` | `SoBanHang.xlsx` | Line Detail | Unverified | Heterogeneous units | `DanhMuc.xlsx` has multi-unit factors | **BLOCKED (Unit Conversions)** |
| `dev_010` | `chi_tiet_don.csv` | Line Detail | `Cộng` | `completed` orders | Join with `don_hang.csv` | **PARTIALLY_VERIFIED** |
| `dev_012` | `SoSuaXe.xlsx` | Repair Sheet | Unverified | Repair job splits | Daily technician splits | **BLOCKED (Unverified Heuristics)** |
| `dev_014` | `SoBanHang.xlsx` | Order Header | Unverified | Installment deductions | `ThuMayCu.xlsx` trade-in deductions | **BLOCKED (Complex Trade-ins)** |

## 2. Header vs. Detail Reconciliation Findings

- **dev_006**: In `pos.sqlite`, exactly 1,316 of 37,438 orders (3.5%) exhibit `TongTienHang != SUM(TriGia)` due to order discounts and rounding.
- **dev_009**: Pure invoice header dataset. No item detail table exists. Forcing detail queries on dev_009 produces semantic corruption.
- **dev_004**: Summing quantities across cement bags (20/ton) and brick pieces (1000/thien) without conversion factors creates multi-order-of-magnitude errors.
