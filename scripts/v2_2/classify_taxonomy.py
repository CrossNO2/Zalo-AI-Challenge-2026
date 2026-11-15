# -*- coding: utf-8 -*-
"""
Exhaustive Taxonomy and Feasibility Classifier for all 976 Abstained Questions
Outputs: reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv
"""
import sys
import os
import json
import csv
import re
from pathlib import Path
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
SUB_FILE = REPO_ROOT / "submissions" / "v2_1" / "submission.jsonl"
Q_FILE = REPO_ROOT / "public_test" / "public_test" / "questions.jsonl"
DATA_DIR = REPO_ROOT / "public_test" / "public_test" / "data"

# 1. Load abstained questions
sub_records = {json.loads(line)["id"]: json.loads(line) for line in open(SUB_FILE, encoding="utf-8") if line.strip()}
abstained_ids = {qid for qid, obj in sub_records.items() if obj.get("type") == "abstain"}

questions = [json.loads(line) for line in open(Q_FILE, encoding="utf-8") if line.strip() and json.loads(line)["id"] in abstained_ids]

print(f"Loaded {len(questions)} abstained questions.")

# Stores already present in canonical_v2_1.db
CANONICAL_STORES = {"dev_001", "dev_002", "dev_004", "dev_005", "dev_009"}

# Missing source data rules per Rulebook & raw schema audits
KNOWN_MISSING_ATTRS = {
    ("dev_001", "gender"): "dev_001 has no gender column (Rulebook §7)",
    ("dev_001", "address"): "dev_001 has no customer address column (Rulebook §7)",
    ("dev_003", "customer_group"): "dev_003 has no customer group column (Rulebook §7 & §17)",
    ("dev_005", "gender"): "dev_005 has no gender column (Rulebook §7)",
    ("dev_013", "gender"): "dev_013 has no customer gender column (Rulebook §7)",
}

taxonomy_records = []

