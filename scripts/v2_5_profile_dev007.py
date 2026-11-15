import sys, csv
from collections import Counter
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
DATA_DIR = Path(r"D:\Github\Zalo AI Challenge\public_test\public_test\data\dev_007")

print("=== DEV_007 FILE PROFILING ===")

# 1. danh_muc_hang.csv
print("\n--- 1. danh_muc_hang.csv ---")
with open(DATA_DIR / "danh_muc_hang.csv", encoding="utf-8-sig") as f:
    reader = list(csv.DictReader(f))
print(f"Row count: {len(reader)}, Col count: {len(reader[0])}")
print("Headers:", list(reader[0].keys()))
print("Sample row:", reader[0])

# 2. chi_tiet_nhap_hang.csv
print("\n--- 2. chi_tiet_nhap_hang.csv ---")
with open(DATA_DIR / "chi_tiet_nhap_hang.csv", encoding="utf-8-sig") as f:
    reader = list(csv.DictReader(f))
print(f"Row count: {len(reader)}, Col count: {len(reader[0])}")
print("Headers:", list(reader[0].keys()))
print("Sample row:", reader[0])

# 3. chi_tiet_hoa_don.csv
print("\n--- 3. chi_tiet_hoa_don.csv ---")
row_cnt = 0
statuses = Counter()
channels = Counter()
sample_row = None
non_bill_rows = 0

with open(DATA_DIR / "chi_tiet_hoa_don.csv", encoding="utf-8-sig") as f:
    r = csv.DictReader(f)
    headers = r.fieldnames
    for row in r:
        row_cnt += 1
        if row_cnt == 1:
            sample_row = row
        mb = row.get("Mã bill", "")
        if not mb:
            non_bill_rows += 1
        st = row.get("Tiến độ", "")
        statuses[st] += 1
        ch = row.get("Nguồn", "")
        channels[ch] += 1

print(f"Total rows: {row_cnt:,}, Col count: {len(headers)}")
print("Headers:", headers)
print("Sample row:", sample_row)
print(f"Non-bill rows: {non_bill_rows}")
print("Statuses ('Tiến độ'):", dict(statuses))
print("Channels ('Nguồn'):", dict(channels.most_common(5)))
