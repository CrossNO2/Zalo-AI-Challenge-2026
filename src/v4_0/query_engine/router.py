# ==============================================================================
# DETERMINISTIC QUERY ENGINE: INTENT ROUTER WITH EXHAUSTIVE SLOT GATE
# Package: src.v4_0.query_engine.router
# ==============================================================================
import re
from typing import Optional, Dict, Any
from src.v4_0.data_layer.parsers import remove_accents

def route_question(question: str) -> Optional[str]:
    """
    Deterministically routes natural language questions to computational templates.
    Strictly applies Exhaustive Slot Gate to prevent semantic contamination.
    """
    q_raw = question.strip()
    u = remove_accents(q_raw.lower())
    
    # Replace common shorthand words
    u = re.sub(r"\bdthu\b", "doanh thu", u)
    u = re.sub(r"\bdth\b", "doanh thu", u)
    u = re.sub(r"\bbnhiu\b", "bao nhieu", u)
    u = re.sub(r"\bbnh\b", "bao nhieu", u)
    u = re.sub(r"\bbn\b", "bao nhieu", u)
    u = re.sub(r"\bnhiu\b", "nhieu", u)
    u = re.sub(r"\bbill\b", "don", u)
    u = re.sub(r"\bhoa don\b", "don", u)

    # 1. Unanswerable check (domain-out-of-bounds keywords)
    if any(k in u for k in ["dia chi", "duong hai ba trung", "o dau", "nha o duong"]):
        return "T24_UNANSWERABLE_DATA_MISSING"

    # =========================================================================
    # EXHAUSTIVE SLOT GATE: Reject queries with residual entities / complex logic
    # =========================================================================
    # A. Staff / Technician filters
    if any(k in u for k in [" nv ", "nhan vien", " tho ", "bac si", "duoc si"]) or u.startswith("nv ") or u.startswith("tho "):
        return None

    # B. Customer / Group / Channel filters
    if any(k in u for k in ["nhom", " si", "than thiet", "khach hang", "khach", "doi tac", "vip", "vang lai"]):
        return None

    # C. Payment channel / Credit filters
    if any(k in u for k in ["chuyen khoan", "tien mat", " cod", "ghi no", "con no", "tra no", " the"]):
        return None

    # D. Product / Item filters
    if any(p in u for p in ["mat hang", "san pham", "thuoc", "hoat chat", "mon", "ly", "chai", 
                           "lon", "bao", "kg", "thep", "xi mang", "nuoc", "bia", "may", 
                           "dien thoai", "ong", "pvc", "phu kien"]):
        return None

    # E. Relative Growth / Contribution / Multi-period / List requests
    if any(k in u for k in ["hon hay kem", "thang truoc", "chiem", "ti le", "ti trong", "%", 
                           "phan tram", "ke giup", "danh sach", "nhung ngay", "cac thang", 
                           "tung thang", "theo thu tu", "tang truong"]):
        return None

    # F. Specific comparison of months (e.g. "tháng nào cao nhất")
    if "hay" in u and any(m in u for m in ["thang", "quy"]):
        return None

    # =========================================================================
    # TEMPLATE MATCHING (Only for pure store-level queries)
    # =========================================================================
    # 2. Peak date (pure store-level peak date)
    if any(k in u for k in ["ngay nao", "hom nao"]) and any(k in u for k in ["cao nhat", "nhieu nhat", "nhieu tien nhat", "lon nhat"]):
        return "T09_PEAK_METRIC_DATE"

    # 3. Average Order Value
    if any(k in u for k in ["trung binh", "binh quan", "moi don"]) and "don" in u:
        return "T14_AVERAGE_ORDER_VALUE"

    # 4. Store Order count
    if any(k in u for k in ["bao nhieu don", "may don", "so don", "dem so don", "co bao nhieu don", "co may don"]):
        if any(k in u for k in ["tu", "tro len", "tro xuong", "lon hon", "nho hon"]):
            return None
        if any(k in u for k in ["huy", "tra hang", "doi tra"]):
            return None
        return "T02_STORE_ORDER_COUNT_TIME_RANGE"

    # 5. Store Total Revenue
    if any(k in u for k in ["doanh thu", "tien hang", "ban duoc bao nhieu tien", "thu ve", "revenue", 
                           "tong cong bao nhieu tien", "tong dthu", "ban duoc tong cong", "ban duoc bnhiu tien"]):
        if "doanh thu cua " in u and "cua hang" not in u and "tiem" not in u:
            return None
        return "T01_STORE_REVENUE_TIME_RANGE"

    return None
