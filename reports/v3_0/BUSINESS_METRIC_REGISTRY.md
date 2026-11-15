# DATAMATE V3.0 — BUSINESS METRIC REGISTRY

**Date:** 2026-11-03  
**Status:** COMPLETE & INDEPENDENTLY VERIFIED  
**Governing Standard:** Rulebook §1 (Đơn hàng và doanh thu) & §10 (Từ ngữ)  

---

## 1. Master Metric Specifications

| Metric Dimension | Canonical Definition | Source Table & Column Pattern | Status & Exclusion Filters | Rulebook Citation |
| :--- | :--- | :--- | :--- | :---: |
| **`gross_revenue` (Doanh thu)** | Tổng thành tiền các dòng hàng (đã trừ giảm giá trên từng dòng). KHÔNG trừ giảm giá trên cả đơn, KHÔNG cộng VAT, KHÔNG gồm phí ship. | `dev_009`: `Giá trị hàng`<br>`dev_006`: `TongTienHang`<br>`dev_010`: `chi_tiet_don.Cộng`<br>`dev_001`: `Doanh thu gộp` | Bỏ đơn huỷ (`cancelled`) và đơn trả (`returned`). Đơn đang giao (`shipping`) vẫn tính. | Rulebook §1 Line 10, 15 |
| **`completed_order_count` (Số đơn)** | Đếm số đơn hợp lệ không huỷ, không trả. | `COUNT(DISTINCT order_id)` | Bỏ đơn huỷ và trả. Đơn đang giao vẫn tính. | Rulebook §1 Line 10, 14 |
| **`cancelled_order_count` (Số đơn huỷ)** | Đếm các đơn có trạng thái huỷ. | `COUNT(DISTINCT order_id)` | Trạng thái = `cancelled` / `hủy đơn`. Đơn trả không phải đơn huỷ. | Rulebook §1 Line 13 |
| **`product_quantity` (Số lượng)** | Số lượng bán ra đã quy đổi ra đơn vị cơ bản. | `dev_006`: `SLQuyDoi`<br>`dev_002`: `SoLuong * he_so`<br>`dev_004`: `SL quy đổi` | Chỉ tính trên các đơn hợp lệ. | Rulebook §9 Line 176 |
| **`inventory_valuation` (Giá trị tồn kho)** | Tổng tiền tồn kho tính theo giá vốn. | `SUM(danh_muc.Tồn_cuối * danh_muc.Giá_vốn)` | Tính theo snapshot ngày cuối dữ liệu. | Rulebook §2 Line 27 |
| **`trade_in_value` (Thu máy cũ)** | Tổng tiền thu máy cũ của khách để cấn trừ vào đơn. | `dev_014`: `SUM(Thu máy cũ)` | Các đơn bán có cấn trừ máy cũ trong kỳ. | Rulebook §1 Line 11 |
| **`warranty_intake` (Lượt bảo hành)** | Số lượt máy hoặc xe nhận bảo hành trong kỳ. | `dev_014`: `BaoHanh.xlsx`<br>`dev_012`: `SoSuaXe` Tiền = 0 | Đếm theo ngày nhận trong kỳ. | Rulebook §8 Line 127 |
| **`mechanic_commission` (Huê hồng thợ)** | Tiền hoa hồng của thợ sửa xe. | `dev_012`: `SUM(Tiền) * Hoa hồng (%)` | Tính trên tổng Tiền các phiếu thợ làm trong tháng. | README `dev_012` |

---

## 2. Store-Specific Semantic Mapping Matrix

```
┌─────────┬──────────────────────┬───────────────────────────────┬──────────────────────────────────────────┐
│ Store   │ Business Type        │ Correct Metric Column         │ Common Pitfall Avoided                   │
├─────────┼──────────────────────┼───────────────────────────────┼──────────────────────────────────────────┤
│ dev_001 │ Retail Store         │ Doanh thu gộp                 │ Segregated daily summary 'Cộng ngày'     │
│ dev_002 │ Coffee Shop          │ Ly * Conversion Rate          │ Aggregated 17 monthly partitions         │
│ dev_004 │ Hardware & Plumbing  │ SL quy đổi                    │ Handled '90k' text & forward fill        │
│ dev_005 │ Mini Mart            │ Số lượng lẻ                   │ Aggregated 17 monthly partitions         │
│ dev_006 │ Pharmacy (POS)       │ don_hang.TongTienHang         │ Avoided TongThanhToan (discounted)       │
│ dev_007 │ Restaurant           │ chi_tiet.Thành tiền           │ Included 'Đang xử lý' orders             │
│ dev_008 │ Eatery               │ chi_tiet.Thành tiền           │ Handled summary rows & threshold queries │
│ dev_009 │ Online Fashion / Gen │ danh_sach.Giá trị hàng        │ Avoided TongTien (discounted + ship)     │
│ dev_010 │ Baby & Mom Store     │ chi_tiet_don.Cộng             │ Avoided Thành tiền (order discount)      │
│ dev_012 │ Motorbike Repair     │ SoSuaXe.Tiền                  │ Handled mechanic commission & warranty   │
│ dev_014 │ Mobile Phone Sales   │ ThuMayCu / SoBanHang          │ Excluded returned order STT 2455         │
└─────────┴──────────────────────┴───────────────────────────────┴──────────────────────────────────────────┘
```
