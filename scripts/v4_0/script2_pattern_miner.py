# ==============================================================================
# SCRIPT 2: VIETNAMESE NORMALIZER & TEMPLATE INDUCTION (MINING TẬP TRAIN)
# Project: DataMate V4.0 — End-to-End Maximum Coverage Pipeline
# ==============================================================================
import os
import sys
import json
import re
from collections import Counter
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = r"D:\Github\Zalo AI Challenge"
if not os.path.exists(ROOT_DIR):
    ROOT_DIR = os.getcwd()

TRAIN_Q_FILE = os.path.join(ROOT_DIR, "train", "train", "questions.jsonl")
PUBLIC_Q_FILE = os.path.join(ROOT_DIR, "data", "public_test", "questions.jsonl")
if not os.path.exists(PUBLIC_Q_FILE):
    PUBLIC_Q_FILE = os.path.join(ROOT_DIR, "public_test", "public_test", "questions.jsonl")

# 1. VIETNAMESE NORMALIZER DICTIONARY & CLEANING
NORM_DICT = [
    (r"\bdthu\b", "doanh thu"),
    (r"\bdth\b", "doanh thu"),
    (r"\btổng dthu\b", "tổng doanh thu"),
    (r"\btiền bán\b", "doanh thu"),
    (r"\bbán đc bnhiu tiền\b", "doanh thu bao nhiêu"),
    (r"\bhqua\b", "hôm qua"),
    (r"\bbữa qua\b", "hôm qua"),
    (r"\bhnay\b", "hôm nay"),
    (r"\bbữa ni\b", "hôm nay"),
    (r"\bbữa nay\b", "hôm nay"),
    (r"\bbnhiu\b", "bao nhiêu"),
    (r"\bbnh\b", "bao nhiêu"),
    (r"\bbn\b", "bao nhiêu"),
    (r"\bmí\b", "mấy"),
    (r"\bđh\b", "đơn hàng"),
    (r"\bo đờ\b", "đơn hàng"),
    (r"\boder\b", "đơn hàng"),
    (r"\bđơn\b", "đơn hàng"),
    (r"\blượt xe\b", "đơn hàng"),
    (r"\bphiếu sửa xe\b", "đơn hàng"),
    (r"\bt(\d{1,2})\b", r"tháng \1"),
    (r"\bth(\d{1,2})\b", r"tháng \1"),
    (r"\bq([1-4])\b", r"quý \1"),
    (r"\bqy([1-4])\b", r"quý \1"),
]

def normalize_vietnamese(text: str) -> str:
    s = text.lower().strip()
    s = re.sub(r"[?!.,;:_\-/\\]", " ", s)
    s = re.sub(r"\s+", " ", s)
    for pat, rep in NORM_DICT:
        s = re.sub(pat, rep, s, flags=re.IGNORECASE)
    return s.strip()

# 2. DEFINING CORE QUESTION TEMPLATE PATTERNS
PATTERNS = [
    (
        "TPL_01_DAILY_REVENUE",
        r"(doanh thu|bán được|thu về|tiền hàng).*(hôm nay|hôm qua|ngày \d+)",
        "Tính tổng doanh thu theo Ngày cụ thể (Hôm nay / Hôm qua / Ngày d/m/y)"
    ),
    (
        "TPL_02_MONTHLY_REVENUE",
        r"(doanh thu|bán được|thu về|tiền hàng).*(tháng \d+)",
        "Tính tổng doanh thu theo Tháng (Tháng 1 -> 12)"
    ),
    (
        "TPL_03_QUARTERLY_REVENUE",
        r"(doanh thu|bán được|thu về|tiền hàng).*(quý [1-4])",
        "Tính tổng doanh thu theo Quý (Quý 1 -> 4)"
    ),
    (
        "TPL_04_ORDER_COUNT_TIME",
        r"(bao nhiêu|mấy|đếm).*(đơn hàng|lượt).*(hôm nay|hôm qua|tháng \d+|quý [1-4]|từ đầu năm)",
        "Đếm số lượng đơn hàng theo mốc thời gian"
    ),
    (
        "TPL_05_CANCELLED_ORDERS",
        r"(hủy|huỷ|bị hủy|hủy đơn).*(bao nhiêu|mấy|đếm)",
        "Đếm số lượng đơn hàng bị hủy trong kỳ"
    ),
    (
        "TPL_06_PEAK_MAX_DAY",
        r"(ngày nào|hôm nào).*(cao nhất|nhiều nhất|đỉnh nhất|nhiều tiền nhất)",
        "Tìm ngày có doanh thu hoặc số đơn cao nhất"
    ),
    (
        "TPL_07_TOP_PRODUCT_QUANTITY",
        r"(bán ra|bán được).*(bao nhiêu|mấy).*(ly|chai|cây|hộp|chiếc|lon|bịch|gói|bát|phần|đĩa)",
        "Tính tổng số lượng bán ra của sản phẩm cụ thể"
    ),
    (
        "TPL_08_INVENTORY_VALUATION",
        r"(còn dư|tồn kho|hàng tồn).*(giá trị|giá vốn|đáng bao nhiêu|tiền)",
        "Định giá tồn kho theo ngày hoặc cuối kỳ"
    ),
    (
        "TPL_09_THRESHOLD_ORDERS",
        r"(đơn hàng|đơn).*(từ \d+.*trở lên|doanh thu từ)",
        "Đếm số đơn hàng đạt ngưỡng tiền tối thiểu"
    ),
    (
        "TPL_10_STAFF_PERFORMANCE",
        r"(thợ|nhân viên|nv).*(làm được|bán được|hoa hồng|doanh thu)",
        "Hiệu suất hoặc doanh số theo nhân viên/thợ"
    )
]

