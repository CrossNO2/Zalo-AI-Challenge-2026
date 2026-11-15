import sys, json
sys.stdout.reconfigure(encoding="utf-8")

with open("public_test/public_test/questions.jsonl", encoding="utf-8") as f:
    qs = [json.loads(line) for line in f]

d7_qs = [q for q in qs if q["business_id"] == "dev_007"]
d8_qs = [q for q in qs if q["business_id"] == "dev_008"]

print(f"dev_007 questions: {len(d7_qs)}")
print(f"dev_008 questions: {len(d8_qs)}")

# Save them to json for fast exploration
with open("scripts/d7_questions.json", "w", encoding="utf-8") as f:
    json.dump(d7_qs, f, ensure_ascii=False, indent=2)

with open("scripts/d8_questions.json", "w", encoding="utf-8") as f:
    json.dump(d8_qs, f, ensure_ascii=False, indent=2)

print("Saved d7_questions.json and d8_questions.json")
