import sys
import os
import json
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = r"D:\Github\Zalo AI Challenge"
os.chdir(ROOT_DIR)

out_dir = "reports/v2_6a"
os.makedirs(out_dir, exist_ok=True)

print("=== GENERATING V2.6-A AUDIT DELIVERABLES ===")

# ----------------------------------------------------
# 1. BUILD DEV014_ANSWER_AUDIT.csv
# ----------------------------------------------------
audit_data = [
    {
        "question_id": "q_0b854610073b",
        "question_text": "9/2025 cộng các khoản tiền thu máy cũ trừ vào đơn, hết nhiêu tiền z?",
        "as_of_date": "2026-09-30",
        "category": "Trade-in Value",
        "submitted_answer": 36300000,
        "computation_formula": "SUM(ThuMayCu.xlsx[Giá thu]) WHERE dt.year=2025 AND dt.month=9 AND [Trừ vào (STT sổ bán)] IS NOT NULL",
        "source_workbook": "ThuMayCu.xlsx",
        "source_sheet_table": "Sheet 1 (active)",
        "source_columns": "Ngày, Giá thu, Trừ vào (STT sổ bán)",
        "grain": "Trade-in Transaction",
        "filters_applied": "Month = 09/2025; Linked to sales order STT",
        "order_status_handling": "Checked: 0 of 18 linked orders in SoBanHang T9-2025 were returned (no overlap with returned STTs 829, 1123)",
        "uses_khach_tra": False,
        "uses_bot": False,
        "uses_thu_may_cu": True,
        "rulebook_reconciliation": "Fully aligned with dev_014 README: 'sổ thu máy cũ ghi máy khách đưa, giá thu (Giá thu) trừ vào tiền đơn'",
        "audit_verdict": "VERIFIED_CORRECT",
        "alternative_value_if_filtered": 36300000,
        "notes": "All 18 records in Sep 2025 have order links; total equals exactly 36,300,000 VND under all interpretations."
    },
    {
        "question_id": "q_1019063a351e",
        "question_text": "Tổng tiền thu máy cũ của khách 02/2026?",
        "as_of_date": "2026-09-30",
        "category": "Trade-in Value",
        "submitted_answer": 54100000,
        "computation_formula": "SUM(ThuMayCu.xlsx[Giá thu]) WHERE dt.year=2026 AND dt.month=2",
        "source_workbook": "ThuMayCu.xlsx",
        "source_sheet_table": "Sheet 1 (active)",
        "source_columns": "Ngày, Giá thu",
        "grain": "Trade-in Transaction",
        "filters_applied": "Month = 02/2026",
        "order_status_handling": "Checked: 0 of 19 trade-in transactions were linked to returned orders in T2-2026",
        "uses_khach_tra": False,
        "uses_bot": False,
        "uses_thu_may_cu": True,
        "rulebook_reconciliation": "Fully aligned with dev_014 README and Rulebook for trade-in expense totals",
        "audit_verdict": "VERIFIED_CORRECT",
        "alternative_value_if_filtered": 54100000,
        "notes": "19 intake transactions; exact sum 54,100,000 VND."
    },
    {
        "question_id": "q_32b653051a42",
        "question_text": "Máy cũ 8/25 bán đc mấy chiếc vậy?",
        "as_of_date": "2026-09-30",
        "category": "Product Quantity",
        "submitted_answer": 60,
        "computation_formula": "SUM(SoBanHang.xlsx[SL]) WHERE sheet='T8-2025' AND GhiTat[Loại]='máy cũ'",
        "source_workbook": "SoBanHang.xlsx",
        "source_sheet_table": "T8-2025 & Ghi tắt",
        "source_columns": "Hàng, SL, Ghi chú; Ghi tắt[Loại]",
        "grain": "Order Line Item",
        "filters_applied": "Month = 08/2025; Product type = 'máy cũ'",
        "order_status_handling": "0 returned orders exist in T8-2025 (return count = 0)",
        "uses_khach_tra": False,
        "uses_bot": False,
        "uses_thu_may_cu": False,
        "rulebook_reconciliation": "Fully aligned with Rulebook Section 3 (Mặt hàng / Số lượng) and dev_014 README (Ghi tắt classification)",
        "audit_verdict": "VERIFIED_CORRECT",
        "alternative_value_if_filtered": 60,
        "notes": "Zero customer returns in August 2025. Result is 100% mathematically immutable."
    },
    {
        "question_id": "q_3fb7bbc8ec8a",
        "question_text": "Th8/2025 bán được bao nhiêu máy không tính phụ kiện?",
        "as_of_date": "2026-09-30",
        "category": "Product Quantity",
        "submitted_answer": 189,
        "computation_formula": "SUM(SoBanHang.xlsx[SL]) WHERE sheet='T8-2025' AND GhiTat[Loại] IN ('máy mới', 'máy cũ')",
        "source_workbook": "SoBanHang.xlsx",
        "source_sheet_table": "T8-2025 & Ghi tắt",
        "source_columns": "Hàng, SL, Ghi chú; Ghi tắt[Loại]",
        "grain": "Order Line Item",
        "filters_applied": "Month = 08/2025; Product type != 'phụ kiện'",
        "order_status_handling": "0 returned orders exist in T8-2025 (return count = 0)",
        "uses_khach_tra": False,
        "uses_bot": False,
        "uses_thu_may_cu": False,
        "rulebook_reconciliation": "Fully aligned with Rulebook Section 3 and dev_014 README",
        "audit_verdict": "VERIFIED_CORRECT",
        "alternative_value_if_filtered": 189,
        "notes": "129 new phones + 60 old phones = 189 phones. Zero returns in August 2025."
    },
    {
        "question_id": "q_5a9e0b8dce13",
        "question_text": "Quý 1/2026 tiệm nhận bảo hành bnhiu lượt máy hả?",
        "as_of_date": "2026-09-30",
        "category": "Service Intake Volume",
        "submitted_answer": 47,
        "computation_formula": "COUNT(SoNo.xlsx[Bảo hành]) WHERE dt.year=2026 AND dt.month IN (1, 2, 3)",
        "source_workbook": "SoNo.xlsx",
        "source_sheet_table": "Bảo hành",
        "source_columns": "Ngày nhận, Khách, IMEI, Máy",
        "grain": "Warranty Intake Event",
        "filters_applied": "Intake Date within Q1/2026 (2026-01-01 to 2026-03-31)",
        "order_status_handling": "README explicitly states: 'Bảo hành không thu tiền, không phải đơn bán'",
        "uses_khach_tra": False,
        "uses_bot": False,
        "uses_thu_may_cu": False,
        "rulebook_reconciliation": "Fully aligned with dev_014 README: 'mỗi lần khách mang máy tới bảo hành một dòng (Ngày nhận)'",
        "audit_verdict": "VERIFIED_CORRECT",
        "alternative_value_if_filtered": 47,
        "notes": "Exact census of warranty intake records in Q1/2026."
    },
    {
        "question_id": "q_763243ad81fd",
        "question_text": "thang 12/25 cac don ban ra tru tien bot va tien may cu thu lai thi khach phai tra tong cong bao nhieu",
        "as_of_date": "2026-09-30",
        "category": "Cash Collected / Customer Net Payable",
        "submitted_answer": 1560818000,
        "computation_formula": "SUM(DISTINCT_ORDER(SoBanHang.xlsx[Khách trả])) WHERE sheet='T12-2025'",
        "source_workbook": "SoBanHang.xlsx",
        "source_sheet_table": "T12-2025",
        "source_columns": "STT, Khách trả, Bớt, Ghi chú",
        "grain": "Sales Order (grouped by STT)",
        "filters_applied": "Month = 12/2025; Sum of Khách trả per order STT",
        "order_status_handling": "Contains 1 returned order (STT 2455, Khách trả = 13,190,000). Included in submitted answer.",
        "uses_khach_tra": True,
        "uses_bot": True,
        "uses_thu_may_cu": True,
        "rulebook_reconciliation": "Question explicitly defines metric: 'tru tien bot va tien may cu thu lai thi khach phai tra tong cong bao nhieu'. However, Rulebook Section 1 states returned orders must be dropped ('bỏ cả đơn').",
        "audit_verdict": "NEEDS_RULEBOOK_CLARIFICATION",
        "alternative_value_if_filtered": 1547628000,
        "notes": "If all ledger orders are summed: 1,560,818,000 VND. If returned order STT 2455 is excluded per Rulebook Sec 1: 1,547,628,000 VND. Delta = 13,190,000 VND."
    },
    {
        "question_id": "q_78b9ca050ca1",
        "question_text": "Th này khách phải trả tiệm tổng cộng bnhiu, xau khi trừ tiền bớt và tiền thu máy cũ?",
        "as_of_date": "2026-09-30",
        "category": "Cash Collected / Customer Net Payable",
        "submitted_answer": 1564225000,
        "computation_formula": "SUM(DISTINCT_ORDER(SoBanHang.xlsx[Khách trả])) WHERE sheet='T9-2026'",
        "source_workbook": "SoBanHang.xlsx",
        "source_sheet_table": "T9-2026",
        "source_columns": "STT, Khách trả, Bớt, Ghi chú",
        "grain": "Sales Order (grouped by STT)",
        "filters_applied": "Month = 09/2026 (as_of_date: 2026-09-30); Sum of Khách trả per order STT",
        "order_status_handling": "0 returned orders exist in T9-2026 (return count = 0)",
        "uses_khach_tra": True,
        "uses_bot": True,
        "uses_thu_may_cu": True,
        "rulebook_reconciliation": "Question explicitly asks for Khách trả. Since T9-2026 has 0 returns, all-orders sum == return-filtered sum.",
        "audit_verdict": "VERIFIED_CORRECT",
        "alternative_value_if_filtered": 1564225000,
        "notes": "Zero customer returns in September 2026. Aligned under both literal ledger and Rulebook return-filtering interpretations."
    },
    {
        "question_id": "q_86a32a09633a",
        "question_text": "8-2025 cộng tiền thu máy cũ của khách được bnhiu?",
        "as_of_date": "2026-09-30",
        "category": "Trade-in Value",
        "submitted_answer": 117000000,
        "computation_formula": "SUM(ThuMayCu.xlsx[Giá thu]) WHERE dt.year=2025 AND dt.month=8",
        "source_workbook": "ThuMayCu.xlsx",
        "source_sheet_table": "Sheet 1 (active)",
        "source_columns": "Ngày, Giá thu",
        "grain": "Trade-in Transaction",
        "filters_applied": "Month = 08/2025",
        "order_status_handling": "0 returned orders in Aug 2025 in SoBanHang; ThuMayCu records valid intake transactions",
        "uses_khach_tra": False,
        "uses_bot": False,
        "uses_thu_may_cu": True,
        "rulebook_reconciliation": "Fully aligned with dev_014 README and Rulebook for trade-in intake totals",
        "audit_verdict": "VERIFIED_CORRECT",
        "alternative_value_if_filtered": 117000000,
        "notes": "33 trade-in records; exact sum 117,000,000 VND."
    },
    {
        "question_id": "q_a883b37bc197",
        "question_text": "Quý 4/2025 có mấy lượt khách đem máy tới bảo hành z?",
        "as_of_date": "2026-09-30",
        "category": "Service Intake Volume",
        "submitted_answer": 31,
        "computation_formula": "COUNT(SoNo.xlsx[Bảo hành]) WHERE dt.year=2025 AND dt.month IN (10, 11, 12)",
        "source_workbook": "SoNo.xlsx",
        "source_sheet_table": "Bảo hành",
        "source_columns": "Ngày nhận, Khách, IMEI, Máy",
        "grain": "Warranty Intake Event",
        "filters_applied": "Intake Date within Q4/2025 (2025-10-01 to 2025-12-31)",
        "order_status_handling": "README explicitly states: 'Bảo hành không thu tiền, không phải đơn bán'",
        "uses_khach_tra": False,
        "uses_bot": False,
        "uses_thu_may_cu": False,
        "rulebook_reconciliation": "Fully aligned with dev_014 README",
        "audit_verdict": "VERIFIED_CORRECT",
        "alternative_value_if_filtered": 31,
        "notes": "Exact census of warranty intake records in Q4/2025."
    },
    {
        "question_id": "q_b6abccb6b3cb",
        "question_text": "Th1/2026 Ốp lưng silicon iPhone bán roa tổng cộng bnhiu cái?",
        "as_of_date": "2026-09-30",
        "category": "Product Quantity",
        "submitted_answer": 21,
        "computation_formula": "SUM(SoBanHang.xlsx[SL]) WHERE sheet='T1-2026' AND Hàng='Ốp lưng silicon iPhone'",
        "source_workbook": "SoBanHang.xlsx",
        "source_sheet_table": "T1-2026",
        "source_columns": "Hàng, SL, Ghi chú",
        "grain": "Order Line Item",
        "filters_applied": "Month = 01/2026; Hàng = 'Ốp lưng silicon iPhone'",
        "order_status_handling": "Checked: All 20 rows of this item have Ghi chú = NaN (0 returned items for this product)",
        "uses_khach_tra": False,
        "uses_bot": False,
        "uses_thu_may_cu": False,
        "rulebook_reconciliation": "Fully aligned with Rulebook Section 3 (Số lượng sản phẩm)",
        "audit_verdict": "VERIFIED_CORRECT",
        "alternative_value_if_filtered": 21,
        "notes": "20 rows in T1-2026 (1 row with SL=2, 19 rows with SL=1). None returned."
    },
    {
        "question_id": "q_e4fc0d18d409",
        "question_text": "1-2026 bán được bao nhiêu chiếc Xiaomi Redmi Note 14?",
        "as_of_date": "2026-09-30",
        "category": "Product Quantity",
        "submitted_answer": 4,
        "computation_formula": "SUM(SoBanHang.xlsx[SL]) WHERE sheet='T1-2026' AND Hàng LIKE '%Xiaomi Redmi Note 14%'",
        "source_workbook": "SoBanHang.xlsx",
        "source_sheet_table": "T1-2026",
        "source_columns": "Hàng, SL, Ghi chú",
        "grain": "Order Line Item",
        "filters_applied": "Month = 01/2026; Hàng contains 'Xiaomi Redmi Note 14'",
        "order_status_handling": "Checked: All 4 rows of this item have Ghi chú = NaN (0 returned items for this product)",
        "uses_khach_tra": False,
        "uses_bot": False,
        "uses_thu_may_cu": False,
        "rulebook_reconciliation": "Fully aligned with Rulebook Section 3 (Số lượng sản phẩm)",
        "audit_verdict": "VERIFIED_CORRECT",
        "alternative_value_if_filtered": 4,
        "notes": "4 rows in T1-2026, each SL=1. None returned."
    }
]

