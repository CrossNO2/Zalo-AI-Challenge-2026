import csv, collections, sys, random
sys.stdout.reconfigure(encoding="utf-8")
SRC = r"D:\Github\Zalo AI Challenge\reports\archetype\intent_rules_v4.csv"
rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig", newline="")))

for intent, major in [("PCT", "percent"), ("ITEM_REV", "number")]:
    sub = [r for r in rows if r["intent_v4"] == intent]
    off = [r for r in sub if r["answer_type"] != major]
    print(f"\n== {intent}: {len(off)} / {len(sub)} cau lech khoi '{major}' ==")
    print("  loai dap an lech:", dict(collections.Counter(r["answer_type"] for r in off)))
    print("  rule khop (top 5):", dict(collections.Counter(r["rule"] for r in off).most_common(5)))
    random.seed(3)
    for r in random.sample(off, min(20, len(off))):
        print(f"  [{r['answer_type']}] {r['question'][:115]}")
