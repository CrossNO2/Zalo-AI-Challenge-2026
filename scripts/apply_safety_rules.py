# scripts/apply_safety_rules.py - KHONG sua submissions/, chi ghi vao reports/
import csv, json, re, os, unicodedata, collections

ROOT = r"D:\Github\Zalo AI Challenge"
BASE = os.path.join(ROOT, "submissions", "BASELINE_PORTAL_061.jsonl")
DRY  = os.path.join(ROOT, "reports", "dry_run_1000", "dry_run_all.csv")
QS   = os.path.join(ROOT, "public_test", "public_test", "questions.jsonl")
OUTD = os.path.join(ROOT, "reports", "candidates_review")
REVIEW_CSV = os.path.join(OUTD, "review_moi.csv")
CAND = os.path.join(OUTD, "candidate_baseline_only.jsonl")
DECIDE = os.path.join(ROOT, "reports", "dry_run_1000", "safety_decisions.csv")

# Luat theo thu tu uu tien. Moi luat -> hanh dong.
RULES = [
    ("ROUTE_CANCEL", r"\bhuy\b", "ABSTAIN", "Cau don huy bi route vao dem don; T04/T05 chua xac minh"),
    ("ROUTE_PEAK",   r"(ngay nao|hom nao).*(cao nhat|nhieu nhat|nhieu tien nhat)|(cao nhat|nhieu nhat).*(ngay nao|hom nao)",
                     "ABSTAIN", "Ngay dinh chi dung T09 da kiem chung tren 3 cau; khong mo rong"),
    ("PERCENT",      r"%|phan tram|chiem|ti trong", "ABSTAIN", "Tu so/mau so nhom chua xac minh"),
    ("COMPARE",      r"so voi|hon hay kem|tang hay giam|tang truong|chenh|tang |giam ", "ABSTAIN", "So sanh ky chua xac minh"),
    ("MULTI_PERIOD", r"lien|theo thu tu|tung thang|moi thang", "ABSTAIN", "Liet ke nhieu ky, engine chi tra 1 so"),
    ("SEGMENT",      r"ca sang|ca chieu|khach|nhom|nhan vien|nv |ho cam|hai san|quay|mat hang", "ABSTAIN",
                     "Co bo loc nhom/ca/nhan vien/mat hang; SUM toan cua hang la sai"),
]

def norm(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return s.replace("\u0111", "d")

def is_ans(t):
    return t not in (None, "", "abstain", "None")

base = {}
for line in open(BASE, encoding="utf-8"):
    if line.strip():
        r = json.loads(line)
        if is_ans(r.get("type")):
            base[r["id"]] = r
assert len(base) == 95, f"Baseline co {len(base)} cau, ky vong 95"

qtext = {}
for line in open(QS, encoding="utf-8"):
    if line.strip():
        q = json.loads(line)
        qtext[q["id"]] = q["question"]

decisions = []
for d in csv.DictReader(open(DRY, encoding="utf-8-sig")):
    qid = d["id"]
    b = base.get(qid)
    dans = is_ans(d["type"])
    bans = b is not None
    if not dans and not bans:
        continue
    t = norm(qtext.get(qid, ""))
    rule, action, why = "", "", ""
    if bans and not dans:
        cat, action, rule, why = "MAT", "KEEP_BASELINE", "MAT", "Engine bo; giu baseline (da duoc Portal cham)"
    elif bans and dans and str(b.get("answer")) == d["answer"]:
        cat, action = "GIONG", "KEEP_BASELINE"
    elif bans and dans:
        cat = "XUNG_DOT"
        action, why = "KEEP_BASELINE", "Khac baseline; baseline da duoc Portal cham, khong thay khi chua doi soat"
        for name, pat, _, _ in RULES:
            if re.search(pat, t):
                rule = name
                break
    else:
        cat = "MOI"
        action, why = "REVIEW", "Engine tra loi, baseline abstain; chua co bang chung"
        for name, pat, act, reason in RULES:
            if re.search(pat, t):
                rule, action, why = name, act, reason
                break
    decisions.append({
        "id": qid, "store": d["store"], "cat": cat, "action": action,
        "rule": rule, "why": why, "template": d["template"],
        "dry_answer": d["answer"], "base_answer": "" if b is None else b.get("answer"),
        "question": qtext.get(qid, ""),
    })

os.makedirs(OUTD, exist_ok=True)
with open(DECIDE, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(decisions[0].keys()))
    w.writeheader(); w.writerows(decisions)

review = [r for r in decisions if r["action"] == "REVIEW"]
with open(REVIEW_CSV, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(decisions[0].keys()))
    w.writeheader(); w.writerows(review)

# Candidate chi gom baseline: khong them cau moi, khong doi dap an
with open(CAND, "w", encoding="utf-8", newline="\n") as f:
    for qid in sorted(base):
        f.write(json.dumps(base[qid], ensure_ascii=False) + "\n")

print("Quyet dinh:", dict(collections.Counter(r["action"] for r in decisions)))
print("Theo rule (MOI):", dict(collections.Counter(r["rule"] or "NONE" for r in decisions if r["cat"] == "MOI")))
print("Candidate baseline-only:", len(base), "cau ->", CAND)
print("Can doc tay:", len(review), "cau ->", REVIEW_CSV)
print("Chi tiet:", DECIDE)