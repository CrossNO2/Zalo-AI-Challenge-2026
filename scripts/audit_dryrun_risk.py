# scripts/audit_dryrun_risk.py - CHI DOC, khong ghi vao submissions
import csv, json, re, os, unicodedata, collections

ROOT = r"D:\Github\Zalo AI Challenge"
BASE = os.path.join(ROOT, "submissions", "BASELINE_PORTAL_061.jsonl")
DRY  = os.path.join(ROOT, "reports", "dry_run_1000", "dry_run_all.csv")
QS   = os.path.join(ROOT, "public_test", "public_test", "questions.jsonl")
OUT  = os.path.join(ROOT, "reports", "dry_run_1000", "risk_audit.csv")
FOCUS = ["q_3b70619cf8cc", "q_39f9f14db2a0", "q_4b2f4e1688fa", "q_3d519482d665"]

# Cờ rủi ro: heuristic dựa trên nội dung câu hỏi, không phải phán quyết đúng/sai
RISK = {
    "PERCENT": r"%|phan tram|chiem|ti trong",
    "COMPARE": r"so voi|hon hay kem|tang hay giam|tang truong|chenh|tang|giam",
    "MULTI_PERIOD": r"lien|theo thu tu|tung thang|moi thang",
    "PEAK_DATE": r"ngay nao|hom nao|cao nhat|nhieu nhat",
    "SEGMENT": r"ca sang|ca chieu|khach|nhom|ho cam|hai san|quay",
}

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
print("Baseline so cau tra loi:", len(base), "(ky vong 95)")

qtext = {}
for line in open(QS, encoding="utf-8"):
    if line.strip():
        q = json.loads(line)
        qtext[q["id"]] = q["question"]

rows = []
for d in csv.DictReader(open(DRY, encoding="utf-8-sig")):
    qid = d["id"]
    b = base.get(qid)
    dans = is_ans(d["type"])
    bans = b is not None
    if dans and bans:
        cat = "GIONG" if str(b.get("answer")) == d["answer"] else "XUNG_DOT"
    elif dans:
        cat = "MOI"
    elif bans:
        cat = "MAT"
    else:
        continue
    t = norm(qtext.get(qid, ""))
    flags = [k for k, pat in RISK.items() if re.search(pat, t)]
    rows.append({
        "id": qid, "store": d["store"], "cat": cat,
        "dry_type": d["type"], "dry_answer": d["answer"],
        "base_answer": "" if b is None else b.get("answer"),
        "template": d["template"], "risk_flags": "|".join(flags),
        "question": qtext.get(qid, ""),
    })

if rows:
    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("Da ghi:", OUT)

print("Tong theo nhom:", dict(collections.Counter(r["cat"] for r in rows)))

print("\nNhom MOI theo co rui ro:")
flagc = collections.Counter()
for r in rows:
    if r["cat"] == "MOI":
        ks = [k for k in r["risk_flags"].split("|") if k]
        for k in ks:
            flagc[k] += 1
        if not ks:
            flagc["NO_FLAG"] += 1
for k, n in flagc.most_common():
    print(f"  {k}: {n}")

print("\nCau can xem tay:")
for r in rows:
    if r["id"] in FOCUS:
        print(f"\n{r['id']} [{r['cat']}] {r['store']} {r['template']}")
        print("  Q:", r["question"])
        print("  baseline:", r["base_answer"], "| engine:", r["dry_answer"])