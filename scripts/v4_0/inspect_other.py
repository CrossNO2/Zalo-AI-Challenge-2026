import json
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")

with open("train/train/questions.jsonl", encoding="utf-8") as f:
    questions = [json.loads(line) for line in f]

with open("train/train/answers.jsonl", encoding="utf-8") as f:
    answers = {json.loads(line)["id"]: json.loads(line) for line in f}

num_other = []
pct_other = []

for q in questions:
    txt = q["question"].lower()
    a = answers[q["id"]]
    atype = a.get("type")
    
    if atype == "number":
        # check if it was categorized
        if not any(k in txt for k in ["nhập hàng", "phiếu nhập", "mua vào", "chi phí", "giá bao nhiêu", "bán giá", "đơn giá", 
                                      "bán được mấy", "bao nhiêu gói", "bao nhiêu chai", "bao nhiêu lon", "bao nhiêu bao", "số lượng", "mấy quả", "mấy lon",
                                      "trung bình", "bình quân", "bao nhiêu đơn", "mấy đơn", "số đơn", "doanh thu", "tiền hàng", "bán được", "thu về",
                                      "nợ", "công nợ", "khách", "khách hàng", "lợi nhuận", "tiền lời"]):
            num_other.append((q["id"], q["question"], a.get("answer")))
    elif atype == "percent":
        if not any(k in txt for k in ["hủy", "huy", "so với", "thay đổi", "tăng trưởng", "giảm", "phần của", "chiếm", "trong tổng", "tỉ trọng", "trả góp", "nợ"]):
            pct_other.append((q["id"], q["question"], a.get("answer")))

print(f"Num other sample (total {len(num_other)}):")
for qid, qtext, ans in num_other[:20]:
    print(f"  [{qid}] Q: {qtext} | A: {ans}")

print(f"\nPct other sample (total {len(pct_other)}):")
for qid, qtext, ans in pct_other[:20]:
    print(f"  [{qid}] Q: {qtext} | A: {ans}")
