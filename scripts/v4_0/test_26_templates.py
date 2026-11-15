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
    # replace common shorthand words & typos
    t = re.sub(r"\bdthu\b", "doanh thu", t)
    t = re.sub(r"\bdth\b", "doanh thu", t)
    t = re.sub(r"\bhnay\b", "hom nay", t)
    t = re.sub(r"\bhqua\b", "hom qua", t)
    t = re.sub(r"\bbnhiu\b", "bao nhieu", t)
    t = re.sub(r"\bbnh\b", "bao nhieu", t)
    t = re.sub(r"\bbn\b", "bao nhieu", t)
    t = re.sub(r"\bnhiu\b", "nhieu", t)
    t = re.sub(r"\bnhieeu\b", "nhieu", t)
    t = re.sub(r"\bdc\b", "duoc", t)
    t = re.sub(r"\bsp\b", "san pham", t)
    t = re.sub(r"\bthg\b", "thang", t)
    t = re.sub(r"\bth\b", "thang", t)
    t = re.sub(r"\btrc\b", "truoc", t)
    t = re.sub(r"\bsoos\b", "so", t)
    t = re.sub(r"\bhoom\b", "hom", t)
    t = re.sub(r"\btieenf\b", "tien", t)
    t = re.sub(r"\bthangs\b", "thang", t)
    t = re.sub(r"\btooi\b", "toi", t)
    t = re.sub(r"\bbill\b", "don", t)
    t = re.sub(r"\bhot nhat\b", "chay nhat", t)
    t = re.sub(r"\bloi gop\b", "loi nhuan gop", t)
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
    u = remove_accents(t)
    
    ans_obj = answers[q["id"]]
    ans_type = ans_obj.get("type")
    ans_val = ans_obj.get("answer")
    
    tid = None
    
    # 1. Unanswerable
    if ans_type == "unanswerable" or ans_val is None:
        tid = "T24_UNANSWERABLE_DATA_MISSING"
        
    # 2. Table
    elif ans_type == "table" or ("no nhieu nhat" in u and "moi nguoi" in u):
        tid = "T17_CUSTOMER_DEBT_TABLE"
        
    # 3. Boolean Trend
    elif ans_type == "boolean" or any(k in u for k in ["tang lien tuc", "luon cao hon", "tang deu", "giam lien tuc"]):
        tid = "T22_TREND_MONOTONIC_BOOLEAN"
        
    # 4. List sequential periods
    elif ans_type == "list" and any(k in u for k in ["thang lien nhau", "moi thang", "tung thang", "moi ngay", "tu thang cu den thang moi", "cac thang"]):
        tid = "T21_SEQUENTIAL_PERIOD_METRIC_LIST"
        
    # 5. Top customers list vs string
    elif any(k in u for k in ["khach", "khach hang"]) and any(k in u for k in ["mua nhieu nhat", "chi tieu nhieu nhat", "mua nhieu tien nhat", "chi tieu lon nhat", "vip", "no nhieu nhat"]):
        if ans_type == "list" or re.search(r"top\s*\d+|\b\d+\s*khach", u):
            tid = "T26_TOP_N_CUSTOMERS_LIST"
        else:
            tid = "T18_CUSTOMER_COUNT_OR_SPENDING"
            
    # 6. Top N Items List vs Top 1 Item String
    elif any(k in u for k in ["chay nhat", "ban nhieu nhat", "ban dc nhieu nhat", "ban duoc nhieu nhat", "top"]) and any(k in u for k in ["hang", "san pham", "mon", "thuoc", "sp", "ly", "loai"]):
        if ans_type == "list" or re.search(r"top\s*\d+|\b\d+\s*(mat hang|san pham|hang|mon)", u):
            tid = "T10_TOP_N_SELLING_ITEMS_LIST"
        else:
            tid = "T11_TOP_1_SELLING_ITEM_STRING"
            
    # 7. Peak Date
    elif ans_type == "date" or (any(k in u for k in ["ngay nao", "hom nao"]) and any(k in u for k in ["cao nhat", "nhieu nhat", "nhieu tien nhat", "lon nhat"])):
        tid = "T09_PEAK_METRIC_DATE"
        
    # 8. Profit / Margin
    elif any(k in u for k in ["loi nhuan", "tien loi", "loi nhat", "lai", "loi nhuan gop", "loi gop"]):
        tid = "T23_PROFIT_OR_MARGIN_METRIC"
        
    # 9. Cancellation Rate vs Cancelled Order Count
    elif any(k in u for k in ["huy", "tra hang", "doi tra"]) and any(k in u for k in ["don", "ti le", "ty le", "%", "phan tram", "trang thai"]):
        if ans_type == "percent" or any(k in u for k in ["ti le", "ty le", "phan tram", "%"]):
            tid = "T05_ORDER_CANCELLATION_RATE"
        else:
            tid = "T04_CANCELLED_ORDER_COUNT"
            
    # 10. Growth Rate % vs Contribution % vs General %
    elif ans_type == "percent" or any(k in u for k in ["%", "phan tram", "ti le", "ty le"]):
        if any(k in u for k in ["so voi", "thay doi", "tang", "giam", "hon hay kem", "cung ky", "lien truoc"]):
            tid = "T12_REVENUE_GROWTH_PERIOD_OVER_PERIOD"
        elif any(k in u for k in ["chiem", "trong tong", "dong gop", "ti trong", "phan cua"]):
            tid = "T13_REVENUE_CONTRIBUTION_PERCENTAGE"
        else:
            tid = "T12_REVENUE_GROWTH_PERIOD_OVER_PERIOD"
            
    # 11. Purchase Order Cost
    elif any(k in u for k in ["nhap hang", "phieu nhap", "mua vao", "tien nhap"]):
        tid = "T19_PURCHASE_ORDER_COST"
        
    # 12. Customer Debt
    elif any(k in u for k in ["no", "cong no"]):
        tid = "T16_CUSTOMER_OUTSTANDING_DEBT"
        
    # 13. Inventory Stock Level / Stagnant Items
    elif any(k in u for k in ["ton kho", "con ton", "kho con ton", "bi e", "mat hang bi e", "ton luc cuoi ngay", "hang ton"]):
        tid = "T20_INVENTORY_STOCK_LEVEL"
        
    # 14. Average Order Value vs Average Daily
    elif any(k in u for k in ["trung binh", "binh quan", "moi don"]):
        if any(k in u for k in ["don"]):
            tid = "T14_AVERAGE_ORDER_VALUE"
        elif any(k in u for k in ["ngay"]):
            tid = "T15_AVERAGE_DAILY_REVENUE"
        else:
            tid = "T14_AVERAGE_ORDER_VALUE"
            
    # 15. Item Price Lookup
    elif any(k in u for k in ["gia bao nhieu", "ban gia", "don gia", "gia ban", "bao nhieu mot", "gia bn", "ban gia bn"]):
        tid = "T08_ITEM_UNIT_PRICE_LOOKUP"
        
    # 16. Item Quantity Sold
    elif any(k in u for k in ["bao nhieu goi", "bao nhieu chai", "bao nhieu lon", "bao nhieu bao", "bao nhieu ly", "may lon", "may ly", "may bao", "may kg", "may goi", "bao nhieu hop", "so luong", "may hop", "may chai", "may cuc", "bao nhieu cuc", "may vien", "bao nhieu vien", "may vi", "bao nhieu vi", "may cay", "bao nhieu cay", "may thung", "bao nhieu thung", "ban duoc bao nhieu", "bao nhieu dia", "may dia", "bao nhieu to", "may to", "so lon", "so chai", "so goi", "so bao", "so kg", "so ly"]) and not any(k in u for k in ["doanh thu", "don"]):
        tid = "T07_ITEM_QUANTITY_SOLD_TIME_RANGE"
        
    # 17. Customer Count or Customer Group Revenue
    elif any(k in u for k in ["nhom than thiet", "khach quen", "nhom khach", "khach si"]):
        tid = "T18_CUSTOMER_COUNT_OR_SPENDING"
    elif any(k in u for k in ["may khach", "bao nhieu khach", "so khach", "luot khach", "khach nao", "khach hang nao"]):
        tid = "T18_CUSTOMER_COUNT_OR_SPENDING"
            
    # 18. Item Revenue
    elif (any(k in u for k in ["doanh thu", "tien hang", "thu ve", "ban duoc bao nhieu tien", "tien ban", "total", "ban thu ve", "ban duoc bn tien"]) and 
          any(k in u for k in ["mat hang", "san pham", "thuoc", "mon", "cua ", "nhom ", "loai ", "ly ", "thep", "xi mang", "thuoc la", "keo", "banh", "nuoc", "bia", "ca phe", "tra", "sua", "panadol", "efferalgan", "heo", "bo", "ga"])) or ("thu ve bao nhieu tien" in u and "cua hang" not in u) or ("tien ban" in u and "cua hang" not in u):
        tid = "T06_ITEM_REVENUE_TIME_RANGE"
        
    # 19. Store Order Count Filtered vs General
    elif any(k in u for k in ["bao nhieu don", "may don", "so don", "dem so don", "dot giao hang", "may dot hang", "bao nhieu dot hang", "chuyen xe", "co bao nhieu don", "co may don", "so don hang"]):
        if any(k in u for k in ["tu", "tro len", "tro xuong", "lon hon", "nho hon", "tren", "duoi"]):
            tid = "T03_STORE_ORDER_COUNT_FILTERED"
        else:
            tid = "T02_STORE_ORDER_COUNT_TIME_RANGE"
            
    # 20. Store Revenue
    elif any(k in u for k in ["doanh thu", "tien hang", "ban duoc", "thu ve", "revenue", "ban dc", "tong cong bao nhieu tien", "tong dthu", "ban duoc tong cong", "ban dc tong cong", "tong so tien ban duoc", "tong thu"]) and not any(k in u for k in ["mat hang", "san pham"]):
        tid = "T01_STORE_REVENUE_TIME_RANGE"
        
    else:
        tid = "T25_AMBIGUOUS_OR_UNCLASSIFIED"
        unclassified.append((q["id"], raw_q, ans_type, ans_val))
        
    classified[tid] += 1

print("=== 26 TEMPLATE FREQUENCY ===")
for tid, count in classified.most_common():
    print(f"{tid:38s}: {count:5d} ({count/3000*100:5.2f}%)")

print(f"\nRemaining unclassified count: {len(unclassified)}")
if unclassified:
    print("Sample unclassified:")
    for uid, uq, ut, uv in unclassified[:15]:
        print(f"  [{uid}] ({ut}): {uq} -> {uv}")
