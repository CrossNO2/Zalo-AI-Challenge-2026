import sys, csv
sys.stdout.reconfigure(encoding="utf-8")

days = ["2026-06-24", "2026-04-27", "2025-05-19", "2026-01-14"]

with open("public_test/public_test/data/dev_010/don_hang.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if str(r.get("Số CT", "")).startswith("ORD"):
            if r.get("Date") in days:
                tt = r.get("Thành tiền", "")
                if "tr" in tt:
                    print(f"Date {r['Date']}: {r['Số CT']} has tr format: {tt}")
print("Check completed.")
