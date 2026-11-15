# DATAMATE V2.0 — PHASE 0: COMPREHENSIVE DATA CATALOG

**Project:** DataMate — Zalo AI Challenge 2026  
**Track:** SLM — Small Language Model (≤15B parameters)  
**Milestone:** V2.0 Repository Discovery & Data Profiling (Phase 0)  
**Execution Date:** 2026-11-02  

---

## 1. Catalog Overview & Data Topography

The competition dataset spans **44 business domains** (14 evaluation stores in Public Test, 30 development stores in Train).

| Scope | Store Count | Total Files | Total Sheets / Tables | Total Data Rows | Primary Storage Formats |
|:---|---:|---:|---:|---:|:---|
| **Public Test** | 14 (`dev_001`–`dev_014`) | 80 | 163 | 1,327,970 | Excel (.xlsx), CSV, SQLite |
| **Train** | 30 (`biz_101`–`biz_130`) | 129 | 339 | 3,997,599 | Excel (.xlsx), CSV, SQLite |
| **Unified Ingestion DB** | 14 stores (`dev_001`–`dev_014`) | 1 (`public_test_inference.db`) | 170 | 1,630,096 | SQLite Relational Database |
| **Grand Total (Raw)** | **44 Stores** | **209 Files** | **502 Entities** | **5,325,569 Rows** | |

---

## 2. Public Test Data Catalog (14 Stores)

### Store `dev_001` (90,916 raw rows)
> **Domain Summary:** # Dữ liệu dev_001 File Excel xuất từ phần mềm bán hàng. Sổ chi tiết bán hàng: mỗi dòng một dòng hàng, thông tin đơn lặp lại ở mọi dòng. ## File - `So_chi_tiet_ban_hang.xlsx` (xlsx) - `Danh sách hàng hóa.xlsx` (xlsx)...

| File / Table / Sheet | Type | Rows | Columns / Grain | Candidate PK | Anomalies / Data Quality Notes |
|:---|:---|---:|:---|:---|:---|
| `Danh s├ích h├áng h├│a.xlsx` -> `[Sheet1]` | Excel Sheet | 61 | Worksheet Rows (0 cols) | `None` | Normal Excel layout |
| `So_chi_tiet_ban_hang.xlsx` -> `[Sheet1]` | Excel Sheet | 90,855 | Transaction / Reference Entity (10 cols) | `None` | Title banner row before headers |

### Store `dev_002` (85,163 raw rows)
> **Domain Summary:** # Dữ liệu dev_002 File Excel xuất từ phần mềm bán hàng. File đơn hàng mỗi dòng một sản phẩm, thông tin đơn lặp lại ở mọi dòng của đơn; file này không có mã sản phẩm, nối với các danh sách sản phẩm qua tên sản phẩm. Ngày dạng dd/mm/yyyy. Dữ liệu bán h...

