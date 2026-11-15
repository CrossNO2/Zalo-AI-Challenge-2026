import sys
import zipfile
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

with zipfile.ZipFile(REPO_ROOT / "train.zip", "r") as z:
    for info in z.infolist():
        if "biz_101" in info.filename and "pos.sqlite" in info.filename:
            print("biz_101/pos.sqlite in train.zip:", info.filename, "file_size:", info.file_size, "compress_size:", info.compress_size)
