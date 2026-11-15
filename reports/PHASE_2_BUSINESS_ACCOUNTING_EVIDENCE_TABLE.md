# PHASE 2.1 — BUSINESS ACCOUNTING EVIDENCE TABLE

| business_id | accounting_identity_status | accounting_identity_evidence | summary_row_reconciliation_status | summary_row_evidence | return_cancellation_status | return_cancellation_evidence | overall_status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| dev_009 | PASS | TongTien = DaThu + No for completed orders; net settlement per invoice. | PASS | 540 TongNgay summary rows reconcile 100% with daily detail transaction sums. | PASS | Explicit status huy don (681) and tra hang (389) isolated; delivering included. | PASS |
| dev_001 | PASS | Line item ThanhTien = SoLuong * DonGia verified across orders. | FAIL | Contains Cong ngay and Tong cong rows that corrupt naive aggregations if unsegregated. | FAIL | Status column mixed; relative time clamping errors observed in V3.0. | FAIL |
| dev_002 | PASS | Monthly sales workbooks contain individual order lines. | PASS | No embedded summary rows in monthly detail workbooks. | FAIL | Cross-sheet order tracking lacks unified status ledger; regex overmatched Latte. | FAIL |
| dev_003 | FAIL | BaoCaoCa conflicts with BanHang_TongHop; Rulebook §1 prohibits shift cash for revenue. | FAIL | Multi-workbook reconciliation variance between cash collection and order placement. | FAIL | Cancellation records not unified across workbooks. | FAIL |
| dev_004 | FAIL | Multi-unit conversion (cây vs bó vs cuộn) causes unit mismatch in revenue. | PASS | No daily summary rows in SoBanHang.xlsx. | FAIL | Missing status values (NaN) in SoBanHang.xlsx undercount valid orders. | FAIL |
| dev_005 | FAIL | Batch tracking (DonHang_Lo) and multi-unit conversions unresolved. | PASS | No daily summary rows in monthly sheets. | FAIL | Separate return workbook not joined; partial returns not excluded. | FAIL |
| dev_006 | FAIL | Discrepancy between TongTienHang and TongThanhToan (5 regression errors in V3.0). | PASS | Relational SQLite tables have clean normalized rows without summary rows. | FAIL | Fails Slot Gate: queries contain customer groups and staff names ignored by engine. | FAIL |
| dev_007 | FAIL | Static stock approximation fails; line item prices conflict with category mappings. | PASS | No embedded summary rows in CSV tables. | FAIL | Filtering TienDo == Xong omits active orders (Dang xu ly), causing undercount. | FAIL |
| dev_008 | FAIL | Threshold filtering applied at line grain instead of order header grain. | PASS | Clean detail workbooks without summary rows. | FAIL | Temporal boundary mismatch between order date and payment date. | FAIL |
| dev_010 | FAIL | Discrepancy between don_hang.csv ThanhTien and chi_tiet_don.csv Cong. | PASS | Relational CSV tables without embedded summary rows. | FAIL | Whole-order discounts not reconciled between header and detail lines. | FAIL |
| dev_011 | FAIL | Unverified contract; not backtested on Train. | FAIL | Summary row status unverified. | FAIL | Return status unverified. | FAIL |
| dev_012 | FAIL | Heuristic 28% commission ungrounded in dataset. | FAIL | Serial date parsing anomalies cause daily revenue miscalculations. | FAIL | Full month clamping violates as_of_date boundary. | FAIL |
| dev_013 | FAIL | Unverified contract; multi-year workbooks not backtested. | FAIL | Summary row status unverified. | FAIL | Return status unverified. | FAIL |
| dev_014 | FAIL | Trade-in discount deduction in ThuMayCu.xlsx conflicts with net payable. | PASS | Clean workbooks without summary rows. | FAIL | Phone model vs accessories ambiguity in categorization. | FAIL |