| File / Table / Sheet | Type | Rows | Columns / Grain | Candidate PK | Anomalies / Data Quality Notes |
|:---|:---|---:|:---|:---|:---|
| `BanHang_T10_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 5,309 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_T11_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 5,044 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_T12_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 5,186 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_T1_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 4,925 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_T1_2026.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 5,089 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_T2_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 4,594 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_T2_2026.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 3,648 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_T3_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 5,653 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_T3_2026.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 5,010 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_T4_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 5,370 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_T4_2026.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 4,802 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_T5_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 5,635 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_T5_2026.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 3,886 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_T6_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 5,202 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_T7_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 5,313 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_T8_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 5,440 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_T9_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 5,054 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `DanhSachQuyDoi.xlsx` -> `[Sheet1]` | Excel Sheet | 3 | Transaction / Reference Entity (4 cols) | `Tên sản phẩm` | Normal Excel layout |

### Store `dev_003` (167,839 raw rows)
> **Domain Summary:** # Dữ liệu dev_003 Chủ tiệm gửi dữ liệu từ bốn nguồn: file Excel xuất từ phần mềm bán hàng (tên file bắt đầu BanHang_), sổ chủ tiệm tự ghi trên Excel (SoTay_), file tồn kho CSV, và báo cáo tiền mặt theo ca. Các file nối với nhau qua mã hoá đơn, mã hàn...

| File / Table / Sheet | Type | Rows | Columns / Grain | Candidate PK | Anomalies / Data Quality Notes |
|:---|:---|---:|:---|:---|:---|
| `BanHang_PhieuThu.xlsx` -> `[Sheet1]` | Excel Sheet | 62,581 | Sales Order Header (5 cols) | `Mã thanh toán` | Normal Excel layout |
| `BanHang_TongHop_2025.xlsx` -> `[BanHang]` | Excel Sheet | 56,062 | Inventory Snapshot / Balance Record (26 cols) | `None` | Normal Excel layout |
| `BanHang_TongHop_2025.xlsx` -> `[BanHang_HangHoa]` | Excel Sheet | 51 | Inventory Snapshot / Balance Record (18 cols) | `Mã H.hóa, Tên hàng hóa` | Normal Excel layout |
| `BanHang_TongHop_2025.xlsx` -> `[BanHang_KhachHang]` | Excel Sheet | 221 | Inventory Snapshot / Balance Record (17 cols) | `SĐT, Mã KH mua` | Normal Excel layout |
| `BanHang_TongHop_2025.xlsx` -> `[BanHang_DonViQuyDoi]` | Excel Sheet | 3 | Transaction / Reference Entity (4 cols) | `Giá bán theo đơn vị quy đổi, Mã vạch` | Normal Excel layout |
| `BanHang_TongHop_2025.xlsx` -> `[BanHang_LichSuGia]` | Excel Sheet | 80 | Transaction / Reference Entity (5 cols) | `None` | Normal Excel layout |
| `BanHang_TongHop_2026.xlsx` -> `[BanHang]` | Excel Sheet | 46,144 | Inventory Snapshot / Balance Record (26 cols) | `None` | Normal Excel layout |
| `BaoCaoCa.xlsx` -> `[Sheet1]` | Excel Sheet | 1,079 | Transaction / Reference Entity (6 cols) | `None` | Normal Excel layout |
| `SoTay_ChiPhi.xlsx` -> `[Sheet1]` | Excel Sheet | 80 | Transaction / Reference Entity (4 cols) | `None` | Normal Excel layout |
| `SoTay_NhapHang.xlsx` -> `[Sheet1]` | Excel Sheet | 1,487 | Purchase Order Header / Batch (9 cols) | `None` | Normal Excel layout |
| `ton_kho.csv` | CSV | 51 | Inventory Snapshot / Balance Record (4 cols) | `ma_sp, ten_hang` | Clean CSV |

### Store `dev_004` (65,726 raw rows)
> **Domain Summary:** # Dữ liệu dev_004 Sổ bán hàng ghi tay chuyển sang Excel, mỗi tháng một sheet. ## File - `SoBanHang.xlsx` (xlsx) - `DanhMuc.xlsx` (xlsx)...

| File / Table / Sheet | Type | Rows | Columns / Grain | Candidate PK | Anomalies / Data Quality Notes |
|:---|:---|---:|:---|:---|:---|
| `BangGia.xlsx` -> `[Sheet1]` | Excel Sheet | 100 | Transaction / Reference Entity (4 cols) | `None` | Handwritten format, blank continuation, '90k' strings |
| `DanhMuc.xlsx` -> `[Sheet1]` | Excel Sheet | 15 | Transaction / Reference Entity (4 cols) | `Hàng` | Handwritten format, blank continuation, '90k' strings |
| `SoBanHang.xlsx` -> `[T01-2025]` | Excel Sheet | 1,748 | Worksheet Rows (0 cols) | `None` | Handwritten format, blank continuation, '90k' strings |
| `SoBanHang.xlsx` -> `[T02-2025]` | Excel Sheet | 1,635 | Worksheet Rows (0 cols) | `None` | Handwritten format, blank continuation, '90k' strings |
| `SoBanHang.xlsx` -> `[T03-2025]` | Excel Sheet | 2,092 | Worksheet Rows (0 cols) | `None` | Handwritten format, blank continuation, '90k' strings |
| `SoBanHang.xlsx` -> `[T04-2025]` | Excel Sheet | 2,079 | Worksheet Rows (0 cols) | `None` | Handwritten format, blank continuation, '90k' strings |
| `SoBanHang.xlsx` -> `[T05-2025]` | Excel Sheet | 2,170 | Worksheet Rows (0 cols) | `None` | Handwritten format, blank continuation, '90k' strings |
| `SoBanHang.xlsx` -> `[T06-2025]` | Excel Sheet | 1,840 | Worksheet Rows (0 cols) | `None` | Handwritten format, blank continuation, '90k' strings |
| `SoBanHang.xlsx` -> `[T07-2025]` | Excel Sheet | 2,080 | Worksheet Rows (0 cols) | `None` | Handwritten format, blank continuation, '90k' strings |
| `SoBanHang.xlsx` -> `[T08-2025]` | Excel Sheet | 2,041 | Worksheet Rows (0 cols) | `None` | Handwritten format, blank continuation, '90k' strings |
| `SoBanHang.xlsx` -> `[T09-2025]` | Excel Sheet | 1,980 | Worksheet Rows (0 cols) | `None` | Handwritten format, blank continuation, '90k' strings |
| `SoBanHang.xlsx` -> `[T10-2025]` | Excel Sheet | 1,955 | Worksheet Rows (0 cols) | `None` | Handwritten format, blank continuation, '90k' strings |
| `SoBanHang.xlsx` -> `[T11-2025]` | Excel Sheet | 1,872 | Worksheet Rows (0 cols) | `None` | Handwritten format, blank continuation, '90k' strings |
| `SoBanHang.xlsx` -> `[T12-2025]` | Excel Sheet | 2,208 | Worksheet Rows (0 cols) | `None` | Handwritten format, blank continuation, '90k' strings |
| `SoBanHang.xlsx` -> `[T01-2026]` | Excel Sheet | 1,965 | Worksheet Rows (0 cols) | `None` | Handwritten format, blank continuation, '90k' strings |
| `SoBanHang.xlsx` -> `[T02-2026]` | Excel Sheet | 1,276 | Worksheet Rows (0 cols) | `None` | Handwritten format, blank continuation, '90k' strings |
| `SoBanHang.xlsx` -> `[T03-2026]` | Excel Sheet | 1,881 | Worksheet Rows (0 cols) | `None` | Handwritten format, blank continuation, '90k' strings |
| `SoBanHang.xlsx` -> `[T04-2026]` | Excel Sheet | 2,016 | Worksheet Rows (0 cols) | `None` | Handwritten format, blank continuation, '90k' strings |
| `SoBanHang.xlsx` -> `[T05-2026]` | Excel Sheet | 1,975 | Worksheet Rows (0 cols) | `None` | Handwritten format, blank continuation, '90k' strings |
| `SoBanHang.xlsx` -> `[T06-2026]` | Excel Sheet | 698 | Worksheet Rows (0 cols) | `None` | Handwritten format, blank continuation, '90k' strings |
| `SoGiaoHang.xlsx` -> `[Sheet1]` | Excel Sheet | 28,399 | Transaction / Reference Entity (8 cols) | `None` | Handwritten format, blank continuation, '90k' strings |
| `SoHanNo.xlsx` -> `[Sheet1]` | Excel Sheet | 2,569 | Transaction / Reference Entity (3 cols) | `Mã đơn hàng` | Handwritten format, blank continuation, '90k' strings |
| `SoNhapHang.xlsx` -> `[Sheet1]` | Excel Sheet | 1,071 | Purchase Order Header / Batch (9 cols) | `None` | Handwritten format, blank continuation, '90k' strings |
| `TonKho.xlsx` -> `[Sheet1]` | Excel Sheet | 61 | Inventory Snapshot / Balance Record (3 cols) | `Tên sản phẩm` | Handwritten format, blank continuation, '90k' strings |

### Store `dev_005` (157,744 raw rows)
> **Domain Summary:** # Dữ liệu dev_005 File Excel xuất từ phần mềm bán hàng. File đơn hàng mỗi dòng một sản phẩm. Dữ liệu bán hàng xuất theo tháng, mỗi tháng một file (tách theo tháng, không theo năm): từ `BanHang_Thang01_2025.xlsx` đến `BanHang_Thang05_2026.xlsx` (17 fi...

| File / Table / Sheet | Type | Rows | Columns / Grain | Candidate PK | Anomalies / Data Quality Notes |
|:---|:---|---:|:---|:---|:---|
| `BanHang_Thang01_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 4,959 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_Thang01_2026.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 4,994 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_Thang02_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 4,314 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_Thang02_2026.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 4,343 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_Thang03_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 4,548 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_Thang03_2026.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 4,744 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_Thang04_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 4,447 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_Thang04_2026.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 4,668 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_Thang05_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 4,845 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_Thang05_2026.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 1,677 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_Thang06_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 4,554 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_Thang07_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 4,850 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_Thang08_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 4,603 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_Thang09_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 4,457 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_Thang10_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 4,697 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_Thang11_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 4,552 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `BanHang_Thang12_2025.xlsx` -> `[DonHang_ChiTiet]` | Excel Sheet | 4,786 | Inventory Snapshot / Balance Record (9 cols) | `None` | Normal Excel layout |
| `DanhSachQuyDoi.xlsx` -> `[Sheet1]` | Excel Sheet | 84 | Transaction / Reference Entity (4 cols) | `None` | Normal Excel layout |
| `DanhSachSanPham.xlsx` -> `[Sheet1]` | Excel Sheet | 81 | Inventory Snapshot / Balance Record (18 cols) | `Mã SKU, Tên sản phẩm` | Normal Excel layout |
| `DanhSachThuoc.xlsx` -> `[Sheet1]` | Excel Sheet | 81 | Transaction / Reference Entity (3 cols) | `Mã SKU` | Normal Excel layout |
| `DonHang_Lo.xlsx` -> `[Sheet1]` | Excel Sheet | 77,654 | Transaction / Reference Entity (4 cols) | `None` | Normal Excel layout |
| `DonNhapHang.xlsx` -> `[Sheet1]` | Excel Sheet | 493 | Purchase Order Header / Batch (3 cols) | `Mã đơn nhập, Ngày nhập` | Normal Excel layout |
| `DonNhapHang_ChiTiet.xlsx` -> `[Sheet1]` | Excel Sheet | 3,313 | Purchase Order Header / Batch (5 cols) | `Mã lô` | Normal Excel layout |

