import sys, csv, re
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8")

def parse_d10_money(val_str):
    if not val_str: return 0.0
    s = str(val_str).replace("đ", "").strip()
    if not s: return 0.0
    if "tr" in s:
        m = re.match(r"^(\d+)(?:[,\.](\d+))?tr(\d+)?$", s)
        if m:
            millions = int(m.group(1))
            dec = m.group(2)
            rest = m.group(3)
            val = millions * 1000000
            if dec:
                val += int(dec.ljust(6, '0')[:6])
            if rest:
                val += int(rest.ljust(6, '0')[:6])
            return float(val)
        return 0.0
    clean = re.sub(r"[^\d]", "", s)
    return float(clean) if clean else 0.0

DATA_DIR = r"D:\Github\Zalo AI Challenge\public_test\public_test\data\dev_010"

line_sums = defaultdict(float)
with open(f"{DATA_DIR}/chi_tiet_don.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        b = r.get("Mã bill", "")
        if b.startswith("ORD"):
            c = re.sub(r"[^\d]", "", str(r.get("Cộng", "")))
            if c:
                line_sums[b] += float(c)

diff_count = 0
match_count = 0
with open(f"{DATA_DIR}/don_hang.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        b = str(r.get("Số CT", ""))
        if b.startswith("ORD") and r.get("Xử lý") == "completed":
            tt = parse_d10_money(r.get("Thành tiền"))
            disc = parse_d10_money(r.get("Tiền giảm"))
            ship = parse_d10_money(r.get("Phí vận chuyển"))
            expected_tt = line_sums[b] - disc + ship
            if abs(tt - expected_tt) < 1.0:
                match_count += 1
            else:
                diff_count += 1

print(f"Completed orders: Match={match_count}, Diff={diff_count}")
