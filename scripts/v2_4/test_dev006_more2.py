import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("public_test/public_test/data/dev_006/pos.sqlite")
cur = conn.cursor()

cur.execute("SELECT MaHangHoa, TenGoi, DonViCoSo FROM san_pham")
prods = cur.fetchall()
for mhh, thh, dv in prods:
    for kw in ["panadol", "nature's bounty", "urgo", "costar", "zyrtec", "tiffy"]:
        if kw in thh.lower():
            print(f"Product match [{kw}]: {mhh} -> {thh} (unit: {dv})")
