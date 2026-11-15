# scripts/recon_dev007_schema.py - CHI DOC. Chi in schema va ghi bao cao, khong tinh dap an.
import csv, glob, os, json, unicodedata, collections

ROOT = r"D:\Github\Zalo AI Challenge"
DATA = os.path.join(ROOT, "public_test", "public_test", "data", "dev_007")
QS   = os.path.join(ROOT, "public_test", "public_test", "questions.jsonl")
BASE = os.path.join(ROOT, "submissions", "BASELINE_PORTAL_061.jsonl")
REP  = os.path.join(ROOT, "reports", "recon_dev007")
TARGETS = ["q_3d519482d665", "q_6a52cddced60", "q_6b6025944b9d"]
log = []

def out(s=""):
    print(s); log.append(s)

def norm(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return s.replace("\u0111", "d").strip()

out("== FILES trong dev_007 ==")
files = sorted(glob.glob(os.path.join(DATA, "*")))
for f in files:
    out(f"  {os.path.basename(f)}  {os.path.getsize(f)} bytes")

target = os.path.join(DATA, "chi_tiet_hoa_don.csv")
if not os.path.exists(target):
    out("KHONG THAY chi_tiet_hoa_don.csv. Chon file phu hop o danh sach tren va sua bien target.")
else:
    raw = open(target, "rb").read(20000)
    enc = None
    for e in ["utf-8-sig", "utf-8", "cp1258", "latin-1"]:
        try:
            raw.decode(e); enc = e; break
        except UnicodeDecodeError:
            continue
    first = raw.decode(enc).split("\n")[0]
    delim = max([",", ";", "\t", "|"], key=lambda d: first.count(d))
    out(f"\n== {os.path.basename(target)} | encoding={enc} | delimiter={repr(delim)} ==")

    with open(target, encoding=enc, newline="") as f:
        rd = csv.reader(f, delimiter=delim)
        header = next(rd)
        rows = list(rd)
    out(f"So dong du lieu: {len(rows)} | so cot: {len(header)}")
    out("\nCAC COT (index: ten):")
    for i, h in enumerate(header):
        out(f"  {i:2d}: {h}")
    dup = [h for h, c in collections.Counter(header).items() if c > 1]
    if dup:
        out(f"CANH BAO cot trung ten: {dup}")

    out("\n3 dong dau:")
    for r in rows[:3]:
        out("  " + " | ".join(r))

    def find(keys):
        return [i for i, h in enumerate(header) if any(k in norm(h) for k in keys)]

    status_idx = find(["tien do", "trang thai", "tinh trang"])
    date_idx   = find(["ngay"])
    money_idx  = find(["thanh tien", "tien", "gia", "tong"])
    bill_idx   = find(["bill", "ma don", "ma hoa don", "ma hd", "hoa don"])

    for label, idxs in [("TRANG THAI/TIEN DO", status_idx), ("NGAY", date_idx), ("TIEN/GIA", money_idx), ("MA BILL", bill_idx)]:
        out(f"\n== {label}: cot {idxs} ==")
        for i in idxs:
            vals = collections.Counter(r[i] for r in rows if i < len(r))
            out(f"  [{i}] {header[i]}: {len(vals)} gia tri khac nhau")
            for v, n in vals.most_common(12):
                out(f"      {n:6d}  {repr(v)}")

    if bill_idx:
        bi = bill_idx[0]
        starts = sum(1 for r in rows if len(r) > bi and r[bi].upper().startswith("ORD"))
        out(f"\nSo dong bill bat dau bang 'ORD' (cot [{bi}] {header[bi]}): {starts}")

out("\n== CAU HOI CAN DOI SOAT ==")
qmap = {}
for line in open(QS, encoding="utf-8"):
    if line.strip():
        q = json.loads(line)
        qmap[q["id"]] = q
base = {}
for line in open(BASE, encoding="utf-8"):
    if line.strip():
        r = json.loads(line)
        if r.get("type") != "abstain":
            base[r["id"]] = r
for t in TARGETS:
    q = qmap.get(t, {})
    b = base.get(t, {})
    out(f"{t} | as_of={q.get('as_of_date')} | baseline={b.get('answer')}")
    out(f"    Q: {q.get('question')}")

os.makedirs(REP, exist_ok=True)
with open(os.path.join(REP, "SCHEMA_dev007.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(log))
print("\nDa ghi:", os.path.join(REP, "SCHEMA_dev007.txt"))