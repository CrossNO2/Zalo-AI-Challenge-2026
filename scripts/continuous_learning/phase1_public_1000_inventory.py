# ==============================================================================
# PHASE 1: FULL 1,000 PUBLIC QUESTIONS INVENTORY & TAXONOMY CLASSIFIER
# File: scripts/continuous_learning/phase1_public_1000_inventory.py
# ==============================================================================
import os
import sys
import json
import csv
import re
from datetime import datetime
from collections import Counter, defaultdict
from typing import Dict, Any, Tuple

ROOT_DIR = r"D:\Github\Zalo AI Challenge"
sys.path.insert(0, ROOT_DIR)

from src.v4_0.data_layer.parsers import remove_accents, parse_date_range

PUBLIC_Q_FILE = os.path.join(ROOT_DIR, "public_test", "public_test", "questions.jsonl")
SUBMISSION_V33_FILE = os.path.join(ROOT_DIR, "submissions", "v3_3", "submission.jsonl")
REPORTS_DIR = os.path.join(ROOT_DIR, "reports", "continuous_learning")
os.makedirs(REPORTS_DIR, exist_ok=True)

def classify_question(qtext: str, as_of: str) -> Tuple[str, str, str, str, str]:
    """
    Returns: (template_id, metric, dimension, grain, expected_output_type)
    """
    q_raw = qtext.strip()
    u = remove_accents(q_raw.lower())
    u = re.sub(r"\bdthu\b", "doanh thu", u)
    u = re.sub(r"\bdth\b", "doanh thu", u)
    u = re.sub(r"\bbnhiu\b", "bao nhieu", u)
    u = re.sub(r"\bbnh\b", "bao nhieu", u)
    u = re.sub(r"\bbn\b", "bao nhieu", u)
    u = re.sub(r"\bnhiu\b", "nhieu", u)
    u = re.sub(r"\bbill\b", "don", u)
    u = re.sub(r"\bhoa don\b", "don", u)

    # 1. Unanswerable check (domain-out-of-bounds keywords)
    if any(k in u for k in ["dia chi", "duong hai ba trung", "o dau", "nha o duong", "dien tich cua hang"]):
        return "T24_UNANSWERABLE_DATA_MISSING", "unanswerable", "NONE", "NONE", "unanswerable"

    # 2. Staff performance
    if any(k in u for k in [" nv ", "nhan vien", " tho ", "bac si", "duoc si"]) or u.startswith("nv ") or u.startswith("tho "):
        if any(k in u for k in ["cao nhat", "nhieu nhat", "ai la nguoi", "ai ban"]):
            return "T27_STAFF_PERFORMANCE", "staff_performance", "STAFF", "ORDER_HEADER", "string"
        return "T27_STAFF_PERFORMANCE", "staff_performance", "STAFF", "ORDER_HEADER", "number"

    # 3. Customer & Debt queries
    if any(k in u for k in ["con no", "tra no", "ghi no", "du no", "no bao nhieu", "no bn"]):
        if any(k in u for k in ["danh sach", "ke giup", "bang"]):
            return "T17_CUSTOMER_DEBT_TABLE", "customer_debt", "CUSTOMER", "CUSTOMER_ACCOUNT", "table"
        return "T16_CUSTOMER_OUTSTANDING_DEBT", "customer_debt", "CUSTOMER", "CUSTOMER_ACCOUNT", "number"

    if any(k in u for k in ["khach hang", "khach mua", "so khach"]):
        if any(k in u for k in ["top", "nhieu nhat", "cao nhat"]):
            return "T26_TOP_N_CUSTOMERS_LIST", "customer_spending", "CUSTOMER", "ORDER_HEADER", "list"
        return "T18_CUSTOMER_COUNT_OR_SPENDING", "customer_count", "CUSTOMER", "ORDER_HEADER", "number"

    # 4. Inventory & Purchase orders
    if any(k in u for k in ["ton kho", "con bao nhieu", "so luong ton", "so ton"]):
        return "T20_INVENTORY_STOCK_LEVEL", "inventory_level", "ITEM", "INVENTORY", "number"

    if any(k in u for k in ["nhap hang", "phieu nhap", "tien nhap", "gia tri nhap"]):
        return "T19_PURCHASE_ORDER_COST", "purchase_cost", "SUPPLIER", "PURCHASE_ORDER", "number"

    # 5. Cancellation & Returns
    if any(k in u for k in ["huy", "tra hang", "doi tra"]):
        if any(k in u for k in ["ti le", "phan tram", "%"]):
            return "T05_ORDER_CANCELLATION_RATE", "cancellation_rate", "STORE", "ORDER_HEADER", "percent"
        return "T04_CANCELLED_ORDER_COUNT", "cancelled_orders", "STORE", "ORDER_HEADER", "number"

    # 6. Relative growth / trends / comparisons
    if any(k in u for k in ["hon hay kem", "tang truong", "so voi thang", "so voi quy"]):
        return "T12_REVENUE_GROWTH_PERIOD_OVER_PERIOD", "revenue_growth", "TIME_PERIOD", "PERIOD", "number"

    if any(k in u for k in ["chiem", "ti le", "ti trong"]) and "%" in u or "phan tram" in u:
        return "T13_REVENUE_CONTRIBUTION_PERCENTAGE", "revenue_contribution", "CATEGORY", "ORDER_LINE", "percent"

    if any(k in u for k in ["tang lien tuc", "giam lien tuc", "xu huong"]):
        return "T22_TREND_MONOTONIC_BOOLEAN", "monotonic_trend", "TIME_SERIES", "PERIOD", "boolean"

    # 7. Peak date
    if any(k in u for k in ["ngay nao", "hom nao"]) and any(k in u for k in ["cao nhat", "nhieu nhat", "nhieu tien nhat", "lon nhat"]):
        return "T09_PEAK_METRIC_DATE", "peak_date", "STORE", "ORDER_HEADER", "date"

    # 8. Average Order Value
    if any(k in u for k in ["trung binh", "binh quan", "moi don"]) and "don" in u:
        return "T14_AVERAGE_ORDER_VALUE", "aov", "STORE", "ORDER_HEADER", "number"

    # 9. Top-N lists / Top-1 product
    if any(k in u for k in ["top", "chay nhat", "ban duoc nhieu nhat", "mon nao", "san pham nao", "mat hang nao"]):
        if any(k in u for k in ["top 3", "top 5", "top 10", "nhung", "cac mon", "danh sach"]):
            return "T10_TOP_N_SELLING_ITEMS_LIST", "top_selling_items", "ITEM", "ORDER_LINE", "list"
        return "T11_TOP_1_SELLING_ITEM_STRING", "top_1_item", "ITEM", "ORDER_LINE", "string"

    # 10. Item/Product quantity & revenue
    has_item_keyword = any(p in u for p in ["mat hang", "san pham", "thuoc", "hoat chat", "mon", "ly", "chai",
                                           "lon", "bao", "kg", "thep", "xi mang", "nuoc", "bia", "may",
                                           "dien thoai", "ong", "pvc", "phu kien", "sua xe", "nhot"])
    
    if has_item_keyword or "cua " in u:
        if any(k in u for k in ["so luong", "may ly", "may chai", "bao nhieu chai", "bao nhieu ly", "may bao", "bao nhieu kg", "bao nhieu cay"]):
            return "T07_ITEM_QUANTITY_SOLD_TIME_RANGE", "item_quantity", "ITEM", "ORDER_LINE", "number"
        if any(k in u for k in ["doanh thu", "ban duoc bao nhieu tien", "thu ve", "tien"]):
            return "T06_ITEM_REVENUE_TIME_RANGE", "item_revenue", "ITEM", "ORDER_LINE", "number"
        if any(k in u for k in ["gia", "don gia", "bao nhieu mot"]):
            return "T08_ITEM_UNIT_PRICE_LOOKUP", "unit_price", "ITEM", "PRODUCT_CATALOG", "number"

    # 11. Store Order count
    if any(k in u for k in ["bao nhieu don", "may don", "so don", "dem so don", "co bao nhieu don", "co may don"]):
        if any(k in u for k in ["tu", "tro len", "tro xuong", "lon hon", "nho hon"]):
            return "T03_STORE_ORDER_COUNT_FILTERED", "filtered_order_count", "STORE", "ORDER_HEADER", "number"
        return "T02_STORE_ORDER_COUNT_TIME_RANGE", "order_count", "STORE", "ORDER_HEADER", "number"

    # 12. Store Total Revenue
    if any(k in u for k in ["doanh thu", "tien hang", "ban duoc bao nhieu tien", "thu ve", "revenue",
                           "tong cong bao nhieu tien", "tong dthu", "ban duoc tong cong", "ban duoc bnhiu tien", "ban dc bnhiu"]):
        return "T01_STORE_REVENUE_TIME_RANGE", "revenue", "STORE", "ORDER_HEADER", "number"

    return "T25_AMBIGUOUS_OR_UNCLASSIFIED", "unclassified", "UNKNOWN", "UNKNOWN", "number"

