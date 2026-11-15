import sys
import os
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

for base in [REPO_ROOT / "public_test" / "public_test" / "data" / "dev_001",
             REPO_ROOT / "data" / "public_test" / "data" / "dev_001"]:
    print(f"\nListing {base}:")
    for fname in os.listdir(base):
        print(f"  {repr(fname)} -> {fname}")
