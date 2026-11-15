# ==============================================================================
# SCRIPT 3: THE V4.0 EVALUATOR & INFERENCE ENGINE
# Project: DataMate V4.0 — End-to-End Maximum Coverage Pipeline
# ==============================================================================
import os
import sys
import json
import re
import csv
import sqlite3
import argparse
from datetime import datetime, timedelta
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = r"D:\Github\Zalo AI Challenge"
if not os.path.exists(ROOT_DIR):
    ROOT_DIR = os.getcwd()

TRAIN_Q_FILE = os.path.join(ROOT_DIR, "train", "train", "questions.jsonl")
TRAIN_A_FILE = os.path.join(ROOT_DIR, "train", "train", "answers.jsonl")
PUBLIC_Q_FILE = os.path.join(ROOT_DIR, "data", "public_test", "questions.jsonl")
if not os.path.exists(PUBLIC_Q_FILE):
    PUBLIC_Q_FILE = os.path.join(ROOT_DIR, "public_test", "public_test", "questions.jsonl")

SUBMISSION_DIR = os.path.join(ROOT_DIR, "submissions", "v4_0")
os.makedirs(SUBMISSION_DIR, exist_ok=True)
SUBMISSION_FILE = os.path.join(SUBMISSION_DIR, "submission.jsonl")

def parse_money(val):
    if pd.isna(val) or val is None:
        return 0.0
    s = str(val).strip().lower().replace("đ", "").replace("d", "").strip()
    if 'tr' in s:
        m = re.match(r"^(\d+(?:[.,]\d+)?)\s*tr\s*(\d+)?$", s)
        if m:
            tr = float(m.group(1).replace(",", "."))
            rest = float(m.group(2)) if m.group(2) else 0.0
            return tr * 1000000.0 + rest * 1000.0
    if 'k' in s:
        return float(s.replace("k", "").strip().replace(",", ".")) * 1000.0
    s = s.replace(".", "").replace(",", "").replace(" ", "").strip()
    try:
        return float(s)
    except:
        return 0.0

def parse_date_str(val):
    if pd.isna(val) or val is None:
        return None
    s = str(val).strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}", s):
        return s[:10]
    m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})", s)
    if m:
        return f"{int(m.group(3)):04d}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"
    m2 = re.match(r"^(\d{1,2})\s*thg\s*(\d{1,2})\s*(\d{4})", s, re.IGNORECASE)
    if m2:
        return f"{int(m2.group(3)):04d}-{int(m2.group(2)):02d}-{int(m2.group(1)):02d}"
    return None

