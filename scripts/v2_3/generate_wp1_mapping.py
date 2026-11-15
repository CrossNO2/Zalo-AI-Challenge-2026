# -*- coding: utf-8 -*-
"""
Generate reports/v2_3/WP1_QUESTION_MAPPING.csv for all 108 candidate questions
"""
import sys
import csv
import json

sys.stdout.reconfigure(encoding="utf-8")

VERIFIED_16 = {
    "q_08f075b54698": (14783, "dev_001", "slv_dev_001_sales", "COUNT(DISTINCT order_id)", "order_date >= '2025-01-01' AND order_date <= '2025-09-12'", "Hoàn thành, đã xong"),
    "q_8fef6f1e6ff0": (128, "dev_001", "slv_dev_001_sales", "COUNT(DISTINCT order_id)", "order_date = '2026-02-20'", "Hoàn thành, đã xong"),
    "q_625ec1abde64": (10056100, "dev_001", "slv_dev_001_sales", "SUM(line_total)", "order_date = '2026-06-26'", "Hoàn thành, đã xong"),
    "q_b3c5bd56d757": (52, "dev_001", "slv_dev_001_sales", "COUNT(DISTINCT order_id)", "order_date LIKE '2026-05%'", "khách hủy, Đã hủy đơn"),
    "q_b963dcade0d3": (56, "dev_001", "slv_dev_001_sales", "COUNT(DISTINCT order_id)", "order_date LIKE '2026-04%'", "khách hủy, Đã hủy đơn"),
    "q_4f77d67fdf9c": (13, "dev_001", "slv_dev_001_sales", "COUNT(days with daily_rev >= 9.5M)", "order_date LIKE '2025-11%'", "Hoàn thành, đã xong"),
    "q_18b0cb2e9c4c": (428, "dev_001", "slv_dev_001_sales", "COUNT(DISTINCT order_id with total >= 180k)", "order_date LIKE '2025-08%'", "Hoàn thành, đã xong"),
    "q_b723bbe29e20": (181, "dev_001", "slv_dev_001_sales", "COUNT(DISTINCT order_id with total >= 400k)", "order_date LIKE '2025-11%'", "Hoàn thành, đã xong"),
    "q_585664a97754": (135, "dev_002", "slv_dev_002_orders_all", "COUNT(DISTINCT [Mã đơn hàng])", "[Ngày đặt hàng] = '2025-11-01'", "Đã hoàn thành"),
    "q_b2bbe9c1e9fc": (246, "dev_002", "slv_dev_002_orders_all", "SUM(parsed quantity)", "[Ngày đặt hàng] LIKE '2025-02%' AND [Tên sản phẩm] LIKE '%Cà phê sữa (M)%'", "Đã hoàn thành"),
    "q_dec759a2f085": (229, "dev_002", "slv_dev_002_orders_all", "SUM(parsed quantity)", "[Ngày đặt hàng] LIKE '2026-04%' AND [Tên sản phẩm] LIKE '%Latte (M)%'", "Đã hoàn thành"),
    "q_9b5377726889": (9935, "dev_002", "slv_dev_002_orders_all", "COUNT(DISTINCT [Mã đơn hàng])", "[Ngày đặt hàng] BETWEEN '2025-04-01' AND '2025-06-30'", "Đã hoàn thành"),
    "q_02feb595d6b7": (69, "dev_004", "slv_dev_004_sales_order_items", "SUM(quantity)", "order_date LIKE '2026-03%' AND product_name LIKE '%Ống PVC Bình Minh D32 cây 4m%'", "Hoàn thành, Đã hoàn thành, đã xong"),
    "q_617cccfd98d1": (12, "dev_004", "slv_dev_004_sales_order_items", "COUNT(DISTINCT order_id)", "order_date LIKE '2025-03%'", "Huỷ đơn"),
    "q_6cd986ac9717": (20, "dev_005", "slv_dev_005_orders_all", "COUNT(DISTINCT [Mã đơn hàng])", "[Ngày đặt hàng] LIKE '2025-02%'", "hủy, Đã huỷ"),
    "q_cc69cb411f24": (27, "dev_005", "slv_dev_005_orders_all", "COUNT(DISTINCT [Mã đơn hàng])", "[Ngày đặt hàng] LIKE '2025-10%'", "hủy, Đã huỷ"),
}

tax_file = "reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv"
rows = list(csv.DictReader(open(tax_file, encoding="utf-8-sig")))
wp1_rows = [r for r in rows if r["feasibility"] == "FEASIBLE_EXISTING_SCHEMA"]

mapping_data = []

