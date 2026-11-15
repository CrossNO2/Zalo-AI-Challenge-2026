import sqlite3, csv, os, re, datetime, collections
ROOT = r"D:\Github\Zalo AI Challenge\public_test\public_test\data"
EPOCH = datetime.datetime(1899, 12, 30)

def money(s):
    s = str(s or "").strip().lower().replace("vnd", "").replace("đ", "").replace(" ", "")
    if not s: return None
    if re.fullmatch(r"-?\d+(\.\d+)?", s): return float(s)
    if re.fullmatch(r"-?\d{1,3}(\.\d{3})+", s): return float(s.replace(".", ""))
    if re.fullmatch(r"-?\d{1,3}(,\d{3})+", s): return float(s.replace(",", ""))
    return None

# ---- dev_006: SQLite ----
con = sqlite3.connect("file:" + os.path.join(ROOT, "dev_006", "pos.sqlite") + "?mode=ro", uri=True)
cols_dh = [r[1] for r in con.execute("pragma table_info('don_hang')")]
cols_ct = [r[1] for r in con.execute("pragma table_info('chi_tiet_don')")]
print("dev_006 don_hang cot:", cols_dh)
print("dev_006 chi_tiet_don cot:", cols_ct)
hdr = {r[0]: money(r[1]) for r in con.execute("select MaHoaDon, TongTienHang from don_hang")}
det = collections.defaultdict(float)
for r in con.execute("select * from chi_tiet_don"):
    d = dict(zip(cols_ct, r))
    mhd = str(d.get("MaHoaDon", "")).strip()
    v = money(d.get("TriGia"))
    if mhd and v is not None: det[mhd] += v
common = [k for k in hdr if k in det and hdr[k] is not None]
exact = sum(1 for k in common if abs(det[k] - hdr[k]) <= 1)
print(f"dev_006: hoa don khop={len(common)} | exact(|SUM(TriGia)-TongTienHang|<=1)={exact} ({exact/max(1,len(common)):.3f})")
con.close()

# ---- dev_007: CSV, header lap lai ----
path = os.path.join(ROOT, "dev_007", "chi_tiet_hoa_don.csv")
with open(path, encoding="utf-8-sig", newline="") as f:
    rd = csv.reader(f); h = next(rd); rows = [dict(zip(h, r)) for r in rd]
seen = set(); uniq = []
for r in rows:
    k = tuple(r.values())
    if k in seen: continue
    seen.add(k); uniq.append(r)
det7 = collections.defaultdict(float); hdr7 = {}
for r in uniq:
    b = r["Mã bill"].strip()
    if not b: continue
    v = money(r["Thành tiền"])
    if v is not None: det7[b] += v
    hv = money(r["Tổng tiền hàng"])
    if hv is not None and b not in hdr7: hdr7[b] = hv
common7 = [b for b in hdr7 if b in det7]
exact7 = sum(1 for b in common7 if abs(det7[b] - hdr7[b]) <= 1)
print(f"dev_007: bill khop={len(common7)} | exact(|SUM(Thanh tien)-Tong tien hang|<=1, sau khu trung)={exact7} ({exact7/max(1,len(common7)):.3f})")
