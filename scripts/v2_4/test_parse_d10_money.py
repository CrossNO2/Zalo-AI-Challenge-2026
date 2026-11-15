import sys, csv, re
sys.stdout.reconfigure(encoding="utf-8")

def parse_d10_money(val_str):
    if not val_str: return 0.0
    s = str(val_str).replace("đ", "").strip()
    if not s: return 0.0
    # Pattern: 1,35tr or 1.35tr
    if "tr" in s:
        # e.g. "1,35tr" or "1tr168" or "22,734tr"
        m = re.match(r"^(\d+)(?:[,\.](\d+))?tr(\d+)?$", s)
        if m:
            millions = int(m.group(1))
            dec = m.group(2)
            rest = m.group(3)
            val = millions * 1000000
            if dec:
                # If dec has 2 digits like 35, it is 350,000. If 3 digits like 734, it is 734,000.
                val += int(dec.ljust(6, '0')[:6])
            if rest:
                val += int(rest.ljust(6, '0')[:6])
            return float(val)
        else:
            print(f"Unrecognized tr format: {s}")
            return 0.0
    else:
        # Standard: 569.000 or 569000
        clean = re.sub(r"[^\d]", "", s)
        return float(clean) if clean else 0.0

# Test all ORD rows in dev_010
unrecognized = 0
total_ord = 0
with open("public_test/public_test/data/dev_010/don_hang.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if str(r.get("Số CT", "")).startswith("ORD"):
            total_ord += 1
            tt = r.get("Thành tiền", "")
            val = parse_d10_money(tt)
            if val == 0.0:
                unrecognized += 1

print(f"Tested {total_ord} ORD rows. Zero/unrecognized: {unrecognized}")
