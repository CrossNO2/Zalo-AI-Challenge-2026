import sqlite3, re, datetime, json, collections
PT = r"D:\Github\Zalo AI Challenge\public_test\public_test"
DB = PT + r"\data\dev_006\pos.sqlite"
QS = PT + r"\questions.jsonl"
EPOCH = datetime.datetime(1899, 12, 30)
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)

qs = {}
for l in open(QS, encoding="utf-8"):
    if l.strip():
        q = json.loads(l); qs[q["id"]] = q

def serial(s):
    return bool(re.fullmatch(r"\d{5}(\.0+)?", str(s or "").strip()))

def to_date(v):
    s = str(v or "").strip()
    if serial(s):
        return (EPOCH + datetime.timedelta(days=int(float(s)))).date()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d/%m/%Y %H:%M:%S", "%d/%m/%Y"):
        try: return datetime.datetime.strptime(s[:19], fmt).date()
        except Exception: pass
    return None

def comb(ngay, tg):
    return to_date(tg) or to_date(ngay)

def money(v):
    s = str(v or "").strip()
    if re.fullmatch(r"\d+(\.\d+)?", s): return int(float(s))
    d = re.sub(r"\D", "", s)
    return int(d) if d else 0

rows = list(con.execute("select MaHoaDon, NgayLap, ThoiGianLap, TinhTrang, TongTienHang from don_hang"))
rows = [(m, comb(n, t), (st or "").strip(), money(th)) for m, n, t, st, th in rows]

# 1. q_4b2f4e1688fa: so don huy T4/2026
n_cancel = sum(1 for m, d, st, th in rows if st == "cancelled" and d and d.year == 2026 and d.month == 4)
print(f"q_4b2f4e1688fa don huy T4/2026: {n_cancel} | baseline 29")

# 2. q_f9f2c930f630: so don hoan thanh trong 7 ngay gan nhat (tinh ca as_of)
asof = datetime.date.fromisoformat(qs["q_f9f2c930f630"]["as_of_date"])
a = asof - datetime.timedelta(days=6)
n7 = sum(1 for m, d, st, th in rows if st == "completed" and d and a <= d <= asof)
print(f"q_f9f2c930f630 7 ngay {a}..{asof}: {n7} don hoan thanh | baseline 497")

# 3-4. Dem ngay co doanh thu >= nguong (doanh thu ngay = tong TongTienHang cac don completed)
def days_over(y, m, thr):
    daily = collections.Counter()
    for mh, d, st, th in rows:
        if st == "completed" and d and d.year == y and d.month == m:
            daily[d] += th
    return sum(1 for v in daily.values() if v >= thr), daily

k, _ = days_over(2026, 2, 8400000)
print(f"q_715e9ea420ef ngay T2/2026 doanh thu >= 8.400.000: {k} | baseline 13")
k2, _ = days_over(2026, 6, 9700000)
print(f"q_908d0d681cd8 ngay T6/2026 doanh thu >= 9.700.000: {k2} | baseline 8")

# Mau: 3 ngay cao nhat T2/2026 de kiem tra nguong
_, daily = days_over(2026, 2, 0)
print("\nMau 5 ngay cao nhat T2/2026:", [(str(d), v) for d, v in daily.most_common(5)])