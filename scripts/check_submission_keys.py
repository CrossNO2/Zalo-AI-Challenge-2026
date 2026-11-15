import json

for sub_path in [
    "submissions/v0/submission.jsonl",
    "submissions/v1/submission.jsonl",
    "submissions/v1_1/submission.jsonl",
    "submissions/v1_2/submission.jsonl",
    "submissions/v2_0/submission.jsonl",
    "submissions/v2_1/submission.jsonl",
    "submissions/v2_3/submission.jsonl",
    "submissions/v2_4/submission.jsonl",
    "submissions/v2_5/submission.jsonl",
    "submissions/v2_6/submission.jsonl",
    "submissions/experimental_v2_6_1/submission.jsonl"
]:
    with open(sub_path, "r", encoding="utf-8") as f:
        first_answers = []
        for line in f:
            d = json.loads(line.strip())
            if d.get("type") != "abstain":
                first_answers.append(d)
                if len(first_answers) >= 3:
                    break
    print(f"=== {sub_path} ===")
    for a in first_answers:
        print(" ", a)