for q_item in questions:
    qid = q_item["id"]
    store_id = q_item.get("business_id", "unknown")
    q_text = q_item.get("question", "")
    as_of = q_item.get("as_of_date", "")
    q_lower = q_text.lower()

    # Time window detection
    time_window = "OTHER"
    if any(k in q_lower for k in ["hôm nay", "hnay", "hom nay", "hom ni", "hôm qua", "hom qua", "ngày "]):
        time_window = "DAY"
    elif any(k in q_lower for k in ["tuần này", "tuan nay", "tuần rồi", "tuan roi", "tuần trước"]):
        time_window = "WEEK"
    elif any(k in q_lower for k in ["tháng", "thang", "th "]):
        time_window = "MONTH"
    elif "quý" in q_lower or "quy" in q_lower:
        time_window = "QUARTER"
    elif "năm" in q_lower or "nam" in q_lower:
        time_window = "YEAR"

    # Intent Classification
    intent = "GENERAL_ANALYTICS"
    metric = "various"
    agg = "NONE"

    # 1. Subjective / Unanswerable
    if any(k in q_lower for k in ["thân thiện", "nhiệt tình", "đẹp nhất", "ngon nhất", "thích nhất"]):
        intent = "UNANSWERABLE_SUBJECTIVE"
        metric = "subjective_opinion"
        agg = "NONE"
    # 2. Gender / Demographics
    elif any(k in q_lower for k in ["giới tính", "nam ", "nữ ", "nam,", "nữ,", "khách nam", "khách nữ"]):
        intent = "GENDER_DEMOGRAPHICS"
        metric = "customer_gender"
        agg = "COUNT"
    # 3. Customer group
    elif any(k in q_lower for k in ["nhóm khách", "loại khách", "khách vip"]):
        intent = "CUSTOMER_GROUP"
        metric = "customer_group"
        agg = "COUNT"
    # 4. Service / Mechanic metrics (dev_012)
    elif store_id == "dev_012" and any(k in q_lower for k in ["thợ", "tho", "huê hồng", "sửa xe", "bảo hành", "sh mode", "phiếu sửa"]):
        intent = "SERVICE_COMMISSION"
        metric = "commission_or_repair"
        agg = "SUM_OR_COUNT"
    # 5. AOV (Average order value)
    elif any(k in q_lower for k in ["trung bình mỗi đơn", "trung bình mổi đơn", "bình quân 1 đơn", "trung binh moi don", "bình quân 1 phiếu"]):
        intent = "AOV"
        metric = "average_order_value"
        agg = "AVG"
    # 6. Comparison Percentage
    elif any(k in q_lower for k in ["%", "phần trăm", "phan tram", "hơn hay kém", "tăng hay giảm", "chiếm mấy %"]):
        intent = "COMPARISON_PERCENTAGE"
        metric = "percentage_change"
        agg = "RATIO"
    # 7. Shift Sales
    elif any(k in q_lower for k in ["ca sáng", "ca chiều", "ca tối", "ca 1", "ca 2", "tiền bán ca", "doanh thu ca"]):
        intent = "SHIFT_SALES"
        metric = "shift_revenue"
        agg = "SUM"
    # 8. Purchase Cost / Imports
    elif any(k in q_lower for k in ["nhập hàng", "chi nhập hàng", "đánh hàng", "mua vào", "nhà cung cấp", "ncc"]):
        intent = "PURCHASE_COST"
        metric = "import_cost"
        agg = "SUM"
    # 9. Profit
    elif any(k in q_lower for k in ["lợi nhuận", "lãi", "lời", "lãi gộp", "lãi ròng"]):
        intent = "PROFIT"
        metric = "profit"
        agg = "CALCULATED"
    # 10. Debt / Receivables / Installment
    elif any(k in q_lower for k in ["công nợ", "nợ", "trả góp", "kỳ góp", "chưa góp", "quá hạn", "sổ nợ"]):
        intent = "DEBT_RECEIVABLES"
        metric = "receivables_balance"
        agg = "SUM"
    # 11. Inventory
    elif any(k in q_lower for k in ["tồn kho", "tồn", "còn bao nhiêu", "hết hàng"]):
        intent = "INVENTORY"
        metric = "stock_level"
        agg = "CURRENT"
    # 12. Product Ranking
    elif any(k in q_lower for k in ["bán chạy nhất", "nhiều nhất", "ít nhất", "top", "mặt hàng nào", "món nào", "sp nào"]):
        intent = "PRODUCT_RANKING"
        metric = "quantity_sold"
        agg = "RANK"
    # 13. Specific Quantity Sold
    elif any(k in q_lower for k in ["bao nhiêu cây", "bao nhiêu gói", "bao nhiêu ly", "bao nhiêu hộp", "bao nhiêu chai", "bao nhiêu chiếc", "bao nhiêu lon", "mấy ly", "mấy đĩa", "mấy chiếc", "bán ra bao nhiêu"]):
        intent = "QUANTITY_SOLD"
        metric = "units_sold"
        agg = "SUM"
    # 14. Customer Count / Frequency
    elif any(k in q_lower for k in ["bao nhiêu khách", "mấy khách", "số khách", "từ 4 đơn", "khách mua"]):
        intent = "CUSTOMER_COUNT"
        metric = "customer_count"
        agg = "COUNT_DISTINCT"
    # 15. Order Count
    elif any(k in q_lower for k in ["bao nhiêu đơn", "mấy đơn", "số đơn", "tổng số đơn", "bnhiu đh", "mấy đh", "huỷ mấy đơn"]):
        intent = "ORDER_COUNT"
        metric = "order_count"
        agg = "COUNT_DISTINCT"
    # 16. Revenue / Sales
    elif any(k in q_lower for k in ["doanh thu", "tiền bán", "tổng thu", "bán được bao nhiêu tiền", "bán đc bnhiu", "thu máy cũ"]):
        intent = "REVENUE"
        metric = "revenue"
        agg = "SUM"
    # 17. Date Lookup
    elif any(k in q_lower for k in ["ngày nào", "thời điểm nào", "khi nào"]):
        intent = "DATE_LOOKUP"
        metric = "date"
        agg = "ARGMAX"
    # 18. Payment Method
    elif any(k in q_lower for k in ["tiền mặt", "chuyển khoản", "thanh toán"]):
        intent = "PAYMENT_METHOD"
        metric = "payment_amount"
        agg = "SUM"

    # Feasibility Assessment
    feasibility = "UNKNOWN"
    feasibility_evidence = ""

    # Check unanswerable / missing data
    if intent == "UNANSWERABLE_SUBJECTIVE":
        feasibility = "MISSING_SOURCE_DATA"
        feasibility_evidence = "Subjective quality question with no verifiable empirical data field"
    elif intent == "GENDER_DEMOGRAPHICS" and store_id in ["dev_001", "dev_005", "dev_013"]:
        feasibility = "MISSING_SOURCE_DATA"
        feasibility_evidence = KNOWN_MISSING_ATTRS.get((store_id, "gender"), "Missing gender column")
    elif intent == "CUSTOMER_GROUP" and store_id == "dev_003":
        feasibility = "MISSING_SOURCE_DATA"
        feasibility_evidence = KNOWN_MISSING_ATTRS.get((store_id, "customer_group"), "Missing customer group column")
    elif "địa chỉ" in q_lower and store_id == "dev_001":
        feasibility = "MISSING_SOURCE_DATA"
        feasibility_evidence = KNOWN_MISSING_ATTRS.get((store_id, "address"), "Missing customer address column")
    elif intent in ["PROFIT", "DEBT_RECEIVABLES"]:
        feasibility = "FEASIBLE_WITH_BUSINESS_RULE_CLARIFICATION"
        feasibility_evidence = f"Metric calculation for {store_id} requires boundary and formula alignment (COGS/receivables rules)"
    elif store_id in CANONICAL_STORES:
        if intent in ["REVENUE", "ORDER_COUNT", "DATE_LOOKUP", "QUANTITY_SOLD", "PRODUCT_RANKING"]:
            feasibility = "FEASIBLE_EXISTING_SCHEMA"
            feasibility_evidence = f"Store {store_id} already has clean Silver tables in canonical database"
        else:
            feasibility = "FEASIBLE_WITH_SCHEMA_MAPPING"
            feasibility_evidence = f"Store {store_id} raw tables support metric {intent}"
    elif store_id in ["dev_006", "dev_010"]:
        # Clean relational databases (sqlite / csv)
        feasibility = "FEASIBLE_WITH_SCHEMA_MAPPING"
        feasibility_evidence = f"Store {store_id} has clean relational schema with zero embedded summary rows"
    elif store_id in ["dev_007", "dev_008"]:
        # Retail with summary rows
        feasibility = "FEASIBLE_WITH_SCHEMA_MAPPING"
        feasibility_evidence = f"Store {store_id} raw tables require 'Tổng ngày' summary row segregation"
    elif store_id in ["dev_012", "dev_014"]:
        # Specialized schemas (repairs, installment)
        feasibility = "FEASIBLE_WITH_SCHEMA_MAPPING"
        feasibility_evidence = f"Store {store_id} specialized domain workbook available in raw data"
    else:
        feasibility = "FEASIBLE_WITH_SCHEMA_MAPPING"
        feasibility_evidence = f"Store {store_id} has source transaction files available"

    taxonomy_records.append({
        "question_id": qid,
        "business_id": store_id,
        "question": q_text,
        "as_of_date": as_of,
        "intent": intent,
        "metric": metric,
        "aggregation": agg,
        "time_window": time_window,
        "feasibility": feasibility,
        "feasibility_evidence": feasibility_evidence
    })

print(f"\nFinal Classification of {len(taxonomy_records)} abstained questions:")

intent_cnt = Counter(r["intent"] for r in taxonomy_records)
feas_cnt = Counter(r["feasibility"] for r in taxonomy_records)

print("\n--- Intent Breakdown ---")
for k, v in intent_cnt.most_common():
    print(f"  {k:<30}: {v}")

print("\n--- Feasibility Breakdown ---")
for k, v in feas_cnt.most_common():
    print(f"  {k:<45}: {v}")

out_csv = REPO_ROOT / "reports" / "v2_2" / "ABSTAIN_QUESTION_TAXONOMY.csv"
with open(out_csv, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=[
        "question_id", "business_id", "question", "as_of_date",
        "intent", "metric", "aggregation", "time_window",
        "feasibility", "feasibility_evidence"
    ])
    writer.writeheader()
    writer.writerows(taxonomy_records)

print(f"\nSuccessfully wrote: {out_csv}")
