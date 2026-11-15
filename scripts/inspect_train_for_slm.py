import json, collections, os
ROOT = r"D:\Github\Zalo AI Challenge"
TQ = os.path.join(ROOT, "train", "train", "questions.jsonl")
TA = os.path.join(ROOT, "train", "train", "answers.jsonl")
FR = os.path.join(ROOT, "reports", "train_3000_question_frames.jsonl")
GOLD = os.path.join(ROOT, "experiments", "overnight_autonomous_qlora", "data", "gold_train.jsonl")

qs = [json.loads(l) for l in open(TQ, encoding="utf-8") if l.strip()]
ans = {}
for l in open(TA, encoding="utf-8"):
    if l.strip():
        r = json.loads(l); ans[r["id"]] = r
print("cau hoi train:", len(qs), "| co dap an:", sum(1 for q in qs if q["id"] in ans))
print("dap an null (unanswerable/abstain?):", sum(1 for q in qs if ans.get(q["id"], {}).get("answer") is None))
print("so business:", len({q["business_id"] for q in qs}))
print("cau moi business:", dict(sorted(collections.Counter(q["business_id"] for q in qs).items())))
if os.path.exists(FR):
    fr = [json.loads(l) for l in open(FR, encoding="utf-8") if l.strip()]
    print("frames:", len(fr), "| truong:", list(fr[0].keys()) if fr else [])
else:
    print("KHONG CO frames:", FR)
if os.path.exists(GOLD):
    g = [json.loads(l) for l in open(GOLD, encoding="utf-8") if l.strip()]
    print("gold plan:", len(g))
