import sys, json

sys.stdout.reconfigure(encoding="utf-8")

sub_records = {json.loads(line)["id"]: json.loads(line) for line in open("submissions/v2_1/submission.jsonl", encoding="utf-8") if line.strip()}
abstained_ids = {qid for qid, obj in sub_records.items() if obj.get("type") == "abstain"}

questions = [json.loads(line) for line in open("public_test/public_test/questions.jsonl", encoding="utf-8") if line.strip() and json.loads(line)["id"] in abstained_ids]

# Look at first 25 questions in 'other'
for i, q in enumerate(questions[:35]):
    t = q["question"]
    print(f"[{q['id']}] ({q['business_id']}): {t}")