def determine_tier(tid: str, is_answered: bool, bid: str) -> str:
    """
    Assigns answerability tier:
    TIER 1 — READY: Already answered with verified contract or ready deterministic.
    TIER 2 — RECOVERABLE: Cleanable with single table or known mapping (T01, T02, T06, T07, T09, T14).
    TIER 3 — COMPLEX: Needs multi-table join, period comparisons (T10, T11, T12, T13, T16, T26, T27).
    TIER 4 — UNSUPPORTED: Missing data (e.g. costs, profit, or unrecorded fields).
    TIER 5 — AMBIGUOUS: Truly ambiguous intent (T25).
    """
    if is_answered:
        return "TIER_1_READY"
    if tid in ["T01_STORE_REVENUE_TIME_RANGE", "T02_STORE_ORDER_COUNT_TIME_RANGE", "T09_PEAK_METRIC_DATE", "T14_AVERAGE_ORDER_VALUE"]:
        return "TIER_2_RECOVERABLE"
    if tid in ["T06_ITEM_REVENUE_TIME_RANGE", "T07_ITEM_QUANTITY_SOLD_TIME_RANGE", "T08_ITEM_UNIT_PRICE_LOOKUP"]:
        return "TIER_2_RECOVERABLE"
    if tid in ["T04_CANCELLED_ORDER_COUNT", "T05_ORDER_CANCELLATION_RATE", "T19_PURCHASE_ORDER_COST", "T20_INVENTORY_STOCK_LEVEL"]:
        return "TIER_2_RECOVERABLE"
    if tid in ["T10_TOP_N_SELLING_ITEMS_LIST", "T11_TOP_1_SELLING_ITEM_STRING", "T12_REVENUE_GROWTH_PERIOD_OVER_PERIOD", "T13_REVENUE_CONTRIBUTION_PERCENTAGE", "T16_CUSTOMER_OUTSTANDING_DEBT", "T18_CUSTOMER_COUNT_OR_SPENDING", "T26_TOP_N_CUSTOMERS_LIST", "T27_STAFF_PERFORMANCE"]:
        return "TIER_3_COMPLEX"
    if tid in ["T23_PROFIT_OR_MARGIN_METRIC", "T24_UNANSWERABLE_DATA_MISSING"]:
        return "TIER_4_UNSUPPORTED"
    return "TIER_5_AMBIGUOUS"

