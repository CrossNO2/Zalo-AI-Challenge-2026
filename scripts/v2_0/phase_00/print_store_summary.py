import sys
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

with open(REPO_ROOT / "reports" / "v2_0" / "phase_00" / "store_metadata.json", "r", encoding="utf-8") as f:
    meta = json.load(f)

print("=== PUBLIC TEST STORES (14) ===")
for sid, s in meta["public_test_stores"].items():
    exts = list(set(f["ext"] for f in s["files"]))
    print(f"  {sid}: files={s['files_count']} ({exts}) | desc: {s['business_description'][:100]}...")

print("\n=== TRAIN STORES (30) ===")
for sid, s in meta["train_stores"].items():
    exts = list(set(f["ext"] for f in s["files"]))
    print(f"  {sid}: files={s['files_count']} ({exts}) | desc: {s['business_description'][:100]}...")
