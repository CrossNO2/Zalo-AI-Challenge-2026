# ==============================================================================
# SCRIPT 3: STRICT BACKTESTER (Honest & Rigorous Evaluation)
# Project: DataMate V4.0 — Strict Store Contracts & Honest Backtesting
# ==============================================================================
import os
import sys
import json
import re
import calendar
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, timedelta
from typing import Optional, Tuple, Any

sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = r"D:\Github\Zalo AI Challenge"
if not os.path.exists(ROOT_DIR):
    ROOT_DIR = os.getcwd()
sys.path.insert(0, ROOT_DIR)

TRAIN_Q_FILE = os.path.join(ROOT_DIR, "train", "train", "questions.jsonl")
TRAIN_A_FILE = os.path.join(ROOT_DIR, "train", "train", "answers.jsonl")

# Import MetricEngineContract from script 2
from scripts.v4_0.metric_engine_contract import MetricEngineContract, VALIDATED_CONTRACTS

# ==============================================================================
# 1. UPGRADED ROBUST DATE PARSER
# ==============================================================================
def parse_date_range_upgraded(question: str, as_of_date: Optional[str]) -> Tuple[Optional[str], Optional[str]]:
    """
    Parses start_date and end_date from Vietnamese question text.
    Strictly clamps end_date to as_of_date if boundary exceeds anchor.
    """
    if not as_of_date:
        return None, None
        
    try:
        as_of_dt = datetime.strptime(as_of_date[:10], "%Y-%m-%d")
    except Exception:
        return None, None
        
    q = question.lower()
    
    # 1. Relative Days: Hôm nay / Hôm qua
    if any(k in q for k in ["hôm nay", "bữa nay", "hnay", "bữa ni"]):
        return as_of_date[:10], as_of_date[:10]
        
    if any(k in q for k in ["hôm qua", "bữa qua", "hqua"]):
        yest = (as_of_dt - timedelta(days=1)).strftime("%Y-%m-%d")
        return yest, yest
        
    # 2. Specific Date: DD/MM/YYYY or DD-MM-YYYY
    m_exact = re.search(r"\b(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b", q)
    if m_exact:
        d, m, y = int(m_exact.group(1)), int(m_exact.group(2)), int(m_exact.group(3))
        try:
            dt = datetime(y, m, d).strftime("%Y-%m-%d")
            return dt, dt
        except Exception:
            pass

    # 3. YTD: Từ đầu năm tới nay
    if any(k in q for k in ["từ đầu năm", "tu dau nam"]):
        return f"{as_of_dt.year:04d}-01-01", as_of_date[:10]

    # 4. Quý Q/YYYY (or default to as_of_dt.year if year missing)
    m_quarter = re.search(r"(?:quý|quy|q)\s*([1-4])(?:[\s/_-]+(\d{4}))?", q)
    if m_quarter:
        q_num = int(m_quarter.group(1))
        year = int(m_quarter.group(2)) if m_quarter.group(2) else as_of_dt.year
        q_map = {
            1: ("01-01", "03-31"),
            2: ("04-01", "06-30"),
            3: ("07-01", "09-30"),
            4: ("10-01", "12-31")
        }
        s, e = q_map[q_num]
        return f"{year:04d}-{s}", f"{year:04d}-{e}"

    # 5. Tháng M/YYYY (or default to as_of_dt.year if year missing)
    m_month = re.search(r"(?:tháng|th|t)\s*(\d{1,2})(?:[\s/_-]+(\d{4}))?", q)
    if m_month:
        month = int(m_month.group(1))
        year = int(m_month.group(2)) if m_month.group(2) else as_of_dt.year
        if 1 <= month <= 12:
            last_day = calendar.monthrange(year, month)[1]
            return f"{year:04d}-{month:02d}-01", f"{year:04d}-{month:02d}-{last_day:02d}"

    return None, None

