import sys
import zipfile
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

with zipfile.ZipFile(REPO_ROOT / "train.zip", "r") as z:
    for n in z.namelist():
        if "sqlite" in n.lower():
            print("SQLite in train.zip:", n, z.getinfo(n).file_size)
