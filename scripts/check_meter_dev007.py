import csv, os, re, collections
ROOT = r"D:\Github\Zalo AI Challenge\public_test\public_test\data"

def money(s):
    s = (s or "").strip().lower().replace("vnd", "").replace("\u0111", "").replace("đ", "").replace(" ", "")
    if not s: return None
    m = re.fullmatch(r"(\d+)(?:[.,](\d+))?tr(\d{1,3})?", s)
    if m:
        w, fr, sub = m.group(1), m.group(2), m.group(3)
        if fr: return float(w + "." + fr) * 1e6
        return float(int(w) * 1000000 + (int(sub) * 1000 if sub else 0))
    m = re.fullmatch(r"(\d+(?:[.,]\d+)?)k", s)
    if m: return float(m.group(1).replace(",", ".")) * 1000
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", s): return float(s.replace(".", ""))
    if re.fullmatch(r"\d{1,3}(,\d{3})+", s): return float(s.replace(",", ""))
    if re.fullmatch(r"\d+(\.\d+)?", s): return float(s)
    return None

path = os.path.join(ROOT, "dev_007", "chi_tiet_hoa_don.csv")
with open(path, encoding="utf-8-sig", newline="") as f:
    rd = csv.reader(f); h = next(rd); rows = [dict(zip(h, r)) for r in rd]
seen = set(); uniq = []
for r in rows:
    k = tuple(r.values())
    if k in seen: continue
    seen.add(k); uniq.append(r)
det = collections.defaultdict(float); hdr = {}; bad = 0
for r in uniq:
    b = r["Mã bill"].strip()
    if not b: continue
    v = money(r["Thành tiền"])
    if v is None: bad += 1
    else: det[b] += v
    hv = money(r["Tổng tiền hàng"])
    if hv is not None and b not in hdr: hdr[b] = hv
common = [b for b in hdr if b in det]
exact = sum(1 for b in common if abs(det[b] - hdr[b]) <= 1)
print(f"dev_007: bill khop={len(common)} | exact={exact} ({exact/max(1,len(common)):.3f}) | Thanh tien khong doc duoc={bad}")