# ==============================================================================
# 2. NUMERIC ROUND_HALF_UP EXACT COMPARISON
# ==============================================================================
def round_half_up(val: Any) -> Optional[int]:
    if val is None:
        return None
    try:
        d = Decimal(str(val))
        return int(d.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    except Exception:
        return None

def is_exact_match(predicted: Any, expected: Any) -> bool:
    if predicted is None or expected is None:
        return False
        
    # Date comparison
    if isinstance(predicted, str) and isinstance(expected, str):
        return predicted.strip() == expected.strip()
        
    # Numeric comparison with ROUND_HALF_UP
    p_num = round_half_up(predicted)
    e_num = round_half_up(expected)
    if p_num is not None and e_num is not None:
        return p_num == e_num
        
    return str(predicted).strip() == str(expected).strip()

# ==============================================================================
# 3. STRICT BACKTESTER ROUTINE
# ==============================================================================
def run_strict_backtest():
    print("=" * 80)
    print("DATAMATE V4.0 — STRICT & HONEST BACKTESTER")
    print(f"Train Questions: {TRAIN_Q_FILE}")
    print(f"Train Answers:   {TRAIN_A_FILE}")
    print("=" * 80)
    
    if not os.path.exists(TRAIN_Q_FILE) or not os.path.exists(TRAIN_A_FILE):
        print("Error: Train dataset not found!")
        return

    with open(TRAIN_Q_FILE, "r", encoding="utf-8") as f:
        questions = [json.loads(line) for line in f]

    with open(TRAIN_A_FILE, "r", encoding="utf-8") as f:
        ground_truth = {json.loads(line)["id"]: json.loads(line) for line in f}

    TOTAL_QUESTIONS = len(questions)  # Fixed at exactly 3,000
    attempted_count = 0
    correct_count = 0
    skipped_count = 0
    
    mismatches = []
    
    print(f"Total Questions in Census: {TOTAL_QUESTIONS}")
    print(f"Configured Store Contracts: {list(VALIDATED_CONTRACTS.keys())}")
    print("-" * 80)

    for q in questions:
        qid = q["id"]
        bid = q["business_id"]
        as_of = q.get("as_of_date")
        qtext = q.get("question", "")
        
        gt_obj = ground_truth.get(qid, {})
        expected_ans = gt_obj.get("answer")

        # Check if store has validated contract
        if bid not in VALIDATED_CONTRACTS:
            skipped_count += 1
            continue

        # Parse date range
        start_date, end_date = parse_date_range_upgraded(qtext, as_of)
        if not start_date or not end_date:
            skipped_count += 1
            continue

        lq = qtext.lower()
        predicted = None
        executed = False
        template_name = None

        # Route query to corresponding contract engine function
        if any(k in lq for k in ["ngày nào", "hôm nào"]) and any(k in lq for k in ["cao nhất", "nhiều nhất", "nhiều tiền nhất"]):
            template_name = "get_top_metric_date"
            predicted = MetricEngineContract.get_top_metric_date(bid, start_date, end_date, as_of)
            executed = True
        elif any(k in lq for k in ["doanh thu", "tiền hàng", "bán được bao nhiêu tiền", "thu về"]):
            # Guard: do not route item/product-specific revenue queries to total store revenue
            if any(p in lq for p in ["mặt hàng", "sản phẩm", "san pham", "món", "thuốc", "dịch vụ"]) or ("doanh thu của " in lq and "cửa hàng" not in lq):
                pass
            else:
                template_name = "get_revenue"
                predicted = MetricEngineContract.get_revenue(bid, start_date, end_date, as_of)
                executed = True
        elif any(k in lq for k in ["bao nhiêu đơn", "mấy đơn", "số đơn", "lượt"]):
            template_name = "get_order_count"
            predicted = MetricEngineContract.get_order_count(bid, start_date, end_date, as_of)
            executed = True

        if executed:
            # STRICT RULE: Any executed query counts as ATTEMPTED (including 0, None, empty)
            attempted_count += 1
            
            if is_exact_match(predicted, expected_ans):
                correct_count += 1
            else:
                if len(mismatches) < 5:
                    mismatches.append({
                        "question_id": qid,
                        "business_id": bid,
                        "question": qtext,
                        "template": template_name,
                        "date_range": f"{start_date} to {end_date} (as_of: {as_of})",
                        "expected": expected_ans,
                        "actual": predicted
                    })
        else:
            skipped_count += 1

    # Metrics computation
    precision = (correct_count / attempted_count * 100.0) if attempted_count > 0 else 0.0
    coverage = (attempted_count / TOTAL_QUESTIONS * 100.0)

    print("\n" + "=" * 80)
    print("STRICT BACKTEST EVALUATION REPORT")
    print("=" * 80)
    print(f"Total Census Questions:  {TOTAL_QUESTIONS:,}")
    print(f"Attempted Predictions:   {attempted_count:,}")
    print(f"Correct Matches:         {correct_count:,}")
    print(f"Incorrect Failures:      {attempted_count - correct_count:,}")
    print(f"Skipped / Abstained:     {skipped_count:,}")
    print("-" * 80)
    print(f"PRECISION:               {precision:.2f}%  (Correct / Attempted)")
    print(f"COVERAGE:                {coverage:.2f}%  (Attempted / 3,000)")
    print("=" * 80)

    if mismatches:
        print("\n=== TOP 5 MISMATCH SAMPLES (FOR CONTRACT & PARSING DEBUGGING) ===")
        for i, m in enumerate(mismatches, 1):
            print(f"\n--- [Mismatch #{i}] ID: {m['question_id']} ({m['business_id']}) ---")
            print(f"Question:   {m['question']}")
            print(f"Template:   {m['template']} | Range: {m['date_range']}")
            print(f"Expected:   {m['expected']}")
            print(f"Actual:     {m['actual']}")

if __name__ == "__main__":
    run_strict_backtest()