### Store `dev_006` (302,800 raw rows)
> **Domain Summary:** # Dữ liệu dev_006 File máy POS xuất ra. ## File - `pos.sqlite` (sqlite) ## Bảng...

| File / Table / Sheet | Type | Rows | Columns / Grain | Candidate PK | Anomalies / Data Quality Notes |
|:---|:---|---:|:---|:---|:---|
| `pos.sqlite` -> `[chi_nhanh]` | SQLite Table | 1 | Relational Entity | Primary Key indexed | Standard POS relational schema |
| `pos.sqlite` -> `[nhan_vien]` | SQLite Table | 3 | Relational Entity | Primary Key indexed | Standard POS relational schema |
| `pos.sqlite` -> `[khach_hang]` | SQLite Table | 320 | Relational Entity | Primary Key indexed | Standard POS relational schema |
| `pos.sqlite` -> `[nha_cung_cap]` | SQLite Table | 5 | Relational Entity | Primary Key indexed | Standard POS relational schema |
| `pos.sqlite` -> `[san_pham]` | SQLite Table | 80 | Relational Entity | Primary Key indexed | Standard POS relational schema |
| `pos.sqlite` -> `[don_vi_sp]` | SQLite Table | 83 | Relational Entity | Primary Key indexed | Standard POS relational schema |
| `pos.sqlite` -> `[phieu_nhap]` | SQLite Table | 494 | Relational Entity | Primary Key indexed | Standard POS relational schema |
| `pos.sqlite` -> `[chi_tiet_nhap]` | SQLite Table | 3,234 | Relational Entity | Primary Key indexed | Standard POS relational schema |
| `pos.sqlite` -> `[don_hang]` | SQLite Table | 37,833 | Relational Entity | Primary Key indexed | Standard POS relational schema |
| `pos.sqlite` -> `[chi_tiet_don]` | SQLite Table | 72,411 | Relational Entity | Primary Key indexed | Standard POS relational schema |
| `pos.sqlite` -> `[thanh_toan]` | SQLite Table | 37,939 | Relational Entity | Primary Key indexed | Standard POS relational schema |
| `pos.sqlite` -> `[tra_hang]` | SQLite Table | 352 | Relational Entity | Primary Key indexed | Standard POS relational schema |
| `pos.sqlite` -> `[the_kho]` | SQLite Table | 73,901 | Relational Entity | Primary Key indexed | Standard POS relational schema |
| `pos.sqlite` -> `[lich_su_gia]` | SQLite Table | 120 | Relational Entity | Primary Key indexed | Standard POS relational schema |
| `pos.sqlite` -> `[lo_hang]` | SQLite Table | 3,234 | Relational Entity | Primary Key indexed | Standard POS relational schema |
| `pos.sqlite` -> `[chi_tiet_don_lo]` | SQLite Table | 72,710 | Relational Entity | Primary Key indexed | Standard POS relational schema |
| `pos.sqlite` -> `[thong_tin_thuoc]` | SQLite Table | 80 | Relational Entity | Primary Key indexed | Standard POS relational schema |

