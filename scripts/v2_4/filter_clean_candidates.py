import sys, json, re
sys.stdout.reconfigure(encoding="utf-8")

with open("scripts/v2_4/dev_006_all_qs.json", encoding="utf-8") as f:
    d6_qs = json.load(f)

with open("scripts/v2_4/dev_010_all_qs.json", encoding="utf-8") as f:
    d10_qs = json.load(f)

print("=== DEV_006 CANDIDATES INSPECTION ===")
for q in d6_qs:
    txt = q["question"]
    qid = q["id"]
    as_of = q["as_of_date"]
    # Check if asking for revenue, count, etc.
    # Exclude %, top, compare, staff, loan
    lower = txt.lower()
    if any(k in lower for k in ["doanh thu", "tiền", "mấy đơn", "bao nhiêu đơn"]):
        # Check if single value or list/percentage
        is_pct = "%" in txt or "phần trăm" in lower or "tỉ lệ" in lower or "hơn hay kém" in lower
        is_list = "top" in lower or "kể" in lower or "danh sách" in lower or "những" in lower or "lần lượt" in lower
        is_debt = "nợ" in lower
        if not is_pct and not is_list and not is_debt:
            print(f"[{qid}] ({as_of}): {txt}")

print("\n=== DEV_010 CANDIDATES INSPECTION ===")
for q in d10_qs:
    txt = q["question"]
    qid = q["id"]
    as_of = q["as_of_date"]
    lower = txt.lower()
    if any(k in lower for k in ["doanh thu", "tiền", "mấy đơn", "bao nhiêu đơn"]):
        is_pct = "%" in txt or "phần trăm" in lower or "tỉ lệ" in lower or "hơn hay kém" in lower or "tăng trưởng" in lower or "tăng giảm" in lower
        is_list = "top" in lower or "kể" in lower or "danh sách" in lower or "những" in lower or "lần lượt" in lower
        is_debt = "nợ" in lower
        if not is_pct and not is_list and not is_debt:
            print(f"[{qid}] ({as_of}): {txt}")
