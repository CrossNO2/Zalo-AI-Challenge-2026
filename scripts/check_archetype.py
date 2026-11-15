import csv, collections, re, sys
sys.stdout.reconfigure(encoding="utf-8")
P = r"D:\Github\Zalo AI Challenge\reports\archetype\question_classes.csv"
rows = list(csv.DictReader(open(P, encoding="utf-8-sig", newline="")))
keys = list(rows[0].keys())
print("cot:", keys)
def col(sub):
    return next((k for k in keys if sub in k.lower()), None)
ci, ca, cq = col("intent"), col("answer"), col("question")
print("dung cot: intent =", ci, "| answer =", ca, "| question =", cq)

print("\n== 1. intent x answer_type (top 30) ==")
ct = collections.Counter((r[ci], r[ca]) for r in rows)
for (i, a), n in ct.most_common(30):
    print(f"  {n:4d}  {i:30s} {a}")

print("\n== 2. kiem tra nhan U co khop unanswerable khong ==")
mis = [r for r in rows if r[ci].startswith("U") != (r[ca] == "unanswerable")]
print("  so dong lech:", len(mis), "/", len(rows))
for r in mis[:5]:
    print("   ", r[ci], "|", r[ca], "|", r[cq][:80])

print("\n== 3. 5 cau mau cho 6 intent lon nhat ==")
top = [i for i, _ in collections.Counter(r[ci] for r in rows).most_common(6)]
for i in top:
    print(f"\n-- {i}")
    for r in [x for x in rows if x[ci] == i][:5]:
        print(f"   [{r[ca]}] {r[cq][:110]}")
