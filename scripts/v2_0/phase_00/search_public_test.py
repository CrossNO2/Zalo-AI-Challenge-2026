import sys
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

with open(REPO_ROOT / "reports" / "v2_0" / "phase_00" / "raw_repo_scan.json", "r", encoding="utf-8") as f:
    files = json.load(f)

print("All files in public_test/ directory:")
for item in files:
    if item["rel_path"].startswith("public_test/"):
        print(f"  {item['rel_path']} ({item['size_bytes']} bytes)")
