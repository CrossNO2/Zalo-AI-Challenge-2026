import sys, json
sys.stdout.reconfigure(encoding="utf-8")

with open("scripts/d7_questions.json", encoding="utf-8") as f:
    d7_qs = json.load(f)

with open("scripts/d8_questions.json", encoding="utf-8") as f:
    d8_qs = json.load(f)

print("=== DEV_007 SAMPLE QUESTIONS ===")
for q in d7_qs:
    txt = q["question"]
    qid = q["id"]
    as_of = q["as_of_date"]
    lower = txt.lower()
    is_pct = "%" in txt or "phần trăm" in lower or "tỉ lệ" in lower or "hơn hay kém" in lower
    is_list = "top" in lower or "kể" in lower or "danh sách" in lower or "những" in lower or "lần lượt" in lower
    is_debt = "nợ" in lower
    if not is_pct and not is_list and not is_debt:
        print(f"[{qid}] ({as_of}): {txt}")

print("\n=== DEV_008 SAMPLE QUESTIONS ===")
for q in d8_qs:
    txt = q["question"]
    qid = q["id"]
    as_of = q["as_of_date"]
    lower = txt.lower()
    is_pct = "%" in txt or "phần trăm" in lower or "tỉ lệ" in lower or "hơn hay kém" in lower
    is_list = "top" in lower or "kể" in lower or "danh sách" in lower or "những" in lower or "lần lượt" in lower
    is_debt = "nợ" in lower
    if not is_pct and not is_list and not is_debt:
        print(f"[{qid}] ({as_of}): {txt}")
