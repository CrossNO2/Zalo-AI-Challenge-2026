# scripts/router_guard2.py - chan loi router da xac dinh. KHONG sua engine, KHONG sua submissions.
import csv, json, re, os, unicodedata, collections

ROOT = r"D:\Github\Zalo AI Challenge"
DRY  = os.path.join(ROOT, "reports", "dry_run_1000", "dry_run_all.csv")
QS   = os.path.join(ROOT, "public_test", "public_test", "questions.jsonl")
BASE = os.path.join(ROOT, "submissions", "BASELINE_PORTAL_061.jsonl")
OUT  = os.path.join(ROOT, "reports", "dry_run_1000", "dry_run_guarded2.csv")

def norm(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return s.replace("\u0111", "d")

UNIT = r"lon|chai|ly|cai|bao|kg|phan|hop|loc|thung|goi|vien|can"
# Luat chan theo noi dung cau hoi (ap dung khi engine tra loi)
GUARDS = [
    ("PERCENT",      r"%|phan tram|chiem|ti trong"),
    ("COMPARE",      r"so voi|hon hay kem|tang hay giam|tang truong|chenh|kem hon|hon hay|tang |giam "),
    ("MULTI_PERIOD", r"lien|theo thu tu|tung thang|moi thang|cac thang|tu thang"),
    ("SEGMENT",      r"ca sang|ca chieu|khach|nhom|nhan vien|\bnv\b|ho cam|hai san|quay|mat hang|thuong hieu"),
    ("COUNT_UNIT",   rf"\b(may|bao nhieu|bnhiu|bnhieu)\b.*\b({UNIT})\b|\b({UNIT})\b.*\b(may|bao nhieu|bnhiu|bnhieu)\b"),
    ("THRESHOLD",    r"\d[\d\.,]*\s*(d|dong|vnd|k|nghin|trieu|tr)?\s*\b(tro len|tro xuong|tren|duoi|it nhat|toi da)\b|>=|<="),
    ("CANCEL",       r"\bhuy\b"),
    ("AOV",          r"trung binh|binh quan|moi don|mot don"),
]
PEAK_Q = r"\b(thang nao|ngay nao|hom nao|luc nao)\b"

def first_hit(t, dry_type):
    if re.search(PEAK_Q, t) and dry_type != "date":
        return "PEAK_TYPE_MISMATCH"
    for name, pat in GUARDS:
        if re.search(pat, t):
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

rows = []
cnt = collections.Counter()
rule_cnt = collections.Counter()
remaining = []
for d in csv.DictReader(open(DRY, encoding="utf-8-sig")):
    qid = d["id"]
    b = base.get(qid)
    if is_ans(d["type"]):
        if b is None:
            cat = "MOI"
        elif str(b.get("answer")) == d["answer"]:
            cat = "GIONG"
        else:
            cat = "XUNG_DOT"
        rule = first_hit(norm(qtext.get(qid, "")), d["type"])
        if rule:
            cnt[f"chan_{cat}"] += 1
            rule_cnt[rule] += 1
            d = dict(d, type="abstain", answer="", guard=rule)
        else:
            cnt[f"qua_{cat}"] += 1
            d = dict(d, guard="")
            if cat == "MOI":
                remaining.append((qid, d["store"], d["template"], d["answer"], qtext.get(qid, "")))
    else:
        d = dict(d, guard="")
    rows.append(d)

with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

print("Chan theo luat:", dict(rule_cnt))
print("Thong ke:", dict(cnt))
if cnt["chan_GIONG"] > 0:
    print("CANH BAO: luat chan nham", cnt["chan_GIONG"], "cau dang dung (GIONG). Can thu hep luat.")
print(f"\nCon MOI qua guard (can doc tay): {len(remaining)}")
for qid, st, tm, ans, q in remaining:
    print(f"  {qid} {st} {tm} ans={ans}\n    Q: {q}")
print("\nFile:", OUT)