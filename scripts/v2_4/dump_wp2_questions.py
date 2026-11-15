import sys, json
sys.stdout.reconfigure(encoding="utf-8")

with open("public_test/public_test/questions.jsonl", encoding="utf-8") as f:
    all_qs = [json.loads(line) for line in f]

d6_qs = [q for q in all_qs if q["business_id"] == "dev_006"]
d10_qs = [q for q in all_qs if q["business_id"] == "dev_010"]

print(f"dev_006 total: {len(d6_qs)}")
print(f"dev_010 total: {len(d10_qs)}")

# Save to json for exact inspection
with open("scripts/v2_4/dev_006_all_qs.json", "w", encoding="utf-8") as f:
    json.dump(d6_qs, f, ensure_ascii=False, indent=2)

with open("scripts/v2_4/dev_010_all_qs.json", "w", encoding="utf-8") as f:
    json.dump(d10_qs, f, ensure_ascii=False, indent=2)

print("Saved exact question lists to dev_006_all_qs.json and dev_010_all_qs.json")
