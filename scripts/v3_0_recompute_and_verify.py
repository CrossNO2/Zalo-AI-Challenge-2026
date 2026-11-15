import os
import sys
import json
import sqlite3
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, ".")

from src.v3_0.metric_engine import MetricEngine, clean_money

print("=== 1. RECOMPUTING DEV_009 REVENUE QUESTIONS WITH GIA TRI HANG ===")
# List of 11 dev_009 revenue questions and their periods
d9_rev_questions = [
    ("q_0b0081426a17", "2025-02-25", "2025-02-25", "Riêng hôm nay cửa hàng có doanh thu bao nhiêu?"),
    ("q_0bac8c88238d", "2026-04-19", "2026-04-19", "Ngày hôm qua tiệm đạt doanh thu bao nhiêu?"),
    ("q_318e4b474262", "2025-08-22", "2025-08-22", "Bữa qua tiệm bán được bao nhiêu tiền dzậy?"),
    ("q_5cb9576befc6", "2025-05-01", "2025-05-31", "tháng 5/2025 doanh thu tiệm mình đc bao nhiêu tiền?"),
    ("q_8620011d3670", "2025-02-01", "2025-02-28", "T2/2025 dthu bao nhiu?"),
    ("q_88aeb2f7b1a7", "2026-06-19", "2026-06-19", "Hqua có dthu tổng bnhiu?"),
    ("q_a13017cca903", "2026-01-01", "2026-03-31", "Quý 1/2026 tổng doanh thu bao nhiêu?"),
    ("q_acfd51bb9870", "2025-09-02", "2025-09-02", "Cả ngày hôm nay doanh thu được bao nhiêu?"),
    ("q_c04e8d3d46b0", "2026-03-01", "2026-03-31", "03/2026 doanh thu đạt bao nhiêu tiền z?"),
    ("q_c4b294bc0479", "2025-04-01", "2025-06-30", "Tổng dthu q2 năm 2025 của tiệm?"),
    ("q_d29c19d6d13e", "2025-01-01", "2025-03-31", "Quý 1 năm 2025 doanh thu bao nhiêu?")
]

d9_corrected = {}
for qid, s, e, text in d9_rev_questions:
    val = MetricEngine.eval_dev009_revenue(s, e)
    d9_corrected[qid] = val
    print(f"  [{qid}] ({s} to {e}): {val:,} VND | {text[:50]}")

print("\n=== 2. RECOMPUTING DEV_006 REVENUE QUESTIONS WITH TONG TIEN HANG ===")
d6_rev_questions = [
    ("q_57632dfbe478", "2025-11-01", "2025-11-30", "11-2025 tiệm bán đc bnhiu tiền?"),
    ("q_f823bf8a8442", "2025-10-01", "2025-10-31", "Doanh thu T10/2025 được bao nhiêu?"),
    ("q_9ed7874d83b8", "2025-04-01", "2025-06-30", "quy 2/2025 doanh thu tiem minh duoc bao nhieu"),
    ("q_e5fc1ce4c0a1", "2025-07-06", "2025-07-06", "hom nay doanh thu cua hang bao nhieu?"),
    ("q_d8706faef72f", "2026-06-17", "2026-06-17", "Hqua bán được nhiêu tiền z?")
]

d6_corrected = {}
for qid, s, e, text in d6_rev_questions:
    val = MetricEngine.eval_dev006_revenue(s, e)
    d6_corrected[qid] = val
    print(f"  [{qid}] ({s} to {e}): {val:,} VND | {text[:50]}")

print("\n=== 3. RECOMPUTING DEV_010 REVENUE QUESTIONS WITH CHI_TIET_DON CONG ===")
d10_rev_questions = [
    ("q_7e293cd1013a", "2026-04-27", "Doanh thu hôm qua của cửa hàng là bao nhiêu?"),
    ("q_4b0def80878e", "2026-06-24", "Hôm qua bán được nhiêu tiền vậy?")
]

d10_corrected = {}
for qid, d, text in d10_rev_questions:
    val = MetricEngine.eval_dev010_revenue(d)
    d10_corrected[qid] = val
    print(f"  [{qid}] ({d}): {val:,} VND | {text[:50]}")
