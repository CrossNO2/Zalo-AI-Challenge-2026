import json
import re
import sys
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

with open("train/train/questions.jsonl", encoding="utf-8") as f:
    questions = [json.loads(line) for line in f]

with open("train/train/answers.jsonl", encoding="utf-8") as f:
    answers = {json.loads(line)["id"]: json.loads(line) for line in f}

patterns = Counter()
for q in questions:
    txt = q["question"].lower()
    a = answers[q["id"]]
    atype = a.get("type")
    
    # Check key intents
    if atype == "unanswerable":
        patterns["T_UNANSWERABLE"] += 1
    elif atype == "table":
        patterns["T_TABLE_CUSTOMER_DEBT"] += 1
    elif atype == "boolean":
        patterns["T_BOOL_GROWTH_TREND"] += 1
    elif atype == "date":
        if "đơn" in txt or "khách" in txt:
            patterns["T_DATE_PEAK_ORDERS"] += 1
        else:
            patterns["T_DATE_PEAK_REVENUE"] += 1
    elif atype == "string":
        if any(k in txt for k in ["lời nhất", "lợi nhuận cao nhất", "lãi"]):
            patterns["T_ITEM_MAX_PROFIT"] += 1
        elif any(k in txt for k in ["chạy nhất", "nhiều nhất", "bán chạy"]):
            patterns["T_ITEM_TOP_SELLER_SINGLE"] += 1
        elif any(k in txt for k in ["khách hàng", "ai mua"]):
            patterns["T_CUSTOMER_TOP_SPENDER_SINGLE"] += 1
        else:
            patterns["T_STRING_OTHER"] += 1
    elif atype == "list":
        if any(k in txt for k in ["chạy nhất", "bán nhiều nhất", "top"]):
            patterns["T_LIST_TOP_N_ITEMS"] += 1
        elif any(k in txt for k in ["tháng liền nhau", "mỗi tháng", "từng tháng", "mỗi ngày"]):
            patterns["T_LIST_SEQUENTIAL_PERIOD_METRIC"] += 1
        elif any(k in txt for k in ["khách"]):
            patterns["T_LIST_TOP_CUSTOMERS"] += 1
        else:
            patterns["T_LIST_OTHER"] += 1
    elif atype == "percent":
        if any(k in txt for k in ["hủy", "huy"]):
            patterns["T_PCT_ORDER_CANCELLATION"] += 1
        elif any(k in txt for k in ["so với", "thay đổi", "tăng trưởng", "giảm"]):
            patterns["T_PCT_GROWTH_RATE"] += 1
        elif any(k in txt for k in ["phần của", "chiếm", "trong tổng", "tỉ trọng"]):
            patterns["T_PCT_REVENUE_CONTRIBUTION"] += 1
        elif any(k in txt for k in ["trả góp", "nợ"]):
            patterns["T_PCT_DEBT_RATIO"] += 1
        else:
            patterns["T_PCT_OTHER"] += 1
    elif atype == "number":
        if any(k in txt for k in ["nhập hàng", "phiếu nhập", "mua vào", "chi phí"]):
            patterns["T_NUM_PURCHASE_COST"] += 1
        elif any(k in txt for k in ["giá bao nhiêu", "bán giá", "đơn giá"]):
            patterns["T_NUM_ITEM_PRICE_LOOKUP"] += 1
        elif any(k in txt for k in ["bán được mấy", "bao nhiêu gói", "bao nhiêu chai", "bao nhiêu lon", "bao nhiêu bao", "số lượng", "mấy quả", "mấy lon"]):
            patterns["T_NUM_ITEM_QUANTITY_SOLD"] += 1
        elif any(k in txt for k in ["bao nhiêu tiền", "thu về bao nhiêu", "doanh thu"]) and any(k in txt for k in ["mặt hàng", "sản phẩm", "thuốc", "món", "của"]):
            patterns["T_NUM_ITEM_REVENUE"] += 1
        elif any(k in txt for k in ["trung bình", "bình quân"]):
            patterns["T_NUM_AVERAGE_METRIC"] += 1
        elif any(k in txt for k in ["bao nhiêu đơn", "mấy đơn", "số đơn"]):
            if any(k in txt for k in ["từ", "trở lên", "trở xuống", "lớn hơn", "nhỏ hơn"]):
                patterns["T_NUM_ORDER_COUNT_FILTERED"] += 1
            else:
                patterns["T_NUM_STORE_ORDER_COUNT"] += 1
        elif any(k in txt for k in ["doanh thu", "tiền hàng", "bán được", "thu về"]):
            patterns["T_NUM_STORE_REVENUE"] += 1
        elif any(k in txt for k in ["nợ", "công nợ"]):
            patterns["T_NUM_CUSTOMER_DEBT"] += 1
        elif any(k in txt for k in ["khách", "khách hàng"]):
            patterns["T_NUM_CUSTOMER_COUNT"] += 1
        elif any(k in txt for k in ["lợi nhuận", "tiền lời"]):
            patterns["T_NUM_PROFIT"] += 1
        else:
            patterns["T_NUM_OTHER"] += 1

print("=== PATTERN COUNTS ===")
for p, c in patterns.most_common():
    print(f"{p:35s}: {c:5d} ({c/3000*100:5.2f}%)")
