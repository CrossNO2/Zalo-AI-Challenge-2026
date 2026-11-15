import sys, csv
sys.stdout.reconfigure(encoding="utf-8")

non_ord_rows = []
with open("public_test/public_test/data/dev_010/don_hang.csv", encoding="utf-8-sig") as f:
    for i, r in enumerate(csv.DictReader(f)):
        so_ct = str(r.get("Số CT", "")).strip()
        if not so_ct.startswith("ORD"):
            non_ord_rows.append((i, so_ct, r))

print(f"Total non-ORD rows in don_hang.csv: {len(non_ord_rows)}")
# Check all distinct values of Số CT among non-ORD rows
non_ord_cts = {so_ct for i, so_ct, r in non_ord_rows}
print(f"Sample distinct non-ORD 'Số CT' values ({len(non_ord_cts)}): {list(non_ord_cts)[:10]}")

# Verify that EVERY single one starts with 'tổng '
all_tong = all(so_ct.startswith("tổng ") for so_ct in non_ord_cts)
print(f"Do ALL {len(non_ord_rows)} non-ORD rows start with 'tổng '? {all_tong}")

# Verify that Date, Xử lý, Kênh đặt are empty for ALL non-ORD rows
date_empty = all(r.get("Date", "").strip() == "" for i, so_ct, r in non_ord_rows)
status_empty = all(r.get("Xử lý", "").strip() == "" for i, so_ct, r in non_ord_rows)
print(f"Are Date and Xử lý empty for ALL {len(non_ord_rows)} non-ORD rows? Date empty: {date_empty}, Status empty: {status_empty}")
