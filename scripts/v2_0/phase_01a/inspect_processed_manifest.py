import sys
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

p = REPO_ROOT / "data" / "ml" / "processed" / "v1" / "dataset_manifest.json"
if p.exists():
    with open(p, "r", encoding="utf-8") as f:
        print("=== processed/v1/dataset_manifest.json ===")
        print(f.read())
