import sys
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

def list_businesses(base_dir):
    data_dir = base_dir / "data"
    if not data_dir.exists():
        return []
    return sorted([d.name for d in data_dir.iterdir() if d.is_dir()])

print("Businesses in train/train/data:", list_businesses(REPO_ROOT / "train" / "train"))
print("Businesses in public_test/public_test/data:", list_businesses(REPO_ROOT / "public_test" / "public_test"))
if (REPO_ROOT / "data" / "public_test").exists():
    print("Businesses in data/public_test/data:", list_businesses(REPO_ROOT / "data" / "public_test"))

print("\nFiles in colab_submission_pack:")
for p in (REPO_ROOT / "colab_submission_pack").iterdir():
    print(f"  {p.name} ({p.stat().st_size} bytes)")