# ==============================================================================
# CLASS QUERY ENGINE: DATA ACCESS & TEMPLATES
# ==============================================================================
class QueryEngine:
    _store_cache = {}

    @classmethod
    def get_store_df(cls, store_id: str, is_train: bool = True):
        cache_key = f"{store_id}_{'train' if is_train else 'pub'}"
        if cache_key in cls._store_cache:
            return cls._store_cache[cache_key]

        base_dir = os.path.join(ROOT_DIR, "train", "train", "data", store_id) if is_train else os.path.join(ROOT_DIR, "data", "public_test", "data", store_id)
        if not os.path.exists(base_dir) and not is_train:
            base_dir = os.path.join(ROOT_DIR, "public_test", "public_test", "data", store_id)
        if not os.path.exists(base_dir):
            return None

        # Look for candidate order file
        csv_files = [f for f in os.listdir(base_dir) if f.endswith(".csv")]
        order_csv = None
        for cf in csv_files:
            lcf = cf.lower()
            if any(k in lcf for k in ["hoa_don", "hoadon", "don_hang", "donhang", "sales", "banhang"]):
                order_csv = cf
                break
        if not order_csv and csv_files:
            order_csv = csv_files[0]

        if not order_csv:
            return None

        file_path = os.path.join(base_dir, order_csv)
        try:
            df = pd.read_csv(file_path, low_memory=False)
        except Exception:
            return None

        # Filter out summary rows
        for col in df.columns:
            if df[col].dtype == object and df[col].astype(str).str.startswith("Tổng ngày").any():
                df = df[~df[col].astype(str).str.startswith("Tổng ngày")].copy()

        # Identify Date Column
        date_col = None
        for c in df.columns:
            lc = c.lower()
            if any(k in lc for k in ["ngày", "ngay", "date", "thời gian", "thoigian"]):
                date_col = c
                break
        if date_col:
            df["_clean_date"] = df[date_col].apply(parse_date_str)
        else:
            df["_clean_date"] = None

        # Identify Revenue / Money Column
        # Prefer net settlement columns (TongTien, TongThanhToan, Thành tiền, Giá trị hàng)
        money_col = None
        priority_money_cols = ["tongtien", "tongthanhtoan", "thành tiền", "thanh tien", "giá trị hàng", "gia tri hang", "tiền hàng", "tổng tiền"]
        for pmc in priority_money_cols:
            for c in df.columns:
                if c.lower().replace(" ", "").replace("_", "") == pmc.replace(" ", "").replace("_", ""):
                    money_col = c
                    break
            if money_col:
                break
        if not money_col:
            for c in df.columns:
                if any(k in c.lower() for k in ["tiền", "tien", "amount", "giá trị"]):
                    money_col = c
                    break

        if money_col:
            df["_clean_money"] = df[money_col].apply(parse_money)
        else:
            df["_clean_money"] = 0.0

        # Identify Order ID column
        id_col = None
        for c in df.columns:
            lc = c.lower()
            if any(k in lc for k in ["mã", "ma", "số ct", "so ct", "bill", "code", "id", "order"]):
                id_col = c
                break
        df["_order_id"] = df[id_col] if id_col else df.index

        # Filter out cancelled / returned orders
        status_col = None
        for c in df.columns:
            lc = c.lower()
            if any(k in lc for k in ["trạng thái", "trangthai", "tình trạng", "tinhtrang", "tiến độ", "xử lý"]):
                status_col = c
                break
        if status_col:
            cancel_mask = df[status_col].astype(str).str.lower().str.contains(r"hủy|huỷ|trả|cancel|return")
            df = df[~cancel_mask].copy()

        cls._store_cache[cache_key] = df
        return df

    # TEMPLATE 1: REVENUE BY DATE RANGE
    @classmethod
    def get_revenue_by_date_range(cls, store_id: str, start_date: str, end_date: str, is_train: bool = True) -> int:
        df = cls.get_store_df(store_id, is_train=is_train)
        if df is None or "_clean_date" not in df or "_clean_money" not in df:
            return 0
        mask = (df["_clean_date"] >= start_date) & (df["_clean_date"] <= end_date)
        tot = df[mask]["_clean_money"].sum()
        return int(round(tot))

    # TEMPLATE 2: ORDER COUNT BY DATE RANGE
    @classmethod
    def get_order_count_by_date_range(cls, store_id: str, start_date: str, end_date: str, is_train: bool = True) -> int:
        df = cls.get_store_df(store_id, is_train=is_train)
        if df is None or "_clean_date" not in df:
            return 0
        mask = (df["_clean_date"] >= start_date) & (df["_clean_date"] <= end_date)
        cnt = df[mask]["_order_id"].nunique()
        return int(cnt)

    # TEMPLATE 3: MAX REVENUE DATE
    @classmethod
    def get_max_date_by_revenue(cls, store_id: str, start_date: str, end_date: str, is_train: bool = True) -> str:
        df = cls.get_store_df(store_id, is_train=is_train)
        if df is None or "_clean_date" not in df or "_clean_money" not in df:
            return ""
        mask = (df["_clean_date"] >= start_date) & (df["_clean_date"] <= end_date)
        sub = df[mask]
        if sub.empty:
            return ""
        grp = sub.groupby("_clean_date")["_clean_money"].sum()
        if grp.empty:
            return ""
        # Sort descending by rev, tie-break by date asc
        sorted_dates = sorted(grp.items(), key=lambda x: (-x[1], x[0]))
        return sorted_dates[0][0]

