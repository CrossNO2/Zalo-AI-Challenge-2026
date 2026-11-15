import json
with open("submissions/v2_4/submission.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        obj = json.loads(line)
        if obj.get("type") == "date":
            print(obj)
