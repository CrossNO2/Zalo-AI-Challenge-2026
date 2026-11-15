import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

def normalize_text(text: str) -> str:
    # NFC normalization and lower
    t = unicodedata.normalize('NFC', text.lower())
    # replace common telegraphic abbreviations
    t = re.sub(r"\bdthu\b", "doanh thu", t)
    t = re.sub(r"\bdth\b", "doanh thu", t)
    t = re.sub(r"\bdđieenj\b", "điện", t)
    t = re.sub(r"\bhnay\b", "hôm nay", t)
    t = re.sub(r"\bhqua\b", "hôm qua", t)
    t = re.sub(r"\bbnhiu\b", "bao nhiêu", t)
    t = re.sub(r"\bbnh\b", "bao nhiêu", t)
    t = re.sub(r"\bbn\b", "bao nhiêu", t)
    t = re.sub(r"\bđc\b", "được", t)
    t = re.sub(r"\bdc\b", "được", t)
    t = re.sub(r"\bsp\b", "sản phẩm", t)
    t = re.sub(r"\bthg\b", "tháng", t)
    t = re.sub(r"\bth\b", "tháng", t)
    t = re.sub(r"\btrc\b", "trước", t)
    return t

with open("train/train/questions.jsonl", encoding="utf-8") as f:
    questions = [json.loads(line) for line in f]

with open("train/train/answers.jsonl", encoding="utf-8") as f:
    answers = {json.loads(line)["id"]: json.loads(line) for line in f}

classified = Counter()
unclassified = []

