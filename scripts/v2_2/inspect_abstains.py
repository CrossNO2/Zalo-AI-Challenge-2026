import sys, json

sys.stdout.reconfigure(encoding="utf-8")

# 1. Load V2.1 submission
sub_records = {}
with open("submissions/v2_1/submission.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        if line.strip():
            obj = json.loads(line)
            sub_records[obj["id"]] = obj

# 2. Extract abstained IDs
abstained_ids = {qid for qid, obj in sub_records.items() if obj.get("type") == "abstain"}
print(f"Total submission records: {len(sub_records)}")
print(f"Total abstained questions: {len(abstained_ids)}")

# 3. Load questions
questions = {}
with open("public_test/public_test/questions.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        if line.strip():
            obj = json.loads(line)
            questions[obj["id"]] = obj

print(f"Total public test questions: {len(questions)}")
print("Sample question:", list(questions.values())[0])

# Check business breakdown of abstained questions
from collections import Counter
biz_counter = Counter(questions[qid].get("business_id", "unknown") for qid in abstained_ids)
print("\nAbstained questions per business:")
for b, c in sorted(biz_counter.items()):
    print(f"  {b}: {c}")
