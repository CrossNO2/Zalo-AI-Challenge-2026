# scripts/router_guard.py - chan 3 loai loi da xac dinh tren ket qua dry run
# KHONG sua engine, KHONG sua submissions. Ghi ra reports/dry_run_1000/dry_run_guarded.csv
import csv, json, re, os, unicodedata, collections

ROOT = r"D:\Github\Zalo AI Challenge"
DRY  = os.path.join(ROOT, "reports", "dry_run_1000", "dry_run_all.csv")
QS   = os.path.join(ROOT, "public_test", "public_test", "questions.jsonl")
BASE = os.path.join(ROOT, "submissions", "BASELINE_PORTAL_061.jsonl")
OUT  = os.path.join(ROOT, "reports", "dry_run_1000", "dry_run_guarded.csv")

def norm(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return s.replace("\u0111", "d")

UNIT = r"lon|chai|ly|cai|bao|kg|phan|hop|loc|thung|goi|vien|can"
# (ten luat, mau phai khop, mau KHONG duoc co de luat ap dung; None = khong ngoai le)
GUARDS = [
    ("COUNT_WITH_UNIT",
     rf"\b(may|bao nhieu|bnhiu|bnhieu)\b.*\b({UNIT})\b|\b({UNIT})\b.*\b(may|bao nhieu|bnhiu|bnhieu)\b",
     r"doanh thu|dthu|tien hang|tong tien"),
    ("PEAK_LABEL",
     r"\b(thang nao|ngay nao|hom nao|luc nao)\b",
     r"cao nhat|nhieu nhat|lon nhat|nhieu tien nhat|dinh"),
    ("THRESHOLD",
     r"\d[\d\.,]*\s*(d|dong|vnd|k|nghin|trieu|tr)?\s*\b(tro len|tro xuong|tren|duoi|it nhat|toi da)\b|>=|<=",
     None),
    ("CANCEL_COUNT",
     r"\bhuy\b",
     None),
    ("AOV",
     r"trung binh|binh quan|moi don|mot don",
     None),
]

def first_hit(t):
    for name, pat, exc in GUARDS:
        if re.search(pat, t) and not (exc and re.search(exc, t)):
            return name
    return ""

def is_ans(t):
    return t not in (None, "", "abstain", "None")

base = {}
for line in open(BASE, encoding="utf-8"):
    if line.strip():
        r = json.loads(line)
        if is_ans(r.get("type")):
            base[r["id"]] = r

qtext = {}
for line in open(QS, encoding="utf-8"):
    if line.strip():
        q = json.loads(line)
        qtext[q["id"]] = q["question"]

rows, before, blocked, by_rule, by_cat = [], 0, 0, collections.Counter(), collections.Counter()
remaining_moi = []
for d in csv.DictReader(open(DRY, encoding="utf-8-sig")):
    qid = d["id"]
    b = base.get(qid)
    if is_ans(d["type"]):
        before += 1
        if b is None:
            cat = "MOI"
        elif str(b.get("answer")) == d["answer"]:
            cat = "GIONG"
        else:
            cat = "XUNG_DOT"
        rule = first_hit(norm(qtext.get(qid, "")))
        if rule:
            blocked += 1
            by_rule[rule] += 1
            by_cat[cat] += 1
            d = dict(d, type="abstain", answer="", guard=rule)
        else:
            d = dict(d, guard="")
            if cat == "MOI":
                remaining_moi.append((qid, d["store"], d["template"], d["answer"], qtext.get(qid, "")))
    else:
        d = dict(d, guard="")
    rows.append(d)

with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

after = before - blocked
print(f"Engine tra loi truoc guard: {before}")
print(f"Bi chan: {blocked} | con lai: {after}")
print("Chan theo luat:", dict(by_rule))
print("Chan theo nhom (GIONG nen = 0):", dict(by_cat))
print(f"\nCon lai la MOI (chua chan, can doc tay): {len(remaining_moi)}")
for qid, st, tm, ans, q in remaining_moi:
    print(f"  {qid} {st} {tm} ans={ans}\n    Q: {q}")
print("\nFile:", OUT)