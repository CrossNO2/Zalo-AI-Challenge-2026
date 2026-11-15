# scripts/recon_dev007_names.py - CHI DOC. Kiem tra bien the ten va pham vi cau bi anh huong boi ngay serial.
import csv, re, unicodedata, os, json, datetime

ROOT = r"D:\Github\Zalo AI Challenge\public_test\public_test"
DATA = os.path.join(ROOT, "data", "dev_007")
RB   = os.path.join(ROOT, "rulebook.md")
QS   = os.path.join(ROOT, "questions.jsonl")
BASE = r"D:\Github\Zalo AI Challenge\submissions\BASELINE_PORTAL_061.jsonl"
EPOCH = datetime.datetime(1899, 12, 30)

def fold(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").replace("\u0111", "d")
    return re.sub(r"\s+", " ", s).strip()

print("== 1. Rulebook: ten mat hang / trung ten / bo dau ==")
with open(RB, encoding="utf-8") as f:
    for i, l in enumerate(f, 1):
        if re.search(r"t[eê]n|m[aặ]t h[aà]ng|tr[uù]ng|vi[eê]t t[aắ]t|kh[oô]ng d[aấ]u|m[aã] h[aà]ng", l, re.I):
            print(f"  L{i}: {l.rstrip()[:220]}")

print("\n== 2. danh_muc_hang.csv: dong chua 'sun ga' hoac 'trung chien' ==")
dm = os.path.join(DATA, "danh_muc_hang.csv")
with open(dm, encoding="utf-8-sig", newline="") as f:
    rd = csv.reader(f)
    header = next(rd)
    print("  cot:", header)
    for row in rd:
        line = " | ".join(row)
        if "sun ga" in fold(line) or "trung chien" in fold(line):
            print("  ", line[:240])

print("\n== 3. Cau baseline cua dev_007 (can ra soat ngay serial) ==")
qmap = {}
with open(QS, encoding="utf-8") as f:
    for l in f:
        if l.strip():
            q = json.loads(l); qmap[q["id"]] = q
with open(BASE, encoding="utf-8") as f:
    for l in f:
        if not l.strip(): continue
        r = json.loads(l)
        if r.get("type") == "abstain": continue
        q = qmap.get(r["id"])
        if q and q["business_id"] == "dev_007":
            print(f"  {r['id']} | as_of={q['as_of_date']} | baseline={r['answer']} | {q['question']}")