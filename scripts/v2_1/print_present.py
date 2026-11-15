import sys, csv
sys.stdout.reconfigure(encoding="utf-8")

r = list(csv.DictReader(open("reports/v2_1/ALL_BUSINESSES_SUMMARY_PATTERN_AUDIT.csv", encoding="utf-8-sig")))
present = [x for x in r if x["status"] == "VERIFIED_PRESENT"]

print(f"Total VERIFIED_PRESENT tables/files: {len(present)}")
for x in present:
    print(f"[{x['split']}] {x['business_id']:<8} | {x['file_type']:<6} | {x['source_file']:<35} | {x['pattern_detected']}")
