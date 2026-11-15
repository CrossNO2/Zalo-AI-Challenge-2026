import json

for sub_path in ["submissions/v2_6/submission.jsonl", "submissions/experimental_v2_6_1/submission.jsonl"]:
    with open(sub_path, "r", encoding="utf-8") as f:
        has_answer = 0
        has_value = 0
        has_both = 0
        neither = 0
        abstains = 0
        value_keys = []
        for line in f:
            d = json.loads(line.strip())
            if d.get("type") == "abstain":
                abstains += 1
                continue
            a = "answer" in d
            v = "value" in d
            if a and v:
                has_both += 1
            elif a:
                has_answer += 1
            elif v:
                has_value += 1
                value_keys.append(d["id"])
            else:
                neither += 1
        print(f"=== {sub_path} ===")
        print(f"Abstains: {abstains}")
        print(f"Has 'answer' only: {has_answer}")
        print(f"Has 'value' only: {has_value}")
        print(f"Has both: {has_both}")
        print(f"Neither: {neither}")
        print(f"Questions with 'value' only ({len(value_keys)}): {value_keys}")