# ==============================================================================
# DATE RANGE EXTRACTOR FROM QUESTION TEXT
# ==============================================================================
def extract_time_range(question: str, as_of_date: str):
    q = question.lower()
    as_of_dt = datetime.strptime(as_of_date, "%Y-%m-%d") if as_of_date else None
    
    # 1. Hôm nay / Hôm qua
    if "hôm nay" in q or "bữa nay" in q or "hnay" in q or "bữa ni" in q:
        if as_of_date:
            return as_of_date, as_of_date
    if "hôm qua" in q or "bữa qua" in q or "hqua" in q:
        if as_of_dt:
            yest = (as_of_dt - timedelta(days=1)).strftime("%Y-%m-%d")
            return yest, yest

    # 2. Specific Month: Tháng M/YYYY hoặc T M / YYYY
    m_month = re.search(r"(?:tháng|th|t)\s*(\d{1,2})(?:[\s/_-]+(\d{4}))?", q)
    if m_month:
        month = int(m_month.group(1))
        year = int(m_month.group(2)) if m_month.group(2) else (as_of_dt.year if as_of_dt else 2025)
        if 1 <= month <= 12:
            import calendar
            last_day = calendar.monthrange(year, month)[1]
            return f"{year:04d}-{month:02d}-01", f"{year:04d}-{month:02d}-{last_day:02d}"

    # 3. Quarter: Quý Q/YYYY
    m_quarter = re.search(r"(?:quý|quy|q)\s*([1-4])(?:[\s/_-]+(\d{4}))?", q)
    if m_quarter:
        q_num = int(m_quarter.group(1))
        year = int(m_quarter.group(2)) if m_quarter.group(2) else (as_of_dt.year if as_of_dt else 2025)
        q_map = {
            1: ("01-01", "03-31"),
            2: ("04-01", "06-30"),
            3: ("07-01", "09-30"),
            4: ("10-01", "12-31")
        }
        s, e = q_map[q_num]
        return f"{year:04d}-{s}", f"{year:04d}-{e}"

    # 4. YTD: Từ đầu năm
    if "từ đầu năm" in q or "tu dau nam" in q:
        if as_of_dt:
            return f"{as_of_dt.year:04d}-01-01", as_of_date

    return None, None

# ==============================================================================
# MAIN ROUTINE: TEST VS INFERENCE MODES
# ==============================================================================
def run_test_mode():
    print("=" * 80)
    print("DATAMATE V4.0 — EVALUATION & BACKTEST ON TRAIN DATASET")
    print(f"Questions: {TRAIN_Q_FILE}")
    print(f"Answers:   {TRAIN_A_FILE}")
    print("=" * 80)
    
    if not os.path.exists(TRAIN_A_FILE) or not os.path.exists(TRAIN_Q_FILE):
        print("Error: Train dataset not found!")
        return

    with open(TRAIN_A_FILE, "r", encoding="utf-8") as f:
        ground_truth = {json.loads(line)["id"]: json.loads(line) for line in f}

    with open(TRAIN_Q_FILE, "r", encoding="utf-8") as f:
        questions = [json.loads(line) for line in f]

    total_tested = 0
    correct_count = 0
    tpl_stats = {"REV": [0, 0], "CNT": [0, 0], "MAX_DATE": [0, 0]}

    for q in questions:
        qid = q.get("id")
        bid = q.get("business_id")
        as_of = q.get("as_of_date")
        qtext = q.get("question", "")
        gt_obj = ground_truth.get(qid)
        if not gt_obj:
            continue
        gt_ans = gt_obj.get("answer")

        s_date, e_date = extract_time_range(qtext, as_of)
        if not s_date or not e_date:
            continue

        lq = qtext.lower()
        predicted = None
        chosen_tpl = None

        if any(k in lq for k in ["ngày nào", "hôm nào"]) and any(k in lq for k in ["cao nhất", "nhiều nhất", "nhiều tiền nhất"]):
            chosen_tpl = "MAX_DATE"
            predicted = QueryEngine.get_max_date_by_revenue(bid, s_date, e_date, is_train=True)
        elif any(k in lq for k in ["doanh thu", "tiền hàng", "bán được bao nhiêu tiền", "thu về"]):
            chosen_tpl = "REV"
            predicted = QueryEngine.get_revenue_by_date_range(bid, s_date, e_date, is_train=True)
        elif any(k in lq for k in ["bao nhiêu đơn", "mấy đơn", "số đơn"]):
            chosen_tpl = "CNT"
            predicted = QueryEngine.get_order_count_by_date_range(bid, s_date, e_date, is_train=True)

        if chosen_tpl and predicted is not None and predicted != 0 and predicted != "":
            total_tested += 1
            tpl_stats[chosen_tpl][1] += 1
            is_match = False
            if isinstance(predicted, (int, float)) and isinstance(gt_ans, (int, float)):
                is_match = (predicted == gt_ans)
            elif str(predicted).strip() == str(gt_ans).strip():
                is_match = True

            if is_match:
                correct_count += 1
                tpl_stats[chosen_tpl][0] += 1

    print("\n=== BACKTEST RESULTS ON TRAIN ===")
    print(f"Total Evaluated Template Predictions: {total_tested}")
    print(f"Total Matches:                        {correct_count}")
    overall_prec = (correct_count / total_tested * 100) if total_tested > 0 else 0.0
    print(f"OVERALL PRECISION:                    {overall_prec:.2f}%")
    print("\nBreakdown by Template:")
    for tpl, (c, t) in tpl_stats.items():
        prec = (c / t * 100) if t > 0 else 0.0
        print(f"  {tpl:<10}: Correct={c}/{t} ({prec:.2f}%)")