### Store `dev_007` (122,862 raw rows)
> **Domain Summary:** # Dữ liệu dev_007 File xuất từ phần mềm bán hàng, 3 danh sách: chi tiết hoá đơn (mỗi dòng một mặt hàng trong đơn; thông tin đơn, khách lặp lại ở mọi dòng của đơn), danh mục hàng kèm tồn kho, chi tiết nhập hàng (thông tin phiếu nhập lặp lại ở mọi dòng...

| File / Table / Sheet | Type | Rows | Columns / Grain | Candidate PK | Anomalies / Data Quality Notes |
|:---|:---|---:|:---|:---|:---|
| `chi_tiet_hoa_don.csv` | CSV | 121,068 | Inventory Snapshot / Balance Record (30 cols) | `None` | Clean CSV |
| `chi_tiet_nhap_hang.csv` | CSV | 1,732 | Inventory Snapshot / Balance Record (13 cols) | `None` | Clean CSV |
| `danh_muc_hang.csv` | CSV | 62 | Inventory Snapshot / Balance Record (9 cols) | `Hàng bán, Mã SKU` | Clean CSV |

### Store `dev_008` (155,227 raw rows)
> **Domain Summary:** # Dữ liệu dev_008 File xuất từ phần mềm bán hàng, 3 danh sách: chi tiết hoá đơn (mỗi dòng một mặt hàng trong đơn; thông tin đơn, khách lặp lại ở mọi dòng của đơn), danh mục hàng kèm tồn kho, chi tiết nhập hàng (thông tin phiếu nhập lặp lại ở mọi dòng...

