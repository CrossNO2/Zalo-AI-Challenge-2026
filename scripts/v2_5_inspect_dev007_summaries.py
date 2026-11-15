import sys, csv
sys.stdout.reconfigure(encoding="utf-8")
DATA_DIR = r"D:\Github\Zalo AI Challenge\public_test\public_test\data\dev_007"

samples = []
with open(f"{DATA_DIR}/chi_tiet_hoa_don.csv", encoding="utf-8-sig") as f:
    for i, r in enumerate(csv.DictReader(f)):
        if not r.get("Mã bill"):
            samples.append((i, r))
            if len(samples) <= 10:
                print(f"Row {i}: Bàn='{r.get('Bàn')}', Mặt hàng='{r.get('Mặt hàng')}', Ngày='{r.get('Ngày giao dịch')}', Thành tiền='{r.get('Thành tiền')}', Tổng tiền='{r.get('Tổng tiền hàng')}'")

print(f"Total rows without Mã bill: {len(samples)}")
