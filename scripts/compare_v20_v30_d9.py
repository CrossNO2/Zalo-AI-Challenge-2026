import json
import sys

sys.stdout.reconfigure(encoding="utf-8")

with open("submissions/v2_0/submission.jsonl", "r", encoding="utf-8") as f:
    v2_0_answers = {json.loads(l)["id"]: json.loads(l) for l in f if json.loads(l).get("type") != "abstain"}

with open("submissions/v3_0/submission.jsonl", "r", encoding="utf-8") as f:
    v3_0_answers = {json.loads(l)["id"]: json.loads(l) for l in f if json.loads(l).get("type") != "abstain"}

with open("public_test/public_test/questions.jsonl", "r", encoding="utf-8") as f:
    pub_q = {json.loads(l)["id"]: json.loads(l) for l in f}

d9_in_v20 = {qid: ans for qid, ans in v2_0_answers.items() if pub_q.get(qid, {}).get("business_id") == "dev_009"}
print(f"Total dev_009 answers in V2.0: {len(d9_in_v20)}")

for qid, ans in d9_in_v20.items():
    ans_v20 = ans.get("answer")
    ans_v30 = v3_0_answers.get(qid, {}).get("answer")
    qtext = pub_q[qid]["question"]
    print(f"[{qid}] V2.0={ans_v20} | V3.0={ans_v30} | Match={ans_v20 == ans_v30} | {qtext[:60]}")
