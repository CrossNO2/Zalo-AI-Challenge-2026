import sys
import json
from pathlib import Path
from collections import Counter

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

def inspect_ml_file(path):
    if not path.exists():
        print(f"{path.name} does not exist.")
        return []
    records = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))
    print(f"\n=== {path.name} ({len(records)} records) ===")
    sample = records[0]
    print("Keys:", list(sample.keys()))
    qids = [r.get("source_question_id") or r.get("question_id") or r.get("id") for r in records]
    print(f"Unique source question IDs: {len(set(qids))} / {len(qids)}")
    return records

ml_train = inspect_ml_file(REPO_ROOT / "data" / "ml" / "train.jsonl")
golden = inspect_ml_file(REPO_ROOT / "data" / "ml" / "golden_dataset_approved.jsonl")
colab_train_sft = inspect_ml_file(REPO_ROOT / "colab_submission_pack" / "train_chat_sft.jsonl")
colab_val_sft = inspect_ml_file(REPO_ROOT / "colab_submission_pack" / "val_chat_sft.jsonl")
