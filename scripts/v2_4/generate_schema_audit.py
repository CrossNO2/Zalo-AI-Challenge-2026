# -*- coding: utf-8 -*-
"""
Generate reports/v2_4/WP2_SCHEMA_AUDIT.md and reports/v2_4/WP2_RELATIONSHIP_MATRIX.csv
"""
import sys
import csv
import sqlite3
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
OUT_MD = REPO_ROOT / "reports" / "v2_4" / "WP2_SCHEMA_AUDIT.md"
OUT_CSV = REPO_ROOT / "reports" / "v2_4" / "WP2_RELATIONSHIP_MATRIX.csv"

# 1. Generate Relationship Matrix CSV
rel_records = [
    {
        "business_id": "dev_006",
        "parent_table": "don_hang",
        "parent_key": "MaHoaDon",
        "child_table": "chi_tiet_don",
        "child_foreign_key": "MaHoaDon",
        "relationship_type": "1-to-Many",
        "parent_grain": "Single sales invoice / order",
        "child_grain": "Line item / product in order",
        "referential_integrity": "100% (37,833 / 37,833 matched, 0 orphaned)",
        "notes": "Primary transactional relationship; TinhTrang in don_hang governs line completion"
    },
    {
        "business_id": "dev_006",
        "parent_table": "san_pham",
        "parent_key": "MaHangHoa",
        "child_table": "chi_tiet_don",
        "child_foreign_key": "MaHangHoa",
        "relationship_type": "1-to-Many",
        "parent_grain": "Product catalog dimension (80 items)",
        "child_grain": "Line item in order",
        "referential_integrity": "100% (80 / 80 products referenced)",
        "notes": "Links product names, categories (DanhMuc), units to transaction line items"
    },
    {
        "business_id": "dev_006",
        "parent_table": "khach_hang",
        "parent_key": "MaKhachHang",
        "child_table": "don_hang",
        "child_foreign_key": "MaKhachHang",
        "relationship_type": "1-to-Many",
        "parent_grain": "Customer master dimension (320 customers)",
        "child_grain": "Order header",
        "referential_integrity": "100% valid foreign keys",
        "notes": "Links customer demographics and loyalty data; gender column NamNu is 100% NULL"
    },
    {
        "business_id": "dev_006",
        "parent_table": "don_hang",
        "parent_key": "MaHoaDon",
        "child_table": "thanh_toan",
        "child_foreign_key": "MaHoaDon",
        "relationship_type": "1-to-Many",
        "parent_grain": "Order header",
        "child_grain": "Payment receipt transaction (37,939 rows)",
        "referential_integrity": "100% referential integrity",
        "notes": "Payment transactions; must not be counted as orders"
    },
    {
        "business_id": "dev_010",
        "parent_table": "don_hang.csv",
        "parent_key": "Số CT",
        "child_table": "chi_tiet_don.csv",
        "child_foreign_key": "Mã bill",
        "relationship_type": "1-to-Many",
        "parent_grain": "Order header (25,191 ORD rows; 511 non-ORD summary rows quarantined)",
        "child_grain": "Line item in bill (45,250 valid item rows)",
        "referential_integrity": "100% among ORD orders (0 orphaned detail items)",
        "notes": "Summary rows in don_hang.csv ('tổng DD/MM') are segregated by Số CT LIKE 'ORD%'"
    },
    {
        "business_id": "dev_010",
        "parent_table": "san_pham.csv",
        "parent_key": "Mã vạch (SPxxxx)",
        "child_table": "chi_tiet_don.csv",
        "child_foreign_key": "Mã H.hóa",
        "relationship_type": "1-to-Many",
        "parent_grain": "Product catalog dimension (60 products)",
        "child_grain": "Line item in bill",
        "referential_integrity": "100% (all 60 products mapped)",
        "notes": "Maps product names, brand, categories (Nhóm hàng), standard price"
    },
    {
        "business_id": "dev_010",
        "parent_table": "khach_hang.csv",
        "parent_key": "Mã khách",
        "child_table": "don_hang.csv",
        "child_foreign_key": "Mã thẻ",
        "relationship_type": "1-to-Many",
        "parent_grain": "Registered customer master (260 customers)",
        "child_grain": "Order header",
        "referential_integrity": "100% when Mã thẻ is present; walk-in orders have blank Mã thẻ",
        "notes": "Customer segmentation; walk-in customer orders have empty Mã thẻ"
    },
    {
        "business_id": "dev_010",
        "parent_table": "don_hang.csv",
        "parent_key": "Số CT",
        "child_table": "thanh_toan.csv",
        "child_foreign_key": "Mã đơn",
        "relationship_type": "1-to-Many",
        "parent_grain": "Order header",
        "child_grain": "Payment receipt (26,246 rows)",
        "referential_integrity": "100% referential integrity",
        "notes": "Tracks payments by channel (ewallet, cash, transfer, card); must not be counted as orders"
    }
]

with open(OUT_CSV, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=list(rel_records[0].keys()))
    writer.writeheader()
    writer.writerows(rel_records)

print(f"Wrote {OUT_CSV} with {len(rel_records)} relationships.")

# 2. Write Markdown Schema Audit
md_content = """# DATAMATE V2.4 — WP2 SCHEMA AND RELATIONSHIP AUDIT
## Comprehensive Source, Grain, Key, and Referential Integrity Audit for `dev_006` and `dev_010`

**Execution Mode:** STRICT READ-ONLY AUDIT  
**Lead Role:** Senior Data Engineer + Analytics Architect  
**Repository:** `D:\Github\Zalo AI Challenge`  
**Targets:** `dev_006` (SQLite POS) and `dev_010` (Relational CSV)  
**Date:** 2026-11-02  

---

## 1. Executive Summary

This report establishes the empirical schema audit, entity-relationship integrity, and grain definitions for Work Package 2 (`dev_006` and `dev_010`).

Both businesses feature mature relational schemas with clean separation between:
1. **Order Headers**: Order-level grain (`don_hang`), containing order timestamp, status, channel, customer ID, order discounts, shipping fees, and final payable amount.
2. **Order Details**: Line-item grain (`chi_tiet_don`), containing line sequence number, product ID, unit, quantity sold, unit price, and line amount.
3. **Product Catalog**: Dimension grain (`san_pham`), containing product ID, product name, category, and standard pricing.
4. **Customer Dimension**: Customer master (`khach_hang`).
5. **Payment Transactions**: Payment grain (`thanh_toan`), capturing split/multi-tender settlements.

Crucially, **audit discovered 511 embedded daily summary rows (`tổng DD/MM`) inside `dev_010/don_hang.csv`**, which are strictly isolated using `Số CT LIKE 'ORD%'` to prevent revenue and order double-counting.

---

## 2. Business `dev_006` (`pos.sqlite`) Schema Audit

### 2.1 Table Inventory and Row Grains [VERIFIED]

| Table Name | Row Count | Primary Key | Key Uniqueness Proof | Row Grain Description |
|:---|:---:|:---:|:---:|:---|
| `don_hang` | 37,833 | `MaHoaDon` | Exactly 37,833 distinct values (0 duplicates, 0 nulls) | Single sales order / invoice header |
| `chi_tiet_don`| 72,411 | `(MaHoaDon, SoThuTu)` | 72,411 distinct pairs | Individual product line item in an order |
| `san_pham` | 80 | `MaHangHoa` | 80 distinct values (0 duplicates, 0 nulls) | Product master catalog |
| `khach_hang` | 320 | `MaKhachHang` | 320 distinct values | Registered customer master record |
| `nha_cung_cap`| 5 | `MaNhaCungCap` | 5 distinct values | Supplier master record |
| `thanh_toan` | 37,939 | `MaThanhToan` | 37,939 distinct values | Payment settlement transaction |
| `tra_hang` | 352 | `MaTraHang` | 352 distinct values | Return merchandise authorization record |
| `phieu_nhap` | 494 | `MaPhieuNhap` | 494 distinct values | Inventory purchase / stock receipt header |
| `chi_tiet_nhap`| 3,234 | `(MaPhieuNhap, SoThuTu)` | 3,234 distinct pairs | Purchase line item from supplier |

### 2.2 Order Lifecycle & Status Semantics (`dev_006.don_hang.TinhTrang`)
- `completed` (37,070 rows, 98.0%): Successfully completed transactions. Included in revenue and completed order metrics.
- `cancelled` (395 rows, 1.0%): Customer or store cancelled orders. Excluded from revenue; used exclusively for cancellation count queries.
- `returned` (352 rows, 0.9%): Orders where items were returned. Tracked via `tra_hang`.
- `shipping` (16 rows, 0.04%): In-transit deliveries. Excluded from completed revenue.

### 2.3 Date and Currency Standards
- Dates: Formatted as `YYYY-MM-DD` in `NgayLap` and `YYYY-MM-DD HH:MM:SS` in `ThoiGianLap`. Clean and ISO-compliant.
- Amounts: Integer VND stored in `TongThanhToan` (final amount after discount/tax) and `TriGia` in line items.

---

## 3. Business `dev_010` (CSV) Schema Audit

### 3.1 Table Inventory and Row Grains [VERIFIED]

| File Name | Total Rows | Valid Transaction Rows | Primary Key | Key Uniqueness Proof | Row Grain Description |
|:---|:---:|:---:|:---:|:---:|:---|
| `don_hang.csv` | 25,702 | 25,191 | `Số CT` (when `LIKE 'ORD%'`) | Exactly 25,191 distinct `ORD` keys; 511 non-ORD summary rows isolated | Single sales order header |
| `chi_tiet_don.csv`| 45,251 | 45,250 | `(Mã bill, No.)` | 45,250 distinct lines (1 header artifact row excluded) | Individual product line item |
| `san_pham.csv` | 60 | 60 | `Mã vạch` (`SPxxxx`) | 60 distinct product codes | Product catalog dimension |
| `khach_hang.csv` | 260 | 260 | `Mã khách` (`KHxxxx`) | 260 distinct customer records | Registered customer master |
| `thanh_toan.csv` | 26,246 | 26,246 | `Mã TT` (`PAYxxxx`) | 26,246 distinct payment transactions | Individual payment receipt |

### 3.2 Critical Data Quality Finding: The 511 Embedded Summary Rows
- `don_hang.csv` contains 511 rows where `Số CT` has the format `'tổng DD/MM'` (e.g. `'tổng 01/05'`).
- In these summary rows:
  - `Date` is empty (`""`).
  - `Xử lý` (status) is empty (`""`).
  - `Kênh đặt` is empty (`""`).
- **Isolation Rule**: All queries must enforce `Số CT LIKE 'ORD%'` or `Xử lý != ''`. Including non-ORD rows causes massive double-counting.

### 3.3 Order Lifecycle & Status Semantics (`dev_010.don_hang.csv.Xử lý`)
- `completed` (24,008 rows, 95.3%): Completed orders. Included in standard revenue and completed order metrics.
- `cancelled` (775 rows, 3.1%): Cancelled orders. Used exclusively for cancellation queries.
- `returned` (400 rows, 1.6%): Returned orders.
- `shipping` (8 rows, 0.03%): In-transit deliveries.
- `""` (511 rows): Daily summary reconciliation rows (must be quarantined).

---

## 4. Referential Integrity Matrix Summary

- `dev_006.don_hang` $\to$ `dev_006.chi_tiet_don`: **100.0% match** (37,833 order headers match all 72,411 line items; 0 orphans).
- `dev_006.san_pham` $\to$ `dev_006.chi_tiet_don`: **100.0% match** (all 80 products referenced).
- `dev_010.don_hang.csv` $\to$ `dev_010.chi_tiet_don.csv`: **100.0% match** across all 25,191 `ORD` orders (0 orphaned line items).
- `dev_010.san_pham.csv` $\to$ `dev_010.chi_tiet_don.csv`: **100.0% match** across all 60 products.

Full relational matrix exported to: [`reports/v2_4/WP2_RELATIONSHIP_MATRIX.csv`](file:///D:/Github/Zalo%20AI%20Challenge/reports/v2_4/WP2_RELATIONSHIP_MATRIX.csv).
"""

with open(OUT_MD, "w", encoding="utf-8") as f:
    f.write(md_content)

print(f"Wrote {OUT_MD}")