for q in questions:
    raw_q = q["question"]
    t = normalize_text(raw_q)
    ans_obj = answers[q["id"]]
    ans_type = ans_obj.get("type")
    ans_val = ans_obj.get("answer")
    
    # Classification rules
    template_id = None
    
    # 1. Unanswerable
    if ans_type == "unanswerable" or ans_val is None:
        template_id = "T_UNANSWERABLE"
        
    # 2. Boolean trend
    elif ans_type == "boolean" or ("tăng liên tục" in t or "luôn cao hơn" in t or "tăng đều" in t):
        template_id = "T_BOOL_GROWTH_TREND"
        
    # 3. Table
    elif ans_type == "table" or ("nợ nhiều nhất" in t and "mỗi người" in t):
        template_id = "T_TABLE_CUSTOMER_DEBT"
        
    # 4. Peak date
    elif ans_type == "date" or any(k in t for k in ["ngày nào", "hôm nào"]) and any(k in t for k in ["cao nhất", "nhiều nhất", "nhiều tiền nhất", "lớn nhất"]):
        if any(k in t for k in ["đơn", "khách"]):
            template_id = "T_DATE_PEAK_ORDERS"
        else:
            template_id = "T_DATE_PEAK_REVENUE"
            
    # 5. List sequential periods
    elif ans_type == "list" and any(k in t for k in ["tháng liền nhau", "mỗi tháng", "từng tháng", "mỗi ngày", "từ tháng cũ đến tháng mới"]):
        template_id = "T_LIST_PERIOD_METRIC_SERIES"
        
    # 6. Top items (list or single string)
    elif any(k in t for k in ["bán chạy nhất", "chạy nhất", "bán nhiều nhất", "nhiều nhất", "top"]) and any(k in t for k in ["mặt hàng", "hàng nào", "sản phẩm", "món", "thuốc", "sp", "ly"]):
        if ans_type == "list" or re.search(r"top\s*\d+|\b\d+\s*(mặt hàng|sản phẩm|hàng|món)", t):
            template_id = "T_LIST_TOP_N_ITEMS"
        else:
            template_id = "T_STR_TOP_1_ITEM"
            
    # 7. Top customers (list or single string)
    elif any(k in t for k in ["khách", "khách hàng", "ai"]) and any(k in t for k in ["mua nhiều nhất", "chi tiêu nhiều nhất", "nợ nhiều nhất", "vip"]):
        if ans_type == "list" or re.search(r"top\s*\d+|\b\d+\s*khách", t):
            template_id = "T_LIST_TOP_CUSTOMERS"
        else:
            template_id = "T_STR_TOP_CUSTOMER"
            
    # 8. Profit / Margin
    elif any(k in t for k in ["lợi nhuận", "tiền lời", "lời nhất", "lãi"]):
        if ans_type == "string":
            template_id = "T_STR_MOST_PROFITABLE_ITEM"
        elif ans_type == "percent":
            template_id = "T_PCT_PROFIT_MARGIN"
        else:
            template_id = "T_NUM_PROFIT_AMOUNT"
            
    # 9. Cancellation Rate vs Cancelled Order Count
    elif any(k in t for k in ["hủy", "huỷ"]):
        if ans_type == "percent" or any(k in t for k in ["tỉ lệ", "tỷ lệ", "phần trăm", "%"]):
            template_id = "T_PCT_ORDER_CANCELLATION"
        else:
            template_id = "T_NUM_CANCELLED_ORDER_COUNT"
            
    # 10. Percentage Growth / Comparison vs Contribution
    elif ans_type == "percent" or any(k in t for k in ["%", "phần trăm", "tỉ lệ", "tỷ lệ"]):
        if any(k in t for k in ["so với", "thay đổi", "tăng", "giảm", "hơn hay kém", "cùng kỳ", "liền trước"]):
            template_id = "T_PCT_PERIOD_GROWTH_RATE"
        elif any(k in t for k in ["chiếm", "trong tổng", "đóng góp", "tỉ trọng", "phần của"]):
            template_id = "T_PCT_REVENUE_CONTRIBUTION"
        else:
            template_id = "T_PCT_GENERAL_METRIC"
            
    # 11. Average / Mean metric
    elif any(k in t for k in ["trung bình", "bình quân", "mỗi đơn"]):
        if any(k in t for k in ["đơn"]):
            template_id = "T_NUM_AVERAGE_ORDER_VALUE"
        elif any(k in t for k in ["ngày"]):
            template_id = "T_NUM_AVERAGE_DAILY_REVENUE"
        else:
            template_id = "T_NUM_AVERAGE_GENERAL"
            
    # 12. Price Lookup
    elif any(k in t for k in ["giá bao nhiêu", "bán giá", "đơn giá", "giá bán", "bao nhiêu một gói", "bao nhiêu một ly", "bao nhiêu một chai", "bao nhiêu một lon", "bao nhiêu 1"]):
        template_id = "T_NUM_ITEM_PRICE_LOOKUP"
        
    # 13. Item Quantity Sold
    elif any(k in t for k in ["bao nhiêu gói", "bao nhiêu chai", "bao nhiêu lon", "bao nhiêu bao", "bao nhiêu ly", "mấy lon", "mấy ly", "mấy bao", "mấy kg", "mấy gói", "bao nhiêu hộp", "số lượng"]) and not any(k in t for k in ["tiền", "doanh thu"]):
        template_id = "T_NUM_ITEM_QUANTITY_SOLD"
        
    # 14. Item / Group Revenue
    elif (any(k in t for k in ["doanh thu", "tiền hàng", "thu về", "bán được bao nhiêu tiền", "tiền bán"]) and 
          any(k in t for k in ["mặt hàng", "sản phẩm", "thuốc", "món", "của ", "nhóm ", "loại "])) or ("thu về bao nhiêu tiền" in t and "cửa hàng" not in t):
        template_id = "T_NUM_ITEM_REVENUE"
        
    # 15. Purchase / Inward Cost
    elif any(k in t for k in ["nhập hàng", "phiếu nhập", "mua vào", "tiền nhập"]):
        template_id = "T_NUM_PURCHASE_COST"
        
    # 16. Customer Debt
    elif any(k in t for k in ["nợ", "công nợ"]):
        template_id = "T_NUM_CUSTOMER_DEBT"
        
    # 17. Customer Count
    elif any(k in t for k in ["mấy khách", "bao nhiêu khách", "số khách", "lượt khách"]):
        template_id = "T_NUM_CUSTOMER_COUNT"
        
    # 18. Store Order Count (with or without filter)
    elif any(k in t for k in ["bao nhiêu đơn", "mấy đơn", "số đơn", "đếm số đơn", "đợt giao hàng"]):
        if any(k in t for k in ["từ", "trở lên", "trở xuống", "lớn hơn", "nhỏ hơn", "trên", "dưới"]):
            template_id = "T_NUM_STORE_ORDER_COUNT_FILTERED"
        else:
            template_id = "T_NUM_STORE_ORDER_COUNT"
            
    # 19. Store Total Revenue
    elif any(k in t for k in ["doanh thu", "tiền hàng", "bán được", "thu về", "revenue", "bán đc"]) and not any(k in t for k in ["mặt hàng", "sản phẩm"]):
        template_id = "T_NUM_STORE_REVENUE"
        
    else:
        template_id = "T_UNCLASSIFIED"
        unclassified.append((q["id"], raw_q, ans_type, ans_val))
        
    classified[template_id] += 1

print("=== TEMPLATE FREQUENCY ===")
for tid, count in classified.most_common():
    print(f"{tid:35s}: {count:5d} ({count/3000*100:5.2f}%)")

print(f"\nUnclassified count: {len(unclassified)}")
if unclassified:
    print("Sample unclassified:")
    for uid, uq, ut, uv in unclassified[:10]:
        print(f"  [{uid}] ({ut}): {uq} -> {uv}")