def run_infer_mode():
    print("=" * 80)
    print("DATAMATE V4.0 — INFERENCE ON PUBLIC TEST (1,000 Questions)")
    print(f"Output File: {SUBMISSION_FILE}")
    print("=" * 80)

    with open(PUBLIC_Q_FILE, "r", encoding="utf-8") as f:
        pub_questions = [json.loads(line) for line in f]

    submissions = []
    substantive_cnt = 0
    abstain_cnt = 0

    for q in pub_questions:
        qid = q.get("id")
        bid = q.get("business_id")
        as_of = q.get("as_of_date")
        qtext = q.get("question", "")

        s_date, e_date = extract_time_range(qtext, as_of)
        predicted = None
        ans_type = None

        if s_date and e_date:
            lq = qtext.lower()
            if any(k in lq for k in ["ngày nào", "hôm nào"]) and any(k in lq for k in ["cao nhất", "nhiều nhất", "nhiều tiền nhất"]):
                predicted = QueryEngine.get_max_date_by_revenue(bid, s_date, e_date, is_train=False)
                ans_type = "date"
            elif any(k in lq for k in ["doanh thu", "tiền hàng", "bán được bao nhiêu tiền", "thu về"]):
                predicted = QueryEngine.get_revenue_by_date_range(bid, s_date, e_date, is_train=False)
                ans_type = "number"
            elif any(k in lq for k in ["bao nhiêu đơn", "mấy đơn", "số đơn"]):
                predicted = QueryEngine.get_order_count_by_date_range(bid, s_date, e_date, is_train=False)
                ans_type = "number"

        if predicted is not None and predicted != 0 and predicted != "":
            submissions.append({
                "id": qid,
                "type": ans_type,
                "answer": predicted
            })
            substantive_cnt += 1
        else:
            submissions.append({
                "id": qid,
                "type": "abstain"
            })
            abstain_cnt += 1

    with open(SUBMISSION_FILE, "w", encoding="utf-8") as f:
        for row in submissions:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"\nSuccessfully generated submission file:")
    print(f"Path:                {SUBMISSION_FILE}")
    print(f"Total records:       {len(submissions)}")
    print(f"Substantive answers: {substantive_cnt}")
    print(f"Abstains:            {abstain_cnt}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DataMate V4.0 Evaluator & Inference Engine")
    parser.add_argument("--mode", choices=["test", "infer"], default="test", help="Execution mode: 'test' (Train backtest) or 'infer' (Public submission)")
    args = parser.parse_args()

    if args.mode == "test":
        run_test_mode()
    else:
        run_infer_mode()