| File / Table / Sheet | Type | Rows | Columns / Grain | Candidate PK | Anomalies / Data Quality Notes |
|:---|:---|---:|:---|:---|:---|
| `ChiTietHoaDon_1.xlsx` -> `[Sheet1]` | Excel Sheet | 100,001 | Inventory Snapshot / Balance Record (32 cols) | `None` | Normal Excel layout |
| `ChiTietHoaDon_2.xlsx` -> `[Sheet1]` | Excel Sheet | 53,327 | Inventory Snapshot / Balance Record (32 cols) | `None` | Normal Excel layout |
| `ChiTietNhapHang.xlsx` -> `[Sheet1]` | Excel Sheet | 1,837 | Inventory Snapshot / Balance Record (13 cols) | `None` | Normal Excel layout |
| `DanhMucHang.xlsx` -> `[Sheet1]` | Excel Sheet | 62 | Inventory Snapshot / Balance Record (8 cols) | `Hàng, Mã sản phẩm bán` | Normal Excel layout |

### Store `dev_009` (23,339 raw rows)
> **Domain Summary:** # Dữ liệu dev_009 Danh sách hoá đơn, một file CSV: mỗi dòng một đơn hàng (hoá đơn), không có chi tiết mặt hàng trong đơn. ## File - `danh_sach_hoa_don.csv` (csv) ## Cột trong `danh_sach_hoa_don.csv`...

| File / Table / Sheet | Type | Rows | Columns / Grain | Candidate PK | Anomalies / Data Quality Notes |
|:---|:---|---:|:---|:---|:---|
| `danh_sach_hoa_don.csv` | CSV | 23,339 | Inventory Snapshot / Balance Record (8 cols) | `None` | Daily summary rows (540 rows) |

### Store `dev_010` (97,524 raw rows)
> **Domain Summary:** # Dữ liệu dev_010 Dữ liệu bán hàng của tiệm, gồm vài file nối với nhau qua mã. ## File - `don_hang.csv` (csv) - `chi_tiet_don.csv` (csv)...

| File / Table / Sheet | Type | Rows | Columns / Grain | Candidate PK | Anomalies / Data Quality Notes |
|:---|:---|---:|:---|:---|:---|
| `chi_tiet_don.csv` | CSV | 45,252 | Transaction / Reference Entity (9 cols) | `None` | Clean CSV |
| `don_hang.csv` | CSV | 25,703 | Transaction / Reference Entity (11 cols) | `None` | Clean CSV |
| `khach_hang.csv` | CSV | 261 | Inventory Snapshot / Balance Record (13 cols) | `Khách lẻ/sỉ, Mã khách, Phone` | Clean CSV |
| `san_pham.csv` | CSV | 61 | Transaction / Reference Entity (17 cols) | `ten_hang, Mã vạch` | Clean CSV |
| `thanh_toan.csv` | CSV | 26,247 | Transaction / Reference Entity (5 cols) | `Mã TT` | Clean CSV |

### Store `dev_011` (6,104 raw rows)
> **Domain Summary:** # Dữ liệu dev_011 Sổ bán hàng của cửa hàng điện thoại, chủ tiệm tự ghi trên Excel: sheet `Ghi tắt` (cách ghi tắt tên hàng và loại hàng) và sheet `Sổ bán hàng` cả kỳ, mỗi dòng một mặt hàng của một đơn. ## File - `SoBanHang.xlsx` (xlsx) ## Cột trong `S...

| File / Table / Sheet | Type | Rows | Columns / Grain | Candidate PK | Anomalies / Data Quality Notes |
|:---|:---|---:|:---|:---|:---|
| `SoBanHang.xlsx` -> `[Ghi tắt]` | Excel Sheet | 60 | Worksheet Rows (0 cols) | `None` | Normal Excel layout |
| `SoBanHang.xlsx` -> `[Sổ bán hàng]` | Excel Sheet | 6,044 | Worksheet Rows (0 cols) | `None` | Normal Excel layout |

### Store `dev_012` (6,111 raw rows)
> **Domain Summary:** # Dữ liệu dev_012 Sổ sửa xe chủ tiệm tự ghi trên Excel, mỗi tháng một sheet: mỗi dòng một lượt xe vào sửa (một phiếu), không ghi mã phiếu, không ghi tên khách. Ô Làm gì ghi mọi việc của phiếu. Tiền là tổng cả phiếu, không ghi tiền từng việc. File Dan...