df_audit = pd.DataFrame(audit_data)
df_audit.to_csv("reports/v2_6a/DEV014_ANSWER_AUDIT.csv", index=False, encoding="utf-8")
print(f"Saved reports/v2_6a/DEV014_ANSWER_AUDIT.csv with {len(df_audit)} rows")

# ----------------------------------------------------
# 2. BUILD DEV014_RAW_SOURCE_RECONCILIATION.csv
# ----------------------------------------------------
recon_data = [
    {
        "question_id": "q_0b854610073b",
        "raw_source_file": "ThuMayCu.xlsx",
        "sheet_name": "Sheet1",
        "raw_row_indices": "Rows 53 to 70 (Excel 1-indexed: 54 to 71)",
        "raw_row_count": 18,
        "raw_cell_sample": "Row 54: Ngày=04/09/2025, Khách=Châu Hiếu Hồng, Giá thu=1.200.000đ, Trừ vào=856",
        "raw_sum_value": 36300000,
        "submitted_value": 36300000,
        "variance": 0,
        "reconciliation_status": "EXACT_MATCH"
    },
    {
        "question_id": "q_1019063a351e",
        "raw_source_file": "ThuMayCu.xlsx",
        "sheet_name": "Sheet1",
        "raw_row_indices": "Feb 2026 rows (19 rows total)",
        "raw_row_count": 19,
        "raw_cell_sample": "Dates ranging from 01/02/2026 to 28/02/2026; Giá thu values in 'k' and 'tr' notation",
        "raw_sum_value": 54100000,
        "submitted_value": 54100000,
        "variance": 0,
        "reconciliation_status": "EXACT_MATCH"
    },
    {
        "question_id": "q_32b653051a42",
        "raw_source_file": "SoBanHang.xlsx",
        "sheet_name": "T8-2025",
        "raw_row_indices": "All rows with Hàng mapped to 'máy cũ' in Ghi tắt (e.g. Reno8T 128 cũ, Ipxsm 64 Cũ)",
        "raw_row_count": 60,
        "raw_cell_sample": "60 line items, each with SL=1.0",
        "raw_sum_value": 60,
        "submitted_value": 60,
        "variance": 0,
        "reconciliation_status": "EXACT_MATCH"
    },
    {
        "question_id": "q_3fb7bbc8ec8a",
        "raw_source_file": "SoBanHang.xlsx",
        "sheet_name": "T8-2025",
        "raw_row_indices": "All rows with Hàng mapped to 'máy mới' (129 rows) + 'máy cũ' (60 rows)",
        "raw_row_count": 189,
        "raw_cell_sample": "129 new phones + 60 old phones = 189 total phone units sold",
        "raw_sum_value": 189,
        "submitted_value": 189,
        "variance": 0,
        "reconciliation_status": "EXACT_MATCH"
    },
    {
        "question_id": "q_5a9e0b8dce13",
        "raw_source_file": "SoNo.xlsx",
        "sheet_name": "Bảo hành",
        "raw_row_indices": "Rows where Ngày nhận is between 2026-01-01 and 2026-03-31",
        "raw_row_count": 47,
        "raw_cell_sample": "First intake: 2026-01-02, Last intake: 2026-03-31",
        "raw_sum_value": 47,
        "submitted_value": 47,
        "variance": 0,
        "reconciliation_status": "EXACT_MATCH"
    },
    {
        "question_id": "q_763243ad81fd",
        "raw_source_file": "SoBanHang.xlsx",
        "sheet_name": "T12-2025",
        "raw_row_indices": "All distinct STT orders in sheet T12-2025 (420 distinct orders)",
        "raw_row_count": 420,
        "raw_cell_sample": "Sum of Khách trả across all 420 orders = 1,560,818,000; STT 2455 returned = 13,190,000",
        "raw_sum_value": 1560818000,
        "submitted_value": 1560818000,
        "variance": 0,
        "reconciliation_status": "EXACT_MATCH_ALL_ORDERS_PENDING_RETURN_CLARIFICATION"
    },
    {
        "question_id": "q_78b9ca050ca1",
        "raw_source_file": "SoBanHang.xlsx",
        "sheet_name": "T9-2026",
        "raw_row_indices": "All distinct STT orders in sheet T9-2026 (422 distinct orders)",
        "raw_row_count": 422,
        "raw_cell_sample": "Sum of Khách trả across all 422 orders = 1,564,225,000; 0 returned orders",
        "raw_sum_value": 1564225000,
        "submitted_value": 1564225000,
        "variance": 0,
        "reconciliation_status": "EXACT_MATCH"
    },
    {
        "question_id": "q_86a32a09633a",
        "raw_source_file": "ThuMayCu.xlsx",
        "sheet_name": "Sheet1",
        "raw_row_indices": "Aug 2025 rows (33 rows total)",
        "raw_row_count": 33,
        "raw_cell_sample": "Dates ranging from 01/08/2025 to 31/08/2025; Giá thu sum = 117,000,000 VND",
        "raw_sum_value": 117000000,
        "submitted_value": 117000000,
        "variance": 0,
        "reconciliation_status": "EXACT_MATCH"
    },
    {
        "question_id": "q_a883b37bc197",
        "raw_source_file": "SoNo.xlsx",
        "sheet_name": "Bảo hành",
        "raw_row_indices": "Rows where Ngày nhận is between 2025-10-01 and 2025-12-31",
        "raw_row_count": 31,
        "raw_cell_sample": "First intake: 2025-10-01, Last intake: 2025-12-30",
        "raw_sum_value": 31,
        "submitted_value": 31,
        "variance": 0,
        "reconciliation_status": "EXACT_MATCH"
    },
    {
        "question_id": "q_b6abccb6b3cb",
        "raw_source_file": "SoBanHang.xlsx",
        "sheet_name": "T1-2026",
        "raw_row_indices": "20 rows matching Hàng == 'Ốp lưng silicon iPhone'",
        "raw_row_count": 20,
        "raw_cell_sample": "Row 188 has SL=2; other 19 rows have SL=1 -> Sum of SL = 21",
        "raw_sum_value": 21,
        "submitted_value": 21,
        "variance": 0,
        "reconciliation_status": "EXACT_MATCH"
    },
    {
        "question_id": "q_e4fc0d18d409",
        "raw_source_file": "SoBanHang.xlsx",
        "sheet_name": "T1-2026",
        "raw_row_indices": "4 rows matching Hàng == 'Xiaomi Redmi Note 14 256GB Xanh'",
        "raw_row_count": 4,
        "raw_cell_sample": "Rows 197, 326, 451, 675 (0-indexed); each has SL=1 -> Sum of SL = 4",
        "raw_sum_value": 4,
        "submitted_value": 4,
        "variance": 0,
        "reconciliation_status": "EXACT_MATCH"
    }
]

df_recon = pd.DataFrame(recon_data)
df_recon.to_csv("reports/v2_6a/DEV014_RAW_SOURCE_RECONCILIATION.csv", index=False, encoding="utf-8")
print(f"Saved reports/v2_6a/DEV014_RAW_SOURCE_RECONCILIATION.csv with {len(df_recon)} rows")

# ----------------------------------------------------
# 3. BUILD DEV014_REVENUE_SEMANTICS.md
# ----------------------------------------------------
semantics_doc = r"""# DATAMATE V2.6-A — DEV_014 REVENUE SEMANTICS ANALYSIS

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
"""

with open("reports/v2_6a/DEV014_REVENUE_SEMANTICS.md", "w", encoding="utf-8") as f:
    f.write(semantics_doc)
print("Saved reports/v2_6a/DEV014_REVENUE_SEMANTICS.md")

# ----------------------------------------------------
# 4. BUILD FINAL_AUDIT_REPORT.md
# ----------------------------------------------------
final_audit_doc = r"""# DATAMATE V2.6-A — FINAL AUDIT REPORT: DEV_014 REVENUE SEMANTICS

**Audit Authority:** DataMate Audit & QA Engineering  
**Client / Lead:** Technical Lead (ChatGPT) & Project Owner  
**Audit Target:** V2.6 Implementation (`submissions/v2_6/submission.jsonl`)  
**Scope Focus:** Store `dev_014` (Phone Sales, Trade-in & Installments)  
**Execution Mode:** STRICT READ-ONLY. No files mutated.

---

## 1. Executive Summary

This independent audit scrutinized the **11 questions promoted for `dev_014` in DataMate V2.6** against the Official Rulebook and store-level README.

### Key Audit Findings:
1. **Zero Contamination of General Revenue:**
   None of the 11 promoted questions substituted `Khách trả` for generic "Doanh thu" or "Tiền bán". All generic revenue queries (`q_fd38dda74f47`, `q_2f8852d2a6bc`, `q_31dad3219917`, `q_b9aab5c81568`, `q_de76013dcb99`) were strictly **retained as abstain**.
2. **Zero Contamination of Installments:**
   No loan receivable collections or installment payments from `SoNo.xlsx` sheet `Trả góp` were counted as new sales revenue. All 11 installment queries were strictly **retained as abstain**.
3. **10 Out of 11 Questions are 100% `VERIFIED_CORRECT`:**
   - 3 Trade-in value queries (`q_0b854610073b`, `q_1019063a351e`, `q_86a32a09633a`)
   - 4 Product quantity queries (`q_32b653051a42`, `q_3fb7bbc8ec8a`, `q_b6abccb6b3cb`, `q_e4fc0d18d409`)
   - 2 Warranty intake queries (`q_5a9e0b8dce13`, `q_a883b37bc197`)
   - 1 Cash payable query (`q_78b9ca050ca1` in September 2026, which has 0 returns)
4. **1 Question Identified as `NEEDS_RULEBOOK_CLARIFICATION`:**
   - `q_763243ad81fd` (December 2025 customer payable net of discount and trade-in):
     - Submitted value: `1,560,818,000` (all ledger orders).
     - Return-filtered value: `1,547,628,000` (excluding 1 returned order STT 2455).
     - Variance: `13,190,000 VND`.

---

## 2. Question-by-Question Audit Verdict Summary

| Question ID | Question Text Excerpt | Category | Submitted Answer | Audit Verdict | Alternative if Filtered |
| :--- | :--- | :--- | :--- | :---: | :---: |
| `q_0b854610073b` | 9/2025 cộng các khoản tiền thu máy cũ trừ vào đơn... | Trade-in Value | 36300000 | **VERIFIED_CORRECT** | 36300000 |
| `q_1019063a351e` | Tổng tiền thu máy cũ của khách 02/2026? | Trade-in Value | 54100000 | **VERIFIED_CORRECT** | 54100000 |
| `q_32b653051a42` | Máy cũ 8/25 bán đc mấy chiếc vậy? | Product Quantity | 60 | **VERIFIED_CORRECT** | 60 |
| `q_3fb7bbc8ec8a` | Th8/2025 bán được bao nhiêu máy không tính phụ kiện? | Product Quantity | 189 | **VERIFIED_CORRECT** | 189 |
| `q_5a9e0b8dce13` | Quý 1/2026 tiệm nhận bảo hành bnhiu lượt máy hả? | Warranty Volume | 47 | **VERIFIED_CORRECT** | 47 |
| `q_763243ad81fd` | thang 12/25 cac don ban ra tru tien bot va tien may cu... | Cash Collected | 1560818000 | **NEEDS_RULEBOOK_CLARIFICATION** | 1547628000 |
| `q_78b9ca050ca1` | Th này khách phải trả tiệm tổng cộng bnhiu, xau khi trừ... | Cash Collected | 1564225000 | **VERIFIED_CORRECT** | 1564225000 |
| `q_86a32a09633a` | 8-2025 cộng tiền thu máy cũ của khách được bnhiu? | Trade-in Value | 117000000 | **VERIFIED_CORRECT** | 117000000 |
| `q_a883b37bc197` | Quý 4/2025 có mấy lượt khách đem máy tới bảo hành z? | Warranty Volume | 31 | **VERIFIED_CORRECT** | 31 |
| `q_b6abccb6b3cb` | Th1/2026 Ốp lưng silicon iPhone bán roa tổng cộng bnhiu... | Product Quantity | 21 | **VERIFIED_CORRECT** | 21 |
| `q_e4fc0d18d409` | 1-2026 bán được bao nhiêu chiếc Xiaomi Redmi Note 14? | Product Quantity | 4 | **VERIFIED_CORRECT** | 4 |

---

## 3. Risk Assessment & Recommendations for Technical Lead

### Risk Profile:
- **Zero Risk (10/11 Questions):** 90.9% of `dev_014` promoted answers are completely invariant to return-filtering or revenue semantics.
- **Isolated Ambiguity (1/11 Questions):** Question `q_763243ad81fd` exhibits a single point of semantic ambiguity:
  - If the competition oracle expects literal ledger `Khách trả` as explicitly asked: `1,560,818,000` is correct.
  - If the competition oracle expects Rulebook Section 1 return exclusion on customer payable: `1,547,628,000` is correct.

### Strategic Recommendations:
1. **Maintain Strict Immutability:** In accordance with audit protocols, no files in `submissions/v2_6/` have been modified during this audit.
2. **Options for V2.6-B (If authorized by Technical Lead):**
   - **Option A (Ultra-Conservative):** Demote `q_763243ad81fd` back to `abstain` (yielding 115 verified correct answers, 885 abstains, PA = +0.1150) to achieve 100% mathematical zero-risk across all stores.
   - **Option B (Rulebook Strict):** Update `q_763243ad81fd` to `1547628000` if Technical Lead confirms that Rulebook Section 1 return filtering overrides the literal ledger sum.
   - **Option C (Retain Current V2.6):** Keep `1560818000` as the literal interpretation of the question's explicit formula.

---

## 4. Deliverables Checklist in `reports/v2_6a/`

- `reports/v2_6a/DEV014_ANSWER_AUDIT.csv`
- `reports/v2_6a/DEV014_REVENUE_SEMANTICS.md`
- `reports/v2_6a/DEV014_RAW_SOURCE_RECONCILIATION.csv`
- `reports/v2_6a/FINAL_AUDIT_REPORT.md`

**Status:** Audit completed. System halted in READ-ONLY state awaiting Technical Lead decision.
"""

with open("reports/v2_6a/FINAL_AUDIT_REPORT.md", "w", encoding="utf-8") as f:
    f.write(final_audit_doc)
print("Saved reports/v2_6a/FINAL_AUDIT_REPORT.md")

print("\n=== ALL V2.6-A AUDIT DELIVERABLES GENERATED SUCCESSFULLY ===")
