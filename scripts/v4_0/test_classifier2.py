import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

def remove_accents(s: str) -> str:
    nfkd = unicodedata.normalize('NFKD', s)
    return "".join([c for c in nfkd if not unicodedata.combining(c)]).replace('đ', 'd').replace('Đ', 'D')

def normalize_text(text: str) -> str:
    t = unicodedata.normalize('NFC', text.lower())
    # replace common shorthand words
    t = re.sub(r"\bdthu\b", "doanh thu", t)
    t = re.sub(r"\bdth\b", "doanh thu", t)
    t = re.sub(r"\bhnay\b", "hom nay", t)
    t = re.sub(r"\bhqua\b", "hom qua", t)
    t = re.sub(r"\bbnhiu\b", "bao nhieu", t)
    t = re.sub(r"\bbnh\b", "bao nhieu", t)
    t = re.sub(r"\bbn\b", "bao nhieu", t)
    t = re.sub(r"\bdc\b", "duoc", t)
    t = re.sub(r"\bsp\b", "san pham", t)
    t = re.sub(r"\bthg\b", "thang", t)
    t = re.sub(r"\bth\b", "thang", t)
    t = re.sub(r"\btrc\b", "truoc", t)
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
    u = remove_accents(t)  # unaccented lower
    
    ans_obj = answers[q["id"]]
    ans_type = ans_obj.get("type")
    ans_val = ans_obj.get("answer")
    
    template_id = None
    
    # 1. Unanswerable
    if ans_type == "unanswerable" or ans_val is None:
        template_id = "T_UNANSWERABLE"
        
    # 2. Boolean trend
    elif ans_type == "boolean" or any(k in u for k in ["tang lien tuc", "luon cao hon", "tang deu", "giam lien tuc"]):
        template_id = "T_BOOL_GROWTH_TREND"
        
    # 3. Table
    elif ans_type == "table" or ("no nhieu nhat" in u and "moi nguoi" in u):
        template_id = "T_TABLE_CUSTOMER_DEBT"
        
    # 4. Peak date
    elif ans_type == "date" or (any(k in u for k in ["ngay nao", "hom nao"]) and any(k in u for k in ["cao nhat", "nhieu nhat", "nhieu tien nhat", "lon nhat"])):
        if any(k in u for k in ["don", "khach"]):
            template_id = "T_DATE_PEAK_ORDERS"
        else:
            template_id = "T_DATE_PEAK_REVENUE"
            
    # 5. List sequential periods
    elif ans_type == "list" and any(k in u for k in ["thang lien nhau", "moi thang", "tung thang", "moi ngay", "tu thang cu den thang moi", "cac thang"]):
        template_id = "T_LIST_PERIOD_METRIC_SERIES"
        
    # 6. Top items (list or single string)
    elif any(k in u for k in ["chay nhat", "ban nhieu nhat", "ban dc nhieu nhat", "nhieu nhat", "top"]) and any(k in u for k in ["hang", "san pham", "mon", "thuoc", "sp", "ly", "loai"]):
        if ans_type == "list" or re.search(r"top\s*\d+|\b\d+\s*(mat hang|san pham|hang|mon)", u):
            template_id = "T_LIST_TOP_N_ITEMS"
        else:
            template_id = "T_STR_TOP_1_ITEM"
            
    # 7. Top customers (list or single string)
    elif any(k in u for k in ["khach", "khach hang", "ai"]) and any(k in u for k in ["mua nhieu nhat", "chi tieu nhieu nhat", "no nhieu nhat", "vip", "lon nhat"]):
        if ans_type == "list" or re.search(r"top\s*\d+|\b\d+\s*khach", u):
            template_id = "T_LIST_TOP_CUSTOMERS"
        else:
            template_id = "T_STR_TOP_CUSTOMER"
            
    # 8. Profit / Margin
    elif any(k in u for k in ["loi nhuan", "tien loi", "loi nhat", "lai"]):
        if ans_type == "string":
            template_id = "T_STR_MOST_PROFITABLE_ITEM"
        elif ans_type == "percent":
            template_id = "T_PCT_PROFIT_MARGIN"
        else:
            template_id = "T_NUM_PROFIT_AMOUNT"
            
    # 9. Cancellation Rate vs Cancelled Order Count
    elif any(k in u for k in ["huy", "tra hang", "doi tra"]):
        if ans_type == "percent" or any(k in u for k in ["ti le", "ty le", "phan tram", "%"]):
            template_id = "T_PCT_ORDER_CANCELLATION"
        else:
            template_id = "T_NUM_CANCELLED_ORDER_COUNT"
            
    # 10. Percentage Growth / Comparison vs Contribution
    elif ans_type == "percent" or any(k in u for k in ["%", "phan tram", "ti le", "ty le"]):
        if any(k in u for k in ["so voi", "thay doi", "tang", "giam", "hon hay kem", "cung ky", "lien truoc"]):
            template_id = "T_PCT_PERIOD_GROWTH_RATE"
        elif any(k in u for k in ["chiem", "trong tong", "dong gop", "ti trong", "phan cua"]):
            template_id = "T_PCT_REVENUE_CONTRIBUTION"
        else:
            template_id = "T_PCT_GENERAL_METRIC"
            
    # 11. Average / Mean metric
    elif any(k in u for k in ["trung binh", "binh quan", "moi don"]):
        if any(k in u for k in ["don"]):
            template_id = "T_NUM_AVERAGE_ORDER_VALUE"
        elif any(k in u for k in ["ngay"]):
            template_id = "T_NUM_AVERAGE_DAILY_REVENUE"
        else:
            template_id = "T_NUM_AVERAGE_GENERAL"
            
    # 12. Price Lookup
    elif any(k in u for k in ["gia bao nhieu", "ban gia", "don gia", "gia ban", "bao nhieu mot goi", "bao nhieu mot ly", "bao nhieu mot chai", "bao nhieu mot lon", "bao nhieu 1", "gia bn"]):
        template_id = "T_NUM_ITEM_PRICE_LOOKUP"
        
    # 13. Item Quantity Sold
    elif any(k in u for k in ["bao nhieu goi", "bao nhieu chai", "bao nhieu lon", "bao nhieu bao", "bao nhieu ly", "may lon", "may ly", "may bao", "may kg", "may goi", "bao nhieu hop", "so luong", "may hop", "may chai"]) and not any(k in u for k in ["tien", "doanh thu"]):
        template_id = "T_NUM_ITEM_QUANTITY_SOLD"
        
    # 14. Customer Group Spending
    elif any(k in u for k in ["nhom than thiet", "khach quen", "nhom khach", "khach si"]) and any(k in u for k in ["mua", "tien", "doanh thu"]):
        template_id = "T_NUM_CUSTOMER_GROUP_REVENUE"

    # 15. Item / Group Revenue
    elif (any(k in u for k in ["doanh thu", "tien hang", "thu ve", "ban duoc bao nhieu tien", "tien ban", "total"]) and 
          any(k in u for k in ["mat hang", "san pham", "thuoc", "mon", "cua ", "nhom ", "loai ", "ly "])) or ("thu ve bao nhieu tien" in u and "cua hang" not in u):
        template_id = "T_NUM_ITEM_REVENUE"
        
    # 16. Purchase / Inward Cost
    elif any(k in u for k in ["nhap hang", "phieu nhap", "mua vao", "tien nhap"]):
        template_id = "T_NUM_PURCHASE_COST"
        
    # 17. Customer Debt
    elif any(k in u for k in ["no", "cong no"]):
        template_id = "T_NUM_CUSTOMER_DEBT"
        
    # 18. Customer Count
    elif any(k in u for k in ["may khach", "bao nhieu khach", "so khach", "luot khach"]):
        template_id = "T_NUM_CUSTOMER_COUNT"
        
    # 19. Store Order Count (with or without filter)
    elif any(k in u for k in ["bao nhieu don", "may don", "so don", "dem so don", "dot giao hang"]):
        if any(k in u for k in ["tu", "tro len", "tro xuong", "lon hon", "nho hon", "tren", "duoi"]):
            template_id = "T_NUM_STORE_ORDER_COUNT_FILTERED"
        else:
            template_id = "T_NUM_STORE_ORDER_COUNT"
            
    # 20. Store Total Revenue
    elif any(k in u for k in ["doanh thu", "tien hang", "ban duoc", "thu ve", "revenue", "ban dc", "tong cong bao nhieu tien"]) and not any(k in u for k in ["mat hang", "san pham"]):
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
