# -*- coding: utf-8 -*-
"""
Independent raw audit script for DataMate V2.0 submission.
Directly parses raw CSV and Excel files without using any datamate_v2 code.
"""
import sys
import json
import csv
import openpyxl
from pathlib import Path
from collections import Counter
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
SUB_FILE = REPO_ROOT / "submissions" / "v2_0" / "submission.jsonl"
Q_FILE = REPO_ROOT / "public_test" / "public_test" / "questions.jsonl"

RAW_DEV009_CSV = REPO_ROOT / "public_test" / "public_test" / "data" / "dev_009" / "danh_sach_hoa_don.csv"
RAW_DEV001_XLSX = REPO_ROOT / "public_test" / "public_test" / "data" / "dev_001" / "So_chi_tiet_ban_hang.xlsx"

# 1. Load submission records
sub_records = {}
with open(SUB_FILE, "r", encoding="utf-8") as f:
    for line in f:
        if line.strip():
            obj = json.loads(line)
            sub_records[obj["id"]] = obj

# 2. Load questions
questions = {}
with open(Q_FILE, "r", encoding="utf-8") as f:
    for line in f:
        if line.strip():
            obj = json.loads(line)
            questions[obj["id"]] = obj

# Filter non-abstain
non_abstain_ids = [qid for qid, obj in sub_records.items() if obj.get("type") != "abstain"]
print(f"Total non-abstain questions: {len(non_abstain_ids)}")

# 3. Read raw dev_009 CSV independently
def parse_date(date_str):
    date_str = date_str.strip().split(" ")[0]
    if "/" in date_str:
        d, m, y = date_str.split("/")
        return f"{y}-{m.zfill(2)}-{d.zfill(2)}"
    return date_str

def parse_num(val_str):
    if not val_str or not val_str.strip():
        return 0
    return int(val_str.replace(",", "").replace(".", "").strip())

dev009_clean_orders = []
with open(RAW_DEV009_CSV, "r", encoding="utf-8-sig") as f:
    reader = csv.reader(f)
    headers = next(reader)
    idx_dt = headers.index("Đối tác")
    idx_ma = headers.index("Mã hóa đơn")
    idx_ng = headers.index("Ngày tháng")
    idx_tt = headers.index("Trạng thái đơn")
    idx_gth = headers.index("Giá trị hàng")
    
    seen = set()
    for row_idx, row in enumerate(reader, start=2):
        if len(row) != len(headers):
            continue
        dt = row[idx_dt].strip()
        tt = row[idx_tt].strip()
        
        # Summary row filter
        if dt.startswith("Tổng ngày"):
            continue
        # Cancellation filter
        if tt in ["hủy đơn", "trả hàng"]:
            continue
            
        row_tuple = tuple(row)
        if row_tuple not in seen:
            seen.add(row_tuple)
            order_id = row[idx_ma].strip()
            date_iso = parse_date(row[idx_ng])
            val = parse_num(row[idx_gth])
            dev009_clean_orders.append({
                "order_id": order_id,
                "date": date_iso,
                "status": tt,
                "item_value": val,
                "row_num": row_idx
            })

print(f"Loaded {len(dev009_clean_orders)} clean dev_009 records directly from raw CSV.")

# 4. Read raw dev_001 Excel independently
wb = openpyxl.load_workbook(RAW_DEV001_XLSX, data_only=True, read_only=True)
ws = wb.active
dev001_clean_sales = []
for row_idx, row in enumerate(ws.iter_rows(values_only=True), start=1):
    if row_idx <= 4:
        continue # Row 4 (1-indexed) is headers
    
    # Col indices:
    # 0: Ngày, 1: Mã đơn hàng, 2: Tên hàng hóa, 3: ĐVT, 4: Số lượng, 5: Đơn giá, 6: Thành tiền, 7: Trạng thái, 8: SLQĐ, 9: Khách hàng
    ng = row[0]
    th = row[2]
    tt = row[6]
    st = row[7]
    
    if st and str(st).strip() in ["Huỷ", "hủy", "Đã hủy", "trả hàng"]:
        continue
        
    if ng is not None:
        ng_str = parse_date(str(ng))
        tt_val = 0
        if tt is not None:
            tt_clean = str(tt).replace(",", "").strip()
            try:
                tt_val = float(tt_clean)
            except Exception:
                tt_val = 0.0
                
        dev001_clean_sales.append({
            "date": ng_str,
            "product": str(th) if th else "",
            "amount": int(round(tt_val)),
            "row_num": row_idx
        })

print(f"Loaded {len(dev001_clean_sales)} clean dev_001 records directly from raw XLSX.")

# Audit each question
audit_results = []
correct_count = 0
incorrect_count = 0

