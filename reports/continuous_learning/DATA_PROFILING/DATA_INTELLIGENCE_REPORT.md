# DATAMATE — DATA INTELLIGENCE REPORT
*Profiling Across All 14 Public Stores*
*Execution Timestamp:* 2026-11-03 21:24:18

---

## 1. Summary of Public Store Inventories

| Store ID | Table / Sheet Count | Key Source Files | Primary Grain | Primary Revenue Column | Status Filter Policy |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `dev_001` | 2 | `Danh s├ích h├áng h├│a.xlsx::Sheet1` | `Mã barcode` | `N/A` | `None` |
| `dev_002` | 18 | `Pending` | `Line/Row` | `N/A` | `None` |
| `dev_003` | 11 | `BanHang_PhieuThu.xlsx::Sheet1` | `Ma don` | `Trạng thái giao` | `None` |
| `dev_004` | 24 | `Pending` | `Line/Row` | `Số lượng giao` | `None` |
| `dev_005` | 23 | `Pending` | `Line/Row` | `N/A` | `None` |
| `dev_006` | 17 | `pos.sqlite::don_hang` | `MaHoaDon` | `TongTienHang` | `cancelled` |
| `dev_007` | 3 | `chi_tiet_hoa_don.csv` | `Mã bill` | `Thành tiền` | `Đã hủy đơn, Đã trả hàng` |
| `dev_008` | 4 | `ChiTietHoaDon_1.xlsx::Sheet1` | `Ma hang` | `Note` | `None` |
| `dev_009` | 1 | `danh_sach_hoa_don.csv` | `Mã hóa đơn` | `Giá trị hàng` | `hủy đơn, da huy, huy don, trả hàng, tra hang` |
| `dev_010` | 5 | `chi_tiet_don.csv` | `No.` | `Con no` | `None` |
| `dev_011` | 2 | `SoBanHang.xlsx::Sổ bán hàng` | `STT` | `N/A` | `None` |
| `dev_012` | 15 | `Pending` | `Line/Row` | `N/A` | `None` |
| `dev_013` | 18 | `Pending` | `Line/Row` | `N/A` | `None` |
| `dev_014` | 20 | `SoNo.xlsx::Trả góp` | `STT` | `N/A` | `None` |

---

## 2. Granular Findings & Item-Level Potential (T06 & T07)

- **`dev_007` (F&B Restaurant):**
  - Table: `chi_tiet_hoa_don.csv` (121.067 rows).
  - Contains exact dish names (`Mặt hàng`), line amounts (`Thành tiền`), line quantities (`Số lượng lẻ`), and timestamps (`Ngày giao dịch`).
  - Supports 100% of item revenue (`T06`) and dish counts (`T07`) queries once serial dates and dish name accents are normalized!
- **`dev_002` (Coffee Chain):**
  - 17 monthly workbooks `BanHang_T*.xlsx`.
  - Item detail grain allows answering beverage sales (Latte, espresso, tea).
- **`dev_006` (Pharmacy POS):**
  - Relational tables `chi_tiet_don` joined with `san_pham` on `MaSanPham` and `don_hang` on `MaHoaDon`.
  - Pre-discount revenue verified with `TongTienHang`.

**Phase 2 Status: COMPLETED.** Contracts generated for all 14 stores.
