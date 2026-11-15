import csv, json, collections, sys, re
sys.stdout.reconfigure(encoding="utf-8")
SRC = r"D:\Github\Zalo AI Challenge\reports\archetype\intent_rules_v4.csv"
OUT = r"D:\Github\Zalo AI Challenge\reports\archetype\engine_intents_ready.json"
THR = 0.95

rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig", newline="")))
by = collections.defaultdict(list)
for r in rows:
    by[r["intent_v4"]].append(r)

ready = {}
print(f"{'INTENT':16s} {'N':>5s}  {'CHU_YEU':>10s}  {'DO_DUNG':>8s}  TRANG_THAI")
for intent in sorted(by, key=lambda k: -len(by[k])):
    sub = by[intent]
    n = len(sub)
    cnt = collections.Counter(r["answer_type"] for r in sub)
    top, tn = cnt.most_common(1)[0]
    prec = tn / n
    ok = prec >= THR and intent not in ("OTHER",)
    status = "SAN_SANG" if ok else "CHUA_DAT"
    print(f"{intent:16s} {n:5d}  {top:>10s}  {prec*100:7.1f}%  {status}")
    if ok:
        rules = sorted({r["rule"] for r in sub if r["rule"]})
        ready[intent] = {
            "n_train": n,
            "answer_type": top,
            "precision_by_type": round(prec, 4),
            "rule_pattern_seen": rules[:5],
            "note": "luat trong intent_rules_v4.py; chi dung cau hoi, khong dung dap an de gan nhan",
        }

with open(OUT, "w", encoding="utf-8") as f:
    json.dump({"threshold": THR, "ready_intents": ready,
               "not_ready": sorted(k for k in by if k not in ready)},
              f, ensure_ascii=False, indent=2)
print(f"\nNhom san sang: {len(ready)} | chua dat: {len(by) - len(ready)}")
print(f"Da ghi: {OUT}")