| File / Table / Sheet | Type | Rows | Columns / Grain | Candidate PK | Anomalies / Data Quality Notes |
|:---|:---|---:|:---|:---|:---|
| `DanhSachTho.xlsx` -> `[Sheet1]` | Excel Sheet | 5 | Transaction / Reference Entity (3 cols) | `Họ tên, Ngày vào làm, Hoa hồng (%)` | Vehicle repair log, column 'Làm gì' |
| `SoSuaXe.xlsx` -> `[T7-2025]` | Excel Sheet | 405 | Worksheet Rows (0 cols) | `None` | Vehicle repair log, column 'Làm gì' |
| `SoSuaXe.xlsx` -> `[T8-2025]` | Excel Sheet | 453 | Worksheet Rows (0 cols) | `None` | Vehicle repair log, column 'Làm gì' |
| `SoSuaXe.xlsx` -> `[T9-2025]` | Excel Sheet | 389 | Worksheet Rows (0 cols) | `None` | Vehicle repair log, column 'Làm gì' |
| `SoSuaXe.xlsx` -> `[T10-2025]` | Excel Sheet | 447 | Worksheet Rows (0 cols) | `None` | Vehicle repair log, column 'Làm gì' |
| `SoSuaXe.xlsx` -> `[T11-2025]` | Excel Sheet | 438 | Worksheet Rows (0 cols) | `None` | Vehicle repair log, column 'Làm gì' |
| `SoSuaXe.xlsx` -> `[T12-2025]` | Excel Sheet | 400 | Worksheet Rows (0 cols) | `None` | Vehicle repair log, column 'Làm gì' |
| `SoSuaXe.xlsx` -> `[T1-2026]` | Excel Sheet | 424 | Worksheet Rows (0 cols) | `None` | Vehicle repair log, column 'Làm gì' |
| `SoSuaXe.xlsx` -> `[T2-2026]` | Excel Sheet | 473 | Worksheet Rows (0 cols) | `None` | Vehicle repair log, column 'Làm gì' |
| `SoSuaXe.xlsx` -> `[T3-2026]` | Excel Sheet | 461 | Worksheet Rows (0 cols) | `None` | Vehicle repair log, column 'Làm gì' |
| `SoSuaXe.xlsx` -> `[T4-2026]` | Excel Sheet | 406 | Worksheet Rows (0 cols) | `None` | Vehicle repair log, column 'Làm gì' |
| `SoSuaXe.xlsx` -> `[T5-2026]` | Excel Sheet | 457 | Worksheet Rows (0 cols) | `None` | Vehicle repair log, column 'Làm gì' |
| `SoSuaXe.xlsx` -> `[T6-2026]` | Excel Sheet | 450 | Worksheet Rows (0 cols) | `None` | Vehicle repair log, column 'Làm gì' |
| `SoSuaXe.xlsx` -> `[T7-2026]` | Excel Sheet | 443 | Worksheet Rows (0 cols) | `None` | Vehicle repair log, column 'Làm gì' |
| `SoSuaXe.xlsx` -> `[T8-2026]` | Excel Sheet | 460 | Worksheet Rows (0 cols) | `None` | Vehicle repair log, column 'Làm gì' |

### Store `dev_013` (34,216 raw rows)
> **Domain Summary:** # Dữ liệu dev_013 Sổ sách Excel của tiệm mẹ và bé. `BanHang_<năm>.xlsx`: sổ bán hàng, mỗi tháng một sheet, header gộp 2 dòng (nhóm Hàng hoá, Tiền ở dòng trên). Mỗi dòng một mặt hàng khách mua; một hoá đơn nhiều dòng cùng số HĐ. Ngay sau các dòng hàng...

| File / Table / Sheet | Type | Rows | Columns / Grain | Candidate PK | Anomalies / Data Quality Notes |
|:---|:---|---:|:---|:---|:---|
| `BanHang_2025.xlsx` -> `[T05-2025]` | Excel Sheet | 2,212 | Worksheet Rows (0 cols) | `None` | Normal Excel layout |
| `BanHang_2025.xlsx` -> `[T06-2025]` | Excel Sheet | 2,215 | Worksheet Rows (0 cols) | `None` | Normal Excel layout |
| `BanHang_2025.xlsx` -> `[T07-2025]` | Excel Sheet | 2,350 | Worksheet Rows (0 cols) | `None` | Normal Excel layout |
| `BanHang_2025.xlsx` -> `[T08-2025]` | Excel Sheet | 2,286 | Worksheet Rows (0 cols) | `None` | Normal Excel layout |
| `BanHang_2025.xlsx` -> `[T09-2025]` | Excel Sheet | 2,073 | Worksheet Rows (0 cols) | `None` | Normal Excel layout |
| `BanHang_2025.xlsx` -> `[T10-2025]` | Excel Sheet | 2,435 | Worksheet Rows (0 cols) | `None` | Normal Excel layout |
| `BanHang_2025.xlsx` -> `[T11-2025]` | Excel Sheet | 2,221 | Worksheet Rows (0 cols) | `None` | Normal Excel layout |
| `BanHang_2025.xlsx` -> `[T12-2025]` | Excel Sheet | 2,274 | Worksheet Rows (0 cols) | `None` | Normal Excel layout |
| `BanHang_2026.xlsx` -> `[T01-2026]` | Excel Sheet | 2,258 | Worksheet Rows (0 cols) | `None` | Normal Excel layout |
| `BanHang_2026.xlsx` -> `[T02-2026]` | Excel Sheet | 2,598 | Worksheet Rows (0 cols) | `None` | Normal Excel layout |
| `BanHang_2026.xlsx` -> `[T03-2026]` | Excel Sheet | 2,345 | Worksheet Rows (0 cols) | `None` | Normal Excel layout |
| `BanHang_2026.xlsx` -> `[T04-2026]` | Excel Sheet | 2,232 | Worksheet Rows (0 cols) | `None` | Normal Excel layout |
| `BanHang_2026.xlsx` -> `[T05-2026]` | Excel Sheet | 2,451 | Worksheet Rows (0 cols) | `None` | Normal Excel layout |
| `BanHang_2026.xlsx` -> `[T06-2026]` | Excel Sheet | 2,252 | Worksheet Rows (0 cols) | `None` | Normal Excel layout |
| `QuanLy.xlsx` -> `[DanhMuc]` | Excel Sheet | 78 | Transaction / Reference Entity (7 cols) | `Tên hàng` | Normal Excel layout |
| `QuanLy.xlsx` -> `[KhachHang]` | Excel Sheet | 421 | Transaction / Reference Entity (5 cols) | `Tên KH, SĐT` | Normal Excel layout |
| `QuanLy.xlsx` -> `[NhapHang]` | Excel Sheet | 1,504 | Transaction / Reference Entity (9 cols) | `None` | Normal Excel layout |
| `QuanLy.xlsx` -> `[KhuyenMai]` | Excel Sheet | 11 | Transaction / Reference Entity (4 cols) | `Chương trình, Hàng áp dụng, Từ ngày, Đến ngày` | Normal Excel layout |

