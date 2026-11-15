import os
import sys
import json
import hashlib
from typing import Dict, Any, List

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_DIR = os.path.join(REPO_ROOT, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from validator import PlanValidator

SYSTEM_PROMPT = (
    "You are DataMate Query Planner. Your task is to analyze Vietnamese business questions "
    "and produce a strict StructuredQueryPlan_v1 JSON execution plan adhering to the official "
    "schema. Do not write SQL. Do not calculate numbers. Output only the JSON object."
)

def format_sft_sample(sample: Dict[str, Any]) -> Dict[str, Any]:
    biz = sample["business_id"]
    as_of = sample["as_of_date"]
    question = sample["question"]
    plan = sample["target_plan"]

    user_content = f"Business ID: {biz}\nAs of date: {as_of}\nQuestion: {question}"
    assistant_content = json.dumps(plan, ensure_ascii=False)

    return {
        "sample_id": sample["sample_id"],
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
            {"role": "assistant", "content": assistant_content}
        ]
    }

def run_sft_formatting():
    data_dir = os.path.join(REPO_ROOT, "data", "ml")
    train_in = os.path.join(data_dir, "train.jsonl")
    val_in = os.path.join(data_dir, "validation.jsonl")

    train_out = os.path.join(data_dir, "train_sft.jsonl")
    val_out = os.path.join(data_dir, "validation_sft.jsonl")

    validator = PlanValidator(repo_root=REPO_ROOT)

    # 1. Format Train SFT
    with open(train_in, "r", encoding="utf-8") as f:
        train_raw = [json.loads(line) for line in f]

    train_sft = []
    for s in train_raw:
        sft_item = format_sft_sample(s)
        # Serialization Test
        plan_str = sft_item["messages"][2]["content"]
        parsed = json.loads(plan_str)
        val_res = validator.validate(parsed)
        assert val_res.is_valid, f"Train sample {s['sample_id']} failed validation after serialization!"
        train_sft.append(sft_item)

    with open(train_out, "w", encoding="utf-8") as f:
        for item in train_sft:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

    # 2. Format Validation SFT
    with open(val_in, "r", encoding="utf-8") as f:
        val_raw = [json.loads(line) for line in f]

    val_sft = []
    for s in val_raw:
        sft_item = format_sft_sample(s)
        # Serialization Test
        plan_str = sft_item["messages"][2]["content"]
        parsed = json.loads(plan_str)
        val_res = validator.validate(parsed)
        assert val_res.is_valid, f"Val sample {s['sample_id']} failed validation after serialization!"
        val_sft.append(sft_item)

    with open(val_out, "w", encoding="utf-8") as f:
        for item in val_sft:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

    def hash_f(p):
        h = hashlib.sha256()
        with open(p, "rb") as f:
            while c := f.read(65536): h.update(c)
        return h.hexdigest().upper()

    print(f"SFT Formatting completed successfully!")
    print(f"train_sft.jsonl: {len(train_sft)} samples (SHA256={hash_f(train_out)})")
    print(f"validation_sft.jsonl: {len(val_sft)} samples (SHA256={hash_f(val_out)})")
    print("All serialized assistant plans verified 100% compliant with PlanValidator!")

if __name__ == "__main__":
    run_sft_formatting()
