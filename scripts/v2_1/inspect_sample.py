import sys, json
sys.stdout.reconfigure(encoding="utf-8")

data = json.load(open("reports/v2_1/dev_001_summary_rows.json", encoding="utf-8"))
print("Total summary rows:", data["total_summary_rows"])
s = data["summary_rows_sample"]
for i in range(min(5, len(s))):
    print(f"Sample {i+1}:", s[i])
