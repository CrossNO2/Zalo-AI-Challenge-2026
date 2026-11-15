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
    s = str(s or "").strip()
    return bool(re.fullmatch(r"\d{5}(\.0+)?", s))

def to_date(v):
    s = str(v or "").strip()
    if serial(s):
        return (EPOCH + datetime.timedelta(days=int(float(s)))).date()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d/%m/%Y %H:%M:%S", "%d/%m/%Y"):
        try:
            return datetime.datetime.strptime(s[:19], fmt).date()
        except Exception:
            pass
    return None

def money(v):
    s = str(v or "").strip()
    if re.fullmatch(r"\d+(\.\d+)?", s):
        return int(float(s))
    d = re.sub(r"\D", "", s)
    return int(d) if d else 0

# Cot ma hoa don trong tra_hang
tcols = [r[1] for r in con.execute("pragma table_info('tra_hang')")]
print("tra_hang cot:", tcols)
key = next((c for c in tcols if re.search(r"MaHoaDon|HoaDon|MaDon", c, re.I)), None)
print("cot khoa don dung cho loai tru:", key)
returned_orders = set()
if key:
    returned_orders = {str(r[0]).strip() for r in con.execute(f"select [{key}] from tra_hang") if r[0]}
print("so don co tra hang (tra_hang):", len(returned_orders))

orders = list(con.execute("select MaHoaDon, NgayLap, ThoiGianLap, TinhTrang, TongTienHang from don_hang"))

WINDOWS = {
    "q_57632dfbe478": ("fix", (2025, 11, 1), (2025, 11, 30)),
    "q_f823bf8a8442": ("fix", (2025, 10, 1), (2025, 10, 31)),
    "q_9ed7874d83b8": ("fix", (2025, 4, 1), (2025, 6, 30)),
    "q_e5fc1ce4c0a1": ("asof", 0),
    "q_d8706faef72f": ("asof", -1),
}
BASE = {"q_57632dfbe478": 275770400, "q_f823bf8a8442": 270167800, "q_9ed7874d83b8": 719572600,
        "q_e5fc1ce4c0a1": 6494800, "q_d8706faef72f": 11584500}

def window(qid):
    w = WINDOWS[qid]
    if w[0] == "fix":
        return datetime.date(*w[1]), datetime.date(*w[2])
    asof = datetime.date.fromisoformat(qs[qid]["as_of_date"])
    d = asof + datetime.timedelta(days=w[1])
    return d, d

def total(qid, src, use_return_excl):
    a, b = window(qid)
    tot = n = 0
    for mhd, ngay, tg, tt, tth in orders:
        if (tt or "").strip() != "completed":
            continue
        if use_return_excl and str(mhd).strip() in returned_orders:
            continue
        if src == "dmy":
            d = to_date(ngay) if not serial(ngay) else None
        else:
            d = to_date(tg) or to_date(ngay)
        if d and a <= d <= b:
            tot += money(tth); n += 1
    return tot, n

print("\n== So sanh doanh thu dev_006 (TongTienHang, completed) ==")
print(f"{'cau':16s} {'cua so':24s} {'dmy':>12s} {'comb':>12s} {'dmy-noRet':>12s} {'comb-noRet':>12s} {'baseline':>12s}")
for qid in WINDOWS:
    a, b = window(qid)
    v1 = total(qid, "dmy", False)[0]
    v2 = total(qid, "comb", False)[0]
    v3 = total(qid, "dmy", True)[0]
    v4 = total(qid, "comb", True)[0]
    base = BASE[qid]
    marks = []
    for label, v in [("dmy", v1), ("comb", v2), ("dmy-noRet", v3), ("comb-noRet", v4)]:
        if v == base: marks.append(label)
    print(f"{qid:16s} {str(a)+'..'+str(b):24s} {v1:12,d} {v2:12,d} {v3:12,d} {v4:12,d} {base:12,d}  khop: {marks or 'khong'}")

print("\nGhi chu: 'khop' cho biet cach tinh nao tai tao duoc baseline. Neu khong cach nao khop, baseline dung cach khac (vd. loc tra hang khac hoac cot tien khac).")