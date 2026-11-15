# scripts/compare_dryrun_v32.py - so sÃ¡nh dry run vá»›i V3.2, KHÃ”NG sá»­a file nÃ o
import csv, json, collections

dry = list(csv.DictReader(open(r"reports\dry_run_1000\dry_run_all.csv", encoding="utf-8-sig")))
base = {}
for line in open(r"submissions\BASELINE_PORTAL_061.jsonl", encoding="utf-8"):
    if line.strip():
        r = json.loads(line)
        base[r["id"]] = r

def is_ans(t):
    return t not in (None, "", "abstain", "None")

cats = collections.defaultdict(list)
for d in dry:
    qid = d["id"]
    b = base.get(qid, {"type": "abstain"})
    dans = is_ans(d["type"])
    bans = is_ans(b.get("type"))
    if dans and bans:
        key = "GIONG" if str(b.get("answer")) == d["answer"] else "XUNG_DOT"
    elif dans:
        key = "MOI"
    elif bans:
        key = "MAT"
    else:
        continue
    cats[key].append((qid, d["store"], d["template"], d["answer"], b.get("type"), b.get("answer")))

for k in ["GIONG", "XUNG_DOT", "MOI", "MAT"]:
    print(f"{k}: {len(cats[k])}")

for k in ["XUNG_DOT", "MOI"]:
    print(f"\n== {k} ==")
    for row in cats[k]:
        print("  id=%s store=%s tmpl=%s dry=%s | v32_type=%s v32=%s" % row)

v32_total = sum(1 for r in base.values() if is_ans(r.get("type")))
print(f"\nV3.2 tá»•ng cÃ¢u tráº£ lá»i: {v32_total}")
