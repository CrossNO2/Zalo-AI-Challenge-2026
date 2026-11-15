import sys
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

manifest_path = REPO_ROOT / "data" / "ml" / "dataset_manifest.json"
if manifest_path.exists():
    with open(manifest_path, "r", encoding="utf-8") as f:
        print("=== dataset_manifest.json ===")
        print(f.read())

print("\n=== Listing data/ml files ===")
for p in (REPO_ROOT / "data" / "ml").rglob("*"):
    if p.is_file():
        print(f"  {p.relative_to(REPO_ROOT)} ({p.stat().st_size} bytes)")
