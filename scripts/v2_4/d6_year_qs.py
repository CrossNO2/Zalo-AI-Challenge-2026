import sys, json
sys.stdout.reconfigure(encoding="utf-8")

with open("scripts/v2_4/dev_006_all_qs.json", encoding="utf-8") as f:
    d6_qs = json.load(f)

for q in d6_qs:
    txt = q["question"]
    for m in ["2025", "2026"]:
        if m in txt:
            print(f"[{q['id']}] ({q['as_of_date']}): {txt}")
            break
