# -*- coding: utf-8 -*-
"""
Audit all 108 WP1 candidates to separate high-confidence numerical candidates
from those that require external unmapped tables or have text/list format risks.
"""
import sys
import csv
import json
import re
import sqlite3
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")

db_path = "data/v2_1/canonical_v2_1.db"
conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
cur = conn.cursor()

tax_file = "reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv"
rows = list(csv.DictReader(open(tax_file, encoding="utf-8-sig")))
wp1_rows = [r for r in rows if r["feasibility"] == "FEASIBLE_EXISTING_SCHEMA"]

print(f"Total WP1 candidates: {len(wp1_rows)}")

# Known tables currently in Silver:
# dev_001: slv_dev_001_sales (from So_chi_tiet_ban_hang.xlsx)
# dev_002: slv_dev_002_orders_all (from BanHang monthly sheets DonHang_ChiTiet)
# dev_004: slv_dev_004_sales_order_items (from SoBanHang.xlsx)
# dev_005: slv_dev_005_orders_all (from BanHang monthly sheets DonHang_ChiTiet)

categories = {
    "NUMERICAL_SINGLE_ANSWER": [],
    "REQUIRES_UNMAPPED_SOURCE": [],
    "FORMAT_RISK_LIST_TEXT_BOOL": [],
    "AMBIGUOUS_REASON_FILTER": []
}

for r in wp1_rows:
    qid = r["question_id"]
    bid = r["business_id"]
    q = r["question"]
    as_of = r["as_of_date"]
    q_lower = q.lower()
    
    # Check if requires unmapped source (SoHanNo, SoGiaoHang in dev_004)
    if bid == "dev_004" and any(k in q_lower for k in ["bán chịu", "phải trả", "sổ nợ", "giao hàng", "giao từ 2 đợt", "giao trễ"]):
        categories["REQUIRES_UNMAPPED_SOURCE"].append((r, "Requires SoHanNo or SoGiaoHang or cancel reason not in Silver"))
    elif any(k in q_lower for k in ["liệt kê", "top 3", "top 5", "tóp 5", "3 mặt hàng", "5 mặt hàng", "là những mặt hàng nào", "sp nào", "mặt hàng nào bán được nhiều", "thu về nhiều tiền nhất", "mặt hàng nào bán được nhiều ly nhất", "mặt hàng nào thu về", "ai là khách"]):
        categories["FORMAT_RISK_LIST_TEXT_BOOL"].append((r, "Requires string/list answer with high tie/formatting penalty risk"))
    elif any(k in q_lower for k in ["có tăng liên tục không", "luôn cao hơn tháng trước không", "tháng nào cao nhất", "lần lượt", "từng tháng là bao nhiêu", "kể lần lượt"]):
        categories["FORMAT_RISK_LIST_TEXT_BOOL"].append((r, "Requires boolean or multi-value list answer"))
    elif any(k in q_lower for k in ["bán tại quầy với bán qua điện thoại"]):
        categories["FORMAT_RISK_LIST_TEXT_BOOL"].append((r, "Requires pair of numbers in list format"))
    else:
        categories["NUMERICAL_SINGLE_ANSWER"].append((r, "Single deterministic number"))

print(f"\nCategorization of 108 WP1 candidate questions:")
for cat, items in categories.items():
    print(f"  {cat:<30}: {len(items)}")

print("\n--- SAMPLE NUMERICAL SINGLE ANSWER CANDIDATES ---")
for item, reason in categories["NUMERICAL_SINGLE_ANSWER"]:
    r = item
    print(f"[{r['question_id']}] ({r['business_id']}) as_of={r['as_of_date']}: {r['question']}")
