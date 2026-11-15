# -*- coding: utf-8 -*-
import sys
import csv
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")

tax_file = "reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv"
reader = list(csv.DictReader(open(tax_file, encoding="utf-8-sig")))
others = [r for r in reader if r["intent"] == "other"]

print(f"Total 'other' questions: {len(others)}")

# Check key terms
terms = [
    ("aov", ["trung bình", "bình quân", "trung binh"]),
    ("comparison_pct", ["%", "phần trăm", "phan tram", "hơn hay kém", "tăng", "giảm", "chiếm"]),
    ("mechanic_service", ["thợ", "tho", "huê hồng", "sửa", "sua", "xe", "bảo hành"]),
    ("shift_sales", ["ca ", "ca sáng", "ca chiều", "ca tối", "phiên"]),
    ("customer_frequency", ["từ 4 đơn", "mấy khách", "bao nhiêu khách", "khách có", "khách mua"]),
    ("supplier", ["nhà cung cấp", "ncc", "nhập"]),
    ("product_specific_unit", ["bao nhiêu cây", "bao nhiêu gói", "bao nhiêu ly", "bao nhiêu hộp", "bao nhiêu chai", "bao nhiêu chiếc", "bao nhiêu phần", "bao nhiêu bát", "bao nhiêu tô"]),
    ("item_ranking", ["món nào", "sp nào", "sản phẩm nào", "mặt hàng nào", "loại nào", "hàng nào"]),
    ("debt_installment", ["trả góp", "chưa góp", "kỳ", "sổ nợ", "còn lại bao nhiêu"]),
    ("temporal_comparison", ["so sánh", "kể giúp", "liền", "theo thứ tự"]),
    ("relative_today", ["hôm nay", "hnay", "hom nay", "hom ni", "tuần này", "tuan nay", "tuần rồi", "tháng này", "thang nay"]),
    ("profit", ["lãi", "lời", "lợi nhuận", "lãi gộp", "lãi ròng"]),
]

term_counts = Counter()
unmatched = []

for r in others:
    q = r["question"].lower()
    matched = False
    for label, patterns in terms:
        if any(p in q for p in patterns):
            term_counts[label] += 1
            matched = True
    if not matched:
        unmatched.append(r)

print("\nTerm frequency in 'other':")
for k, v in term_counts.most_common():
    print(f"  {k:<25}: {v}")

print(f"\nUnmatched count: {len(unmatched)}")
print("\nSample unmatched:")
for r in unmatched[:20]:
    print(f"  [{r['question_id']}] ({r['business_id']}): {r['question']}")
