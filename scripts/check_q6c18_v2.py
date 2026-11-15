import sqlite3, datetime, re
c = sqlite3.connect("file:public_test/public_test/data/dev_006/pos.sqlite?mode=ro", uri=True)
T = datetime.date(2025, 6, 6)
EPOCH = datetime.datetime(1899, 12, 30)

def from_tg(s):
    s = (s or "").strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d/%m/%Y %H:%M:%S", "%d/%m/%Y"):
        try: return datetime.datetime.strptime(s[:19], fmt).date()
        except Exception: pass
    return None

def from_ngay(s):
    s = (s or "").strip()
    if re.fullmatch(r"\d{5}(\.\d+)?", s):
        return (EPOCH + datetime.timedelta(days=int(float(s)))).date()
    try: return datetime.datetime.strptime(s, "%d/%m/%Y").date()
    except Exception: return None

rows = list(c.execute("select MaHoaDon, NgayLap, ThoiGianLap, TinhTrang from don_hang"))
bad_tg = sum(1 for r in rows if from_tg(r[2]) is None)
bad_ng = sum(1 for r in rows if from_ngay(r[1]) is None)
print("tong dong:", len(rows), "| ThoiGianLap khong doc duoc:", bad_tg, "| NgayLap khong doc duoc:", bad_ng)

mismatch = [r for r in rows if from_tg(r[2]) and from_ngay(r[1]) and from_tg(r[2]) != from_ngay(r[1])]
print("dong hai cot lech nhau:", len(mismatch))

by_tg = {}
by_ng = {}
for mhd, ng, tg, st in rows:
    if from_tg(tg) == T and st == "completed": by_tg.setdefault(mhd, 1)
    if from_ngay(ng) == T and st == "completed": by_ng.setdefault(mhd, 1)
print("completed ngay 6/6/2025 theo ThoiGianLap:", len(by_tg))
print("completed ngay 6/6/2025 theo NgayLap:   ", len(by_ng))
print("khac biet (MaHoaDon):", len(set(by_tg) ^ set(by_ng)))