def run_phase1():
    print("=" * 80)
    print("STARTING PHASE 1: FULL 1,000 PUBLIC QUESTION INVENTORY & TAXONOMY")
    print("=" * 80)

    # 1. Load questions
    with open(PUBLIC_Q_FILE, "r", encoding="utf-8") as f:
        questions = [json.loads(line) for line in f]

    assert len(questions) == 1000, f"Expected 1,000 questions, got {len(questions)}"
    q_ids = set(q["id"] for q in questions)
    assert len(q_ids) == 1000, "Duplicate Question IDs detected!"

    # 2. Load V3.3 answers
    v33_answers = {}
    with open(SUBMISSION_V33_FILE, "r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            v33_answers[obj["id"]] = obj

    # 3. Classify all 1,000 questions
    inventory_rows = []
    template_counts = Counter()
    tier_counts = Counter()
    store_counts = Counter()
    backlog_by_template = defaultdict(list)

    for q in questions:
        qid = q["id"]
        bid = q["business_id"]
        qtext = q.get("question", "")
        as_of = q.get("as_of_date", "")

        tid, metric, dim, grain, out_type = classify_question(qtext, as_of)
        
        # Check current answer in V3.3
        v33_ans_obj = v33_answers.get(qid, {})
        v33_type = v33_ans_obj.get("type", "abstain")
        v33_val = v33_ans_obj.get("answer")
        is_answered = (v33_type != "abstain")

        tier = determine_tier(tid, is_answered, bid)

        # Expected score contribution
        if is_answered:
            expected_score_gain = 0.0  # Already captured in V3.3 baseline
        elif tier == "TIER_2_RECOVERABLE":
            expected_score_gain = +0.0010  # Potential +1 point on portal
        elif tier == "TIER_3_COMPLEX":
            expected_score_gain = +0.0008  # Discounted for join/filter complexity
        else:
            expected_score_gain = 0.0  # Safe to abstain

        template_counts[tid] += 1
        tier_counts[tier] += 1
        store_counts[bid] += 1

        d_start, d_end = parse_date_range(qtext, as_of)
        time_range = f"{d_start}..{d_end}" if (d_start and d_end) else ""

        row = {
            "question_id": qid,
            "business_id": bid,
            "question_text": qtext,
            "as_of_date": as_of,
            "template_id": tid,
            "metric": metric,
            "dimension": dim,
            "grain": grain,
            "time_range": time_range,
            "expected_output_type": out_type,
            "v3_3_status": "ANSWERED" if is_answered else "ABSTAIN",
            "v3_3_type": v33_type,
            "v3_3_answer": str(v33_val) if v33_val is not None else "",
            "answerability_tier": tier,
            "expected_score_gain": f"{expected_score_gain:+.4f}"
        }
        inventory_rows.append(row)

        if not is_answered and tier in ["TIER_2_RECOVERABLE", "TIER_3_COMPLEX"]:
            backlog_by_template[tid].append(row)

    # 4. Save PUBLIC_1000_INVENTORY.csv
    csv_inventory = os.path.join(REPORTS_DIR, "PUBLIC_1000_INVENTORY.csv")
    with open(csv_inventory, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(inventory_rows[0].keys()))
        writer.writeheader()
        writer.writerows(inventory_rows)
    print(f"Saved: {csv_inventory} (1,000 records)")

    # 5. Build EXECUTION_BACKLOG.csv
    # Group backlog by template, sorted by total expected score gain descending
    backlog_summary = []
    backlog_id = 1
    for tid, qlist in sorted(backlog_by_template.items(), key=lambda x: len(x[1]), reverse=True):
        count = len(qlist)
        stores_involved = sorted(list(set(q["business_id"] for q in qlist)))
        sample_q = qlist[0]["question_text"]
        tier = qlist[0]["answerability_tier"]
        est_total_gain = count * (0.001 if tier == "TIER_2_RECOVERABLE" else 0.0008)

        backlog_summary.append({
            "backlog_id": f"BL_{backlog_id:03d}",
            "template_id": tid,
            "answerability_tier": tier,
            "unanswered_questions_count": count,
            "expected_total_score_gain": f"{est_total_gain:+.4f} (+{count*1.0:.1f} pts)",
            "impacted_stores": ";".join(stores_involved),
            "priority": "HIGH" if count >= 30 else ("MEDIUM" if count >= 10 else "LOW"),
            "sample_question": sample_q,
            "action_required": f"Implement/promote {tid} with store schema adapters"
        })
        backlog_id += 1

    csv_backlog = os.path.join(REPORTS_DIR, "EXECUTION_BACKLOG.csv")
    with open(csv_backlog, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(backlog_summary[0].keys()))
        writer.writeheader()
        writer.writerows(backlog_summary)
    print(f"Saved: {csv_backlog} ({len(backlog_summary)} template workstreams)")

    # 6. Print Summary
    print("\n" + "=" * 80)
    print("PHASE 1 SUMMARY STATISTICS")
    print("=" * 80)
    print("Answerability Tiers:")
    for tier, cnt in tier_counts.most_common():
        print(f"  {tier}: {cnt} questions ({cnt/1000*100:.1f}%)")

    print("\nTop 10 Computational Templates in Public Test:")
    for tid, cnt in template_counts.most_common(10):
        print(f"  {tid}: {cnt} questions ({cnt/1000*100:.1f}%)")

    print("\nTop Unanswered High-Leverage Workstreams:")
    for b in backlog_summary[:5]:
        print(f"  {b['backlog_id']} [{b['template_id']}]: {b['unanswered_questions_count']} questions | Gain: {b['expected_total_score_gain']}")

    print("=" * 80)
    print("PHASE 1 COMPLETED.")
    print("=" * 80)

if __name__ == "__main__":
    run_phase1()