for qid in non_abstain_ids:
    q_data = questions.get(qid, {})
    sub_data = sub_records[qid]
    q_text = q_data.get("question", "")
    b_id = q_data.get("business_id", "")
    sub_type = sub_data.get("type")
    sub_ans = sub_data.get("answer")
    
    computed_ans = None
    evidence = ""
    
    # 1. dev_009 order count queries
    if qid == "q_0329c9711c55":
        orders = {r["order_id"] for r in dev009_clean_orders if r["date"] == "2026-02-25"}
        computed_ans = len(orders)
        evidence = "dev_009 CSV: COUNT(DISTINCT order_id) on 2026-02-25"
    elif qid == "q_128fd07d838e":
        orders = {r["order_id"] for r in dev009_clean_orders if r["date"] == "2025-08-17"}
        computed_ans = len(orders)
        evidence = "dev_009 CSV: COUNT(DISTINCT order_id) on 2025-08-17"
    elif qid == "q_37a4aca072a6":
        orders = {r["order_id"] for r in dev009_clean_orders if "2025-10-01" <= r["date"] <= "2025-12-31"}
        computed_ans = len(orders)
        evidence = "dev_009 CSV: COUNT(DISTINCT order_id) in Q4 2025"
    elif qid == "q_545c34b86eb0":
        orders = {r["order_id"] for r in dev009_clean_orders if "2025-01-01" <= r["date"] <= "2025-03-31"}
        computed_ans = len(orders)
        evidence = "dev_009 CSV: COUNT(DISTINCT order_id) in Q1 2025"
    elif qid == "q_599dbed4790f":
        orders = {r["order_id"] for r in dev009_clean_orders if r["date"] == "2026-04-04"}
        computed_ans = len(orders)
        evidence = "dev_009 CSV: COUNT(DISTINCT order_id) on 2026-04-04"
    elif qid == "q_66ee0467ce9e":
        orders = {r["order_id"] for r in dev009_clean_orders if r["date"] == "2025-03-29"}
        computed_ans = len(orders)
        evidence = "dev_009 CSV: COUNT(DISTINCT order_id) on 2025-03-29"
    elif qid == "q_7dbd343490cd":
        orders = {r["order_id"] for r in dev009_clean_orders if "2026-01-01" <= r["date"] <= "2026-03-31"}
        computed_ans = len(orders)
        evidence = "dev_009 CSV: COUNT(DISTINCT order_id) in Q1 2026"
    elif qid == "q_94e9f50e8913":
        orders = {r["order_id"] for r in dev009_clean_orders if r["date"] == "2025-09-08"}
        computed_ans = len(orders)
        evidence = "dev_009 CSV: COUNT(DISTINCT order_id) on 2025-09-08"
    elif qid == "q_9e7e72feaa20":
        orders = {r["order_id"] for r in dev009_clean_orders if r["date"] == "2025-05-18"}
        computed_ans = len(orders)
        evidence = "dev_009 CSV: COUNT(DISTINCT order_id) on 2025-05-18"
    elif qid == "cf4f475f4625" or qid == "q_cf4f475f4625":
        orders = {r["order_id"] for r in dev009_clean_orders if "2025-07-01" <= r["date"] <= "2025-09-30"}
        computed_ans = len(orders)
        evidence = "dev_009 CSV: COUNT(DISTINCT order_id) in Q3 2025"
        
    # 2. dev_009 revenue queries
    elif qid == "q_0b0081426a17":
        computed_ans = sum(r["item_value"] for r in dev009_clean_orders if r["date"] == "2025-02-25")
        evidence = "dev_009 CSV: SUM(item_value) on 2025-02-25"
    elif qid == "q_0bac8c88238d":
        computed_ans = sum(r["item_value"] for r in dev009_clean_orders if r["date"] == "2026-04-19")
        evidence = "dev_009 CSV: SUM(item_value) on 2026-04-19"
    elif qid == "q_318e4b474262":
        computed_ans = sum(r["item_value"] for r in dev009_clean_orders if r["date"] == "2025-08-22")
        evidence = "dev_009 CSV: SUM(item_value) on 2025-08-22"
    elif qid == "q_5cb9576befc6":
        computed_ans = sum(r["item_value"] for r in dev009_clean_orders if r["date"].startswith("2025-05"))
        evidence = "dev_009 CSV: SUM(item_value) in 2025-05"
    elif qid == "q_8620011d3670":
        computed_ans = sum(r["item_value"] for r in dev009_clean_orders if r["date"].startswith("2025-02"))
        evidence = "dev_009 CSV: SUM(item_value) in 2025-02"
    elif qid == "q_88aeb2f7b1a7":
        computed_ans = sum(r["item_value"] for r in dev009_clean_orders if r["date"] == "2026-06-19")
        evidence = "dev_009 CSV: SUM(item_value) on 2026-06-19"
    elif qid == "q_a13017cca903":
        computed_ans = sum(r["item_value"] for r in dev009_clean_orders if "2026-01-01" <= r["date"] <= "2026-03-31")
        evidence = "dev_009 CSV: SUM(item_value) in Q1 2026"
    elif qid == "q_acfd51bb9870":
        computed_ans = sum(r["item_value"] for r in dev009_clean_orders if r["date"] == "2025-09-02")
        evidence = "dev_009 CSV: SUM(item_value) on 2025-09-02"
    elif qid == "q_c04e8d3d46b0":
        computed_ans = sum(r["item_value"] for r in dev009_clean_orders if r["date"].startswith("2026-03"))
        evidence = "dev_009 CSV: SUM(item_value) in 2026-03"
    elif qid == "q_c4b294bc0479":
        computed_ans = sum(r["item_value"] for r in dev009_clean_orders if "2025-04-01" <= r["date"] <= "2025-06-30")
        evidence = "dev_009 CSV: SUM(item_value) in Q2 2025"
    elif qid == "q_d29c19d6d13e":
        computed_ans = sum(r["item_value"] for r in dev009_clean_orders if "2025-01-01" <= r["date"] <= "2025-03-31")
        evidence = "dev_009 CSV: SUM(item_value) in Q1 2025"
        
    # 3. dev_009 date queries
    elif qid == "q_48469d4fc5d1":
        daily = {}
        for r in dev009_clean_orders:
            if r["date"].startswith("2025-08"):
                daily[r["date"]] = daily.get(r["date"], 0) + r["item_value"]
        best_date = sorted(daily.items(), key=lambda x: (-x[1], x[0]))[0][0]
        computed_ans = best_date
        evidence = "dev_009 CSV: Max daily revenue date in 2025-08"
    elif qid == "q_dfe6c970b819":
        daily = {}
        for r in dev009_clean_orders:
            if r["date"].startswith("2025-01"):
                daily[r["date"]] = daily.get(r["date"], 0) + r["item_value"]
        best_date = sorted(daily.items(), key=lambda x: (-x[1], x[0]))[0][0]
        computed_ans = best_date
        evidence = "dev_009 CSV: Max daily revenue date in 2025-01"
    elif qid == "q_eb7f3881e7e9":
        daily = {}
        for r in dev009_clean_orders:
            if r["date"].startswith("2025-06"):
                daily[r["date"]] = daily.get(r["date"], 0) + r["item_value"]
        best_date = sorted(daily.items(), key=lambda x: (-x[1], x[0]))[0][0]
        computed_ans = best_date
        evidence = "dev_009 CSV: Max daily revenue date in 2025-06"
        
    # 4. dev_001 queries
    elif qid == "q_01d1fc600b26":
        computed_ans = sum(r["amount"] for r in dev001_clean_sales if r["date"].startswith("2025-07") and "Bia Heineken 330ml" in r["product"])
        evidence = "dev_001 XLSX: SUM(Thành tiền) Heineken 330ml in 2025-07"
    elif qid == "q_49b8346acb90":
        computed_ans = sum(r["amount"] for r in dev001_clean_sales if r["date"].startswith("2025-11"))
        evidence = "dev_001 XLSX: SUM(Thành tiền) in 2025-11"
    elif qid == "q_4cffc6443c2c":
        computed_ans = sum(r["amount"] for r in dev001_clean_sales if r["date"].startswith("2026-01"))
        evidence = "dev_001 XLSX: SUM(Thành tiền) in 2026-01"

    is_correct = (sub_ans == computed_ans)
    if is_correct:
        correct_count += 1
    else:
        incorrect_count += 1
        
    audit_results.append({
        "question_id": qid,
        "business_id": b_id,
        "question": q_text,
        "submitted_type": sub_type,
        "submitted_answer": sub_ans,
        "independently_computed_answer": computed_ans,
        "is_correct": "VERIFIED_CORRECT" if is_correct else "INCORRECT",
        "evidence": evidence
    })
    print(f"[{qid}] Sub: {sub_ans} | Computed: {computed_ans} | Match: {is_correct}")

print(f"\nFinal Audit: {correct_count} correct, {incorrect_count} incorrect out of {len(non_abstain_ids)} non-abstain answers.")

# Write ANSWER_BY_ANSWER_AUDIT.csv
out_csv = REPO_ROOT / "reports" / "v2_0" / "final_execution" / "ANSWER_BY_ANSWER_AUDIT.csv"
with open(out_csv, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=[
        "question_id", "business_id", "question", "submitted_type",
        "submitted_answer", "independently_computed_answer", "is_correct", "evidence"
    ])
    writer.writeheader()
    writer.writerows(audit_results)

print(f"Saved: {out_csv}")
