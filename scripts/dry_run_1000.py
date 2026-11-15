# scripts/dry_run_1000.py — chạy engine trên 1000 câu Public, KHÔNG tạo submission
import sys, json, csv, os, collections
sys.path.insert(0, r"D:\Github\Zalo AI Challenge\experiments\e2e_public")
import run_public_e2e as E
import pandas as pd

OUT = r"D:\Github\Zalo AI Challenge\reports\dry_run_1000"
os.makedirs(OUT, exist_ok=True)

questions = [json.loads(l) for l in open(E.PUBLIC_Q_FILE, encoding="utf-8") if l.strip()]
inv = pd.read_csv(E.INVENTORY_FILE)
inv_dict = {r["question_id"]: r.to_dict() for _, r in inv.iterrows()}

ex = E.E2EExecutor(E.StoreDataManager())

rows = []
for q in questions:
    try:
        r = ex.execute_question(q, inv_dict.get(q["id"], {}))
    except Exception as e:
        r = {"final_type": "abstain", "final_answer": None, "abstention_reason": f"EXC:{e}"}
    rows.append({
        "id": q["id"],
        "store": q["business_id"],
        "type": r.get("final_type"),
        "answer": r.get("final_answer"),
        "reason": r.get("abstention_reason"),
        "template": r.get("intent_template"),
    })

with open(os.path.join(OUT, "dry_run_all.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

answered = [r for r in rows if r["type"] not in (None, "abstain")]
print(f"Tổng: {len(rows)} | trả lời: {len(answered)} | abstain: {len(rows)-len(answered)}")

by_store = collections.Counter(r["store"] for r in answered)
print("\nSố câu trả lời theo store:")
for s, n in sorted(by_store.items()):
    print(f"  {s}: {n}")

by_reason = collections.Counter(r["reason"] for r in rows if r["type"] in (None, "abstain"))
print("\nTop lý do abstain:")
for k, n in by_reason.most_common(10):
    print(f"  {n:4d}  {k}")