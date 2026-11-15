import sys, csv
sys.stdout.reconfigure(encoding="utf-8")

with open("public_test/public_test/data/dev_010/chi_tiet_don.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r.get("Mã bill") == "ORD021484":
            print(r)
