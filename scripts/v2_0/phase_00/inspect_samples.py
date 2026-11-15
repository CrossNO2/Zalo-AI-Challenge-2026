import sys
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

print("=== SAMPLE QUESTIONS.JSONL IN TRAIN ===")
p_train_q = REPO_ROOT / "train" / "train" / "questions.jsonl"
if p_train_q.exists():
    with open(p_train_q, "r", encoding="utf-8") as f:
        first_lines = [json.loads(f.readline()) for _ in range(3)]
        print("Keys:", list(first_lines[0].keys()))
        print(json.dumps(first_lines[0], indent=2, ensure_ascii=False))

print("=== SAMPLE DATA/ML/TRAIN.JSONL ===")
p_ml_train = REPO_ROOT / "data" / "ml" / "train.jsonl"
if p_ml_train.exists():
    with open(p_ml_train, "r", encoding="utf-8") as f:
        first_lines = [json.loads(f.readline()) for _ in range(2)]
        print("Keys:", list(first_lines[0].keys()))
        print(json.dumps(first_lines[0], indent=2, ensure_ascii=False))
