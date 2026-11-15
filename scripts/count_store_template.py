# scripts/count_store_template.py - CHI DOC. Dem cau theo store x template, va da tra loi trong 0.071 hay chua.
import csv, json, collections, os

ROOT = r"D:\Github\Zalo AI Challenge"
INV = os.path.join(ROOT, "reports", "continuous_learning", "PUBLIC_1000_INVENTORY.csv")
QS = os.path.join(ROOT, "public_test", "public_test", "questions.jsonl")
BASE = os.path.join(ROOT, "submissions", "BASELINE_PORTAL_071.jsonl")

store = {}
with open(QS, encoding="utf-8") as f:
    for l in f:
        if l.strip():
            q = json.loads(l); store[q["id"]] = q["business_id"]

answered = set()
with open(BASE, encoding="utf-8") as f:
    for l in f:
        if l.strip():
            r = json.loads(l)
            if r.get("type") != "abstain":
                answered.add(r["id"])

with open(INV, encoding="utf-8-sig", newline="") as f:
    rd = csv.DictReader(f)
    cols = rd.fieldnames
    rows = list(rd)
print("Cot inventory:", cols)
qcol = next((c for c in cols if "question" in c.lower()), None)
tcol = next((c for c in cols if "template" in c.lower()), None)
print("Dung cot:", qcol, tcol, "| so dong:", len(rows))
if not qcol or not tcol:
    raise SystemExit("Khong tim thay cot question/template. Gui dong header cho toi.")

cnt = collections.Counter(); ans = collections.Counter()
for r in rows:
    qid = r[qcol]
    key = (store.get(qid, "?"), r[tcol])
    cnt[key] += 1
    if qid in answered:
        ans[key] += 1

print("\nstore x template: tong | da tra loi trong 0.071 (40 dong dau)")
for k, n in sorted(cnt.items(), key=lambda x: -x[1])[:40]:
    print(f"  {k[0]:8s} {k[1]:42s} {n:4d} | {ans[k]:3d}")

by_t = collections.Counter(); by_ta = collections.Counter()
for (s, t), n in cnt.items():
    by_t[t] += n; by_ta[t] += ans[(s, t)]
print("\nTheo template (moi store):")
for t, n in sorted(by_t.items(), key=lambda x: -x[1]):
    print(f"  {t:42s} tong={n:4d} | da tra loi={by_ta[t]:3d} | chua={n-by_ta[t]}")
print("\nTong cau:", sum(cnt.values()), "| da tra loi:", sum(ans.values()))