### Store `dev_014` (12,399 raw rows)
> **Domain Summary:** # Dữ liệu dev_014 Cửa hàng điện thoại gửi các sổ tự ghi trên Excel (mục File): sổ bán hàng (sheet `Ghi tắt` và mỗi tháng một sheet) và các sổ phụ: sổ thu máy cũ một file; sổ nợ, sổ góp, sổ bảo hành chung một file, mỗi sổ một sheet. Các sổ nối với nha...

| File / Table / Sheet | Type | Rows | Columns / Grain | Candidate PK | Anomalies / Data Quality Notes |
|:---|:---|---:|:---|:---|:---|
| `SoBanHang.xlsx` -> `[Ghi tắt]` | Excel Sheet | 60 | Worksheet Rows (0 cols) | `None` | Installment notes, trade-in records |
| `SoBanHang.xlsx` -> `[T7-2025]` | Excel Sheet | 638 | Worksheet Rows (0 cols) | `None` | Installment notes, trade-in records |
| `SoBanHang.xlsx` -> `[T8-2025]` | Excel Sheet | 719 | Worksheet Rows (0 cols) | `None` | Installment notes, trade-in records |
| `SoBanHang.xlsx` -> `[T9-2025]` | Excel Sheet | 627 | Worksheet Rows (0 cols) | `None` | Installment notes, trade-in records |
| `SoBanHang.xlsx` -> `[T10-2025]` | Excel Sheet | 631 | Worksheet Rows (0 cols) | `None` | Installment notes, trade-in records |
| `SoBanHang.xlsx` -> `[T11-2025]` | Excel Sheet | 694 | Worksheet Rows (0 cols) | `None` | Installment notes, trade-in records |
| `SoBanHang.xlsx` -> `[T12-2025]` | Excel Sheet | 685 | Worksheet Rows (0 cols) | `None` | Installment notes, trade-in records |
| `SoBanHang.xlsx` -> `[T1-2026]` | Excel Sheet | 718 | Worksheet Rows (0 cols) | `None` | Installment notes, trade-in records |
| `SoBanHang.xlsx` -> `[T2-2026]` | Excel Sheet | 847 | Worksheet Rows (0 cols) | `None` | Installment notes, trade-in records |
| `SoBanHang.xlsx` -> `[T3-2026]` | Excel Sheet | 638 | Worksheet Rows (0 cols) | `None` | Installment notes, trade-in records |
| `SoBanHang.xlsx` -> `[T4-2026]` | Excel Sheet | 642 | Worksheet Rows (0 cols) | `None` | Installment notes, trade-in records |
| `SoBanHang.xlsx` -> `[T5-2026]` | Excel Sheet | 738 | Worksheet Rows (0 cols) | `None` | Installment notes, trade-in records |
| `SoBanHang.xlsx` -> `[T6-2026]` | Excel Sheet | 653 | Worksheet Rows (0 cols) | `None` | Installment notes, trade-in records |
| `SoBanHang.xlsx` -> `[T7-2026]` | Excel Sheet | 738 | Worksheet Rows (0 cols) | `None` | Installment notes, trade-in records |
| `SoBanHang.xlsx` -> `[T8-2026]` | Excel Sheet | 685 | Worksheet Rows (0 cols) | `None` | Installment notes, trade-in records |
| `SoBanHang.xlsx` -> `[T9-2026]` | Excel Sheet | 698 | Worksheet Rows (0 cols) | `None` | Installment notes, trade-in records |
| `SoNo.xlsx` -> `[Sổ nợ]` | Excel Sheet | 338 | Worksheet Rows (0 cols) | `None` | Installment notes, trade-in records |
| `SoNo.xlsx` -> `[Trả góp]` | Excel Sheet | 1,156 | Worksheet Rows (0 cols) | `None` | Installment notes, trade-in records |
| `SoNo.xlsx` -> `[Bảo hành]` | Excel Sheet | 193 | Worksheet Rows (0 cols) | `None` | Installment notes, trade-in records |
| `ThuMayCu.xlsx` -> `[Sheet1]` | Excel Sheet | 301 | Transaction / Reference Entity (8 cols) | `IMEI, Trừ vào (STT sổ bán)` | Installment notes, trade-in records |

