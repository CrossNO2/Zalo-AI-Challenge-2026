import json
import sys

sys.stdout.reconfigure(encoding="utf-8")

with open("submissions/v4_0/submission.jsonl", "r", encoding="utf-8") as f:
    sub = [json.loads(l) for l in f]

with open("public_test/public_test/questions.jsonl", "r", encoding="utf-8") as f:
    questions = {json.loads(l)["id"]: json.loads(l) for l in f}

answered = [s for s in sub if s["type"] != "abstain"]
print(f"Total answered: {len(answered)}")
for a in answered:
    qid = a["id"]
    q = questions[qid]
    print(f"[{qid}] Store: {q['business_id']} | Type: {a['type']:6s} | Ans: {str(a['answer']):12s} | AsOf: {q.get('as_of_date')} | Q: {q['question']}")