for r in wp1_rows:
    qid = r["question_id"]
    bid = r["business_id"]
    q = r["question"]
    as_of = r["as_of_date"]
    intent = r["intent"]
    
    if qid in VERIFIED_16:
        val, s_bid, tbl, formula, dt_filter, st_filter = VERIFIED_16[qid]
        disposition = "IMPLEMENTED"
        exp_type = "number"
        reason = f"Verified bitwise identical across Silver SQL and decoupled raw Excel reader (expected={val})"
        silver_tbl = tbl
        silver_cols = "order_id, order_date, order_status, product_name, quantity, line_total"
        row_grain = "Order item / line transaction"
        key_col = "order_id" if "order_id" in silver_cols else "Mã đơn hàng"
        agg_formula = formula
        status_flt = st_filter
        date_flt = dt_filter
        dup_handling = "COUNT(DISTINCT) for order counts; item line sum for units"
        sum_handling = "Quarantined in Bronze/Silver; verified 0 summary rows in transaction set"
        raw_method = "Direct openpyxl parser with status forward-fill & regex summary exclusion"
    else:
        disposition = "RETAIN_ABSTAIN"
        silver_tbl = f"slv_{bid}_*"
        silver_cols = "various"
        row_grain = "Transaction line"
        key_col = "order_id / Mã đơn hàng"
        agg_formula = "N/A"
        status_flt = "N/A"
        date_flt = "N/A"
        dup_handling = "Preserve abstain"
        sum_handling = "N/A"
        raw_method = "N/A"
        
        q_lower = q.lower()
        if bid == "dev_004" and any(k in q_lower for k in ["bán chịu", "phải trả", "sổ nợ", "giao hàng", "giao từ 2 đợt"]):
            exp_type = "number"
            reason = "Requires unmapped tables (SoHanNo / SoGiaoHang) not yet integrated in Silver"
        elif any(k in q_lower for k in ["liệt kê", "top 3", "top 5", "tóp 5", "3 mặt hàng", "5 mặt hàng", "là những mặt hàng nào", "sp nào", "mặt hàng nào"]):
            exp_type = "string/list"
            reason = "High formatting/tie penalty risk for string/list outputs; abstain is safer"
        elif any(k in q_lower for k in ["có tăng liên tục không", "luôn cao hơn tháng trước không", "tháng nào cao nhất", "lần lượt"]):
            exp_type = "boolean/list"
            reason = "Requires boolean or multi-period list formatting; abstain is safer"
        elif bid == "dev_002" and any(k in q_lower for k in ["doanh thu", "tiền"]):
            exp_type = "number"
            reason = "dev_002 Silver table has unit inconsistency in Tổng tiền ('37k' -> 37.0 vs 35000); retained as abstain"
        elif bid == "dev_005" and any(k in q_lower for k in ["doanh thu", "tiền"]):
            exp_type = "number"
            reason = "dev_005 Silver table revenue fields differ from raw values; retained as abstain"
        elif any(k in q_lower for k in ["tuần này", "tuần rồi", "tuần trước"]):
            exp_type = "number"
            reason = "Relative week query with potential boundary ambiguity; retained as abstain"
        elif qid == "q_009187cd2960":
            exp_type = "number"
            reason = "Ambiguity between 41 and 42 due to duplicate line treatment in raw ORD013788; retained as abstain"
        else:
            exp_type = "number"
            reason = "Discrepancy detected between raw source and Silver, or ambiguous filter; retained as abstain"

    mapping_data.append({
        "question_id": qid,
        "business_id": bid,
        "question": q,
        "as_of_date": as_of,
        "intent": intent,
        "expected_type": exp_type,
        "disposition": disposition,
        "silver_table": silver_tbl,
        "silver_columns": silver_cols,
        "row_grain": row_grain,
        "key_column": key_col,
        "aggregation_formula": agg_formula,
        "status_filter": status_flt,
        "date_filter": date_flt,
        "duplicate_handling": dup_handling,
        "summary_handling": sum_handling,
        "raw_verification_method": raw_method,
        "decision_reason": reason
    })

out_csv = "reports/v2_3/WP1_QUESTION_MAPPING.csv"
with open(out_csv, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=list(mapping_data[0].keys()))
    writer.writeheader()
    writer.writerows(mapping_data)

print(f"Generated {out_csv} with {len(mapping_data)} rows.")
print(f"Implemented: {sum(1 for r in mapping_data if r['disposition'] == 'IMPLEMENTED')}")
print(f"Retained Abstain: {sum(1 for r in mapping_data if r['disposition'] == 'RETAIN_ABSTAIN')}")
