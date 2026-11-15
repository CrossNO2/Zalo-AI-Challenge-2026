import os
import sys
import json
import sqlite3
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

with open("submissions/v2_6/submission.jsonl", "r", encoding="utf-8") as f:
    v2_6_dict = {json.loads(line.strip())["id"]: json.loads(line.strip()) for line in f}

with open("public_test/public_test/questions.jsonl", "r", encoding="utf-8") as f:
    pub_q = {json.loads(line)["id"]: json.loads(line) for line in f}

df = pd.read_csv("reports/v2_6/ANSWER_BY_ANSWER_AUDIT.csv")

# 1. Check dev_006 TongTienHang vs TongThanhToan
conn6 = sqlite3.connect("public_test/public_test/data/dev_006/pos.sqlite")
cur6 = conn6.cursor()

print("=== CHECKING DEV_006 REVENUE QUESTIONS ===")
d6_rev_qs = [
    ("q_57632dfbe478", "2025-11", "11-2025 tiệm bán đc bnhiu tiền?"),
    ("q_f823bf8a8442", "2025-10", "Doanh thu T10/2025 được bao nhiêu?"),
    ("q_9ed7874d83b8", "2025-Q2", "quy 2/2025 doanh thu tiem minh duoc bao nhieu"),
    ("q_e5fc1ce4c0a1", "2025-07-06", "hom nay doanh thu cua hang bao nhieu?"),
    ("q_d8706faef72f", "2026-06-17", "Hqua bán được nhiêu tiền z?")
]

for qid, period, text in d6_rev_qs:
    submitted = v2_6_dict[qid].get("answer")
    if period == "2025-Q2":
        cur6.execute("SELECT SUM(TongThanhToan), SUM(TongTienHang) FROM don_hang WHERE (ThoiGianLap LIKE '2025-04%' OR ThoiGianLap LIKE '2025-05%' OR ThoiGianLap LIKE '2025-06%') AND TinhTrang = 'completed'")
    else:
        cur6.execute("SELECT SUM(TongThanhToan), SUM(TongTienHang) FROM don_hang WHERE ThoiGianLap LIKE ? AND TinhTrang = 'completed'", (f"{period}%",))
    ttt, tth = cur6.fetchone()
    print(f"[{qid}] {text}")
    print(f"  Submitted: {submitted}")
    print(f"  TongThanhToan: {int(round(ttt))}")
    print(f"  TongTienHang (Rulebook §1 L15): {int(round(tth))}")
    print(f"  Matches TongTienHang? {submitted == tth}")
    print()
