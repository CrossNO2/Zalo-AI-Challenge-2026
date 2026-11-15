import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

for p in (REPO_ROOT / "data").iterdir():
    print(f"data/{p.name} ({'DIR' if p.is_dir() else str(p.stat().st_size) + ' bytes'})")
    if p.is_dir():
        for sub in p.iterdir():
            print(f"   -- {sub.name} ({'DIR' if sub.is_dir() else str(sub.stat().st_size) + ' bytes'})")
