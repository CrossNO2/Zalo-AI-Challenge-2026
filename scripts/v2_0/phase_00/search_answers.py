import sys
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

with open(REPO_ROOT / "reports" / "v2_0" / "phase_00" / "raw_repo_scan.json", "r", encoding="utf-8") as f:
    files = json.load(f)

print("Files matching 'answer' or 'label' or 'ground':")
for item in files:
    rp = item["rel_path"].lower()
    if any(k in rp for k in ["answer", "label", "ground", "gold", "truth"]):
        print(f"  {item['rel_path']} ({item['size_bytes']} bytes)")

print("\nAll files in train/ directory:")
for item in files:
    if item["rel_path"].startswith("train/"):
        print(f"  {item['rel_path']} ({item['size_bytes']} bytes)")
