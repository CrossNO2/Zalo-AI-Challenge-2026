import sys
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

quarantine_path = REPO_ROOT / "data" / "ml" / "processed" / "v1" / "quarantine.jsonl"
with open(quarantine_path, "r", encoding="utf-8") as f:
    for i in range(3):
        sample = json.loads(f.readline())
        print(f"Sample {i+1} keys:", list(sample.keys()))
        print("Sample:", json.dumps(sample, indent=2, ensure_ascii=False)[:400])
