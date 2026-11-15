import sys
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

for v in ["v0", "v1", "v1_1", "v1_2"]:
    p = REPO_ROOT / "submissions" / v / "submission.jsonl"
    with open(p, "r", encoding="utf-8") as f:
        first = json.loads(f.readline())
        print(f"{v} keys:", list(first.keys()), "first item:", first)
