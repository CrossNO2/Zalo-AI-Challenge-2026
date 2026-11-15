import sys
import zipfile
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

with zipfile.ZipFile(REPO_ROOT / "train.zip", "r") as z:
    names = z.namelist()
    print(f"Total files in train.zip: {len(names)}")
    matches = [n for n in names if "biz_101" in n]
    print(f"Files matching biz_101: {matches}")
