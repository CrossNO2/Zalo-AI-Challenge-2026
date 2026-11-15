import sys
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

with open(REPO_ROOT / "public_test" / "public_test" / "questions.jsonl", "r", encoding="utf-8") as f:
    test_ids = set(json.loads(line)["id"] for line in f if line.strip())

with open(REPO_ROOT / "train" / "train" / "questions.jsonl", "r", encoding="utf-8") as f:
    train_ids = set(json.loads(line)["id"] for line in f if line.strip())

def check_leakage(path, name):
    if not path.exists(): return
    with open(path, "r", encoding="utf-8") as f:
        qids = set()
        for line in f:
            if line.strip():
                d = json.loads(line)
                qid = d.get("source_question_id") or d.get("id") or d.get("question_id")
                qids.add(qid)
    leak_test = qids.intersection(test_ids)
    leak_train = qids.intersection(train_ids)
    print(f"\n{name} ({len(qids)} items):")
    print(f"  Overlap with public_test IDs: {len(leak_test)} {list(leak_test)[:5] if leak_test else 'None'}")
    print(f"  Overlap with train IDs: {len(leak_train)}")

check_leakage(REPO_ROOT / "data" / "ml" / "train.jsonl", "data/ml/train.jsonl")
check_leakage(REPO_ROOT / "data" / "ml" / "golden_dataset_approved.jsonl", "data/ml/golden_dataset_approved.jsonl")
check_leakage(REPO_ROOT / "colab_submission_pack" / "train_chat_sft.jsonl", "colab_submission_pack/train_chat_sft.jsonl")
check_leakage(REPO_ROOT / "colab_submission_pack" / "val_chat_sft.jsonl", "colab_submission_pack/val_chat_sft.jsonl")