def classify_question(text_norm: str):
    matched_tpls = []
    for tpl_id, regex, desc in PATTERNS:
        if re.search(regex, text_norm, re.IGNORECASE):
            matched_tpls.append((tpl_id, desc))
    if not matched_tpls:
        return "TPL_UNCLASSIFIED", "Không khớp template tiêu chuẩn"
    return matched_tpls[0][0], matched_tpls[0][1]

def analyze_dataset(file_path: str, ds_name: str):
    print(f"\nAnalyzing {ds_name} from: {file_path}")
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return {}
    
    with open(file_path, "r", encoding="utf-8") as f:
        records = [json.loads(line) for line in f]
        
    counts = Counter()
    store_dist = Counter()
    sample_matches = {}
    
    for r in records:
        qid = r.get("id") or r.get("question_id")
        bid = r.get("business_id", "unknown")
        raw_q = r.get("question") or r.get("question_text", "")
        norm_q = normalize_vietnamese(raw_q)
        
        tpl_id, desc = classify_question(norm_q)
        counts[tpl_id] += 1
        store_dist[bid] += 1
        
        if tpl_id not in sample_matches:
            sample_matches[tpl_id] = (raw_q, norm_q)
            
    return {
        "total": len(records),
        "counts": counts,
        "samples": sample_matches
    }

def main():
    print("=" * 80)
    print("DATAMATE V4.0 — VIETNAMESE NORMALIZER & TEMPLATE INDUCTION")
    print("=" * 80)
    
    train_res = analyze_dataset(TRAIN_Q_FILE, "TRAIN (3,000 Questions)")
    pub_res = analyze_dataset(PUBLIC_Q_FILE, "PUBLIC TEST (1,000 Questions)")
    
    print("\n" + "=" * 80)
    print(f"{'PATTERN ID':<25} | {'TRAIN COUNT':<12} | {'PUBLIC COUNT':<12} | {'EST. COVERAGE':<12}")
    print("=" * 80)
    
    all_tpls = [p[0] for p in PATTERNS] + ["TPL_UNCLASSIFIED"]
    
    total_train = train_res.get("total", 1)
    total_pub = pub_res.get("total", 1)
    
    matched_train = 0
    matched_pub = 0
    
    for tpl in all_tpls:
        c_tr = train_res["counts"].get(tpl, 0)
        c_pb = pub_res["counts"].get(tpl, 0)
        cov_pb = f"{c_pb / total_pub * 100:.1f}%"
        print(f"{tpl:<25} | {c_tr:<12} | {c_pb:<12} | {cov_pb:<12}")
        if tpl != "TPL_UNCLASSIFIED":
            matched_train += c_tr
            matched_pub += c_pb
            
    print("-" * 80)
    print(f"{'TOTAL CLASSIFIED':<25} | {matched_train:<12} | {matched_pub:<12} | {matched_pub / total_pub * 100:.1f}%")
    print(f"{'UNCLASSIFIED':<25} | {train_res['counts'].get('TPL_UNCLASSIFIED',0):<12} | {pub_res['counts'].get('TPL_UNCLASSIFIED',0):<12} | {pub_res['counts'].get('TPL_UNCLASSIFIED',0) / total_pub * 100:.1f}%")

    print("\n=== SAMPLE MATCHES PER PATTERN ===")
    for tpl in all_tpls:
        if tpl in pub_res["samples"]:
            raw, norm = pub_res["samples"][tpl]
            print(f"\n[{tpl}]")
            print(f"  Raw:  {raw}")
            print(f"  Norm: {norm}")

if __name__ == "__main__":
    main()
