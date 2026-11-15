import sys, csv
sys.stdout.reconfigure(encoding="utf-8")
DATA_DIR = r"D:\Github\Zalo AI Challenge\public_test\public_test\data\dev_010"

with open(f"{DATA_DIR}/chi_tiet_don.csv", encoding="utf-8-sig") as f:
    for i, r in enumerate(csv.DictReader(f)):
        if "d-nee" in r.get("Tên sản phẩm", "").lower():
            print(r)
            break
