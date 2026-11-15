import sys, csv, re
sys.stdout.reconfigure(encoding="utf-8")
from test_parse_d10_money import parse_d10_money

diff_cnt = 0
with open("public_test/public_test/data/dev_010/don_hang.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if str(r.get("Số CT", "")).startswith("ORD"):
            if r.get("Con no", "").strip() in ("0đ", "0", ""):
                tt = parse_d10_money(r.get("Thành tiền"))
                kt = parse_d10_money(r.get("Khách trả"))
                if abs(tt - kt) > 1.0:
                    diff_cnt += 1

print(f"Completed orders where Thành tiền != Khách trả (when Con no == 0): {diff_cnt}")