---

## 3. Train Data Catalog Summary (30 Stores)

| Store ID | Files Count | Tables / Sheets | Total Rows | File Types | Business Archetype | Key Anomalies Detected |
|:---|---:|---:|---:|:---|:---|:---|
| **biz_101** | 2 | 1 | 56,502 | `.csv, .sqlite` | SQLite POS Database | Empty ghost file pos.sqlite in biz_101 |
| **biz_102** | 2 | 19 | 86,125 | `.xlsx` | Partitioned Sales & Orders | Monthly file partitions |
| **biz_103** | 2 | 17 | 45,660 | `.xlsx` | Partitioned Sales & Orders | Monthly file partitions |
| **biz_104** | 2 | 2 | 62,898 | `.xlsx` | Partitioned Sales & Orders | Monthly file partitions |
| **biz_105** | 6 | 21 | 141,786 | `.xlsx` | Sales Journal (Sổ Bán Hàng) | Handwritten format / blank continuation |
| **biz_106** | 10 | 10 | 289,369 | `.xlsx` | Flat Transaction Export | None |
| **biz_107** | 1 | 1 | 43,606 | `.xlsx` | Sales Journal (Sổ Bán Hàng) | Handwritten format / blank continuation |
| **biz_108** | 7 | 7 | 113,703 | `.xlsx` | Flat Transaction Export | None |
| **biz_109** | 2 | 9 | 156,635 | `.xlsx` | Flat Transaction Export | None |
| **biz_110** | 1 | 1 | 29,318 | `.csv` | Flat Transaction Export | None |
| **biz_111** | 5 | 5 | 239,504 | `.csv` | Relational CSV Schema | Multi-file relational keys |
| **biz_112** | 3 | 17 | 113,440 | `.xlsx` | Relational CSV Schema | Multi-file relational keys |
| **biz_113** | 1 | 1 | 32,995 | `.xlsx` | Sales Journal (Sổ Bán Hàng) | Handwritten format / blank continuation |
| **biz_114** | 1 | 1 | 26,120 | `.csv` | Flat Transaction Export | None |
| **biz_115** | 4 | 19 | 55,981 | `.xlsx` | Relational CSV Schema | Multi-file relational keys |
| **biz_116** | 1 | 4 | 79,121 | `.xlsx` | Flat Transaction Export | None |
| **biz_117** | 7 | 23 | 66,326 | `.xlsx` | Sales Journal (Sổ Bán Hàng) | Handwritten format / blank continuation |
| **biz_118** | 4 | 23 | 92,257 | `.xlsx` | Relational CSV Schema | Multi-file relational keys |
| **biz_119** | 10 | 28 | 172,597 | `.xlsx` | Flat Transaction Export | None |
| **biz_120** | 10 | 27 | 240,729 | `.xlsx` | Flat Transaction Export | None |
| **biz_121** | 2 | 7 | 172,148 | `.xlsx` | Partitioned Sales & Orders | Monthly file partitions |
| **biz_122** | 9 | 26 | 214,370 | `.xlsx` | Partitioned Sales & Orders | Monthly file partitions |
| **biz_123** | 1 | 17 | 268,911 | `.sqlite` | SQLite POS Database | 17 POS tables |
| **biz_124** | 13 | 13 | 305,990 | `.xlsx, .csv` | Flat Transaction Export | None |
| **biz_125** | 1 | 1 | 79,053 | `.csv` | Flat Transaction Export | None |
| **biz_126** | 1 | 1 | 66,430 | `.xlsx` | Sales Journal (Sổ Bán Hàng) | Handwritten format / blank continuation |
| **biz_127** | 5 | 5 | 198,805 | `.csv` | Relational CSV Schema | Multi-file relational keys |
| **biz_128** | 8 | 25 | 152,284 | `.xlsx` | Flat Transaction Export | None |
| **biz_129** | 5 | 5 | 222,336 | `.csv` | Relational CSV Schema | Multi-file relational keys |
| **biz_130** | 3 | 3 | 172,600 | `.xlsx` | Relational CSV Schema | Multi-file relational keys |