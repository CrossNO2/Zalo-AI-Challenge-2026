import sqlite3, re, datetime
DB = r"D:\Github\Zalo AI Challenge\public_test\public_test\data\dev_006\pos.sqlite"
EPOCH = datetime.datetime(1899, 12, 30)
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)

print("== 1. Kieu du lieu cua NgayLap ==")
for row in con.execute("select typeof(NgayLap), count(*) from don_hang group by 1"):
    print("  ", row)

cols = [r[1] for r in con.execute("pragma table_info('don_hang')")]
print("\n== 2. Cot don_hang ==")
print("  ", cols)
cand = [c for c in cols if re.search(r"gio|thoi|time|tao|dat|ngay", c, re.I) and c != "NgayLap"]
print("  Cot thoi gian ung vien:", cand)

print("\n== 3. Doi chieu serial NgayLap voi tung cot thoi gian ung vien ==")
def to_date(v):
    if v is None: return None
    s = str(v).strip()
    if re.fullmatch(r"\d{5}(\.\d+)?", s):
        return (EPOCH + datetime.timedelta(days=int(float(s)))).date()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d/%m/%Y %H:%M:%S", "%d/%m/%Y"):
        try: return datetime.datetime.strptime(s[:19], fmt).date()
        except Exception: pass
    return None

for c in cand:
    agree = dis = skip = 0
    for ngay, t in con.execute(f"select NgayLap, [{c}] from don_hang"):
        if not re.fullmatch(r"\d{5}(\.\d+)?", str(ngay or "").strip()):
            continue
        d1, d2 = to_date(ngay), to_date(t)
        if d1 and d2:
            agree += d1 == d2; dis += d1 != d2
        else:
            skip += 1
    print(f"  [{c}] khop={agree} lech={dis} khong_doc_duoc={skip}")

print("\n== 4. Ti le serial theo nam (NgayLap) ==")
by = {}
for ngay, in con.execute("select NgayLap from don_hang"):
    s = str(ngay or "").strip()
    d = to_date(s)
    y = d.year if d else "?"
    k = "serial" if re.fullmatch(r"\d{5}(\.\d+)?", s) else "text"
    by.setdefault(y, {}).setdefault(k, 0)
    by[y][k] += 1
for y in sorted(by, key=str):
    print("  ", y, by[y])