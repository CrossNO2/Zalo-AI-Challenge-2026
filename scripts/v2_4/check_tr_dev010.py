import sys, csv, re
sys.stdout.reconfigure(encoding="utf-8")

tr_count = 0
with open("public_test/public_test/data/dev_010/don_hang.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if str(r.get("Số CT", "")).startswith("ORD"):
            tt = str(r.get("Thành tiền", ""))
            if "tr" in tt:
                tr_count += 1
                if tr_count <= 5:
                    print(f"Sample tr row: {r['Số CT']} -> {tt}")

print(f"Total ORD rows with 'tr' in Thành tiền: {tr_count}")
