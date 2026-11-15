import sys
import hashlib
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

def hash_file(path):
    if not path.exists():
        return None
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()

files_to_compare = [
    REPO_ROOT / "train" / "train" / "rulebook.md",
    REPO_ROOT / "public_test" / "public_test" / "rulebook.md",
    REPO_ROOT / "train" / "train" / "calendar.csv",
    REPO_ROOT / "public_test" / "public_test" / "calendar.csv",
    REPO_ROOT / "colab_submission_pack" / "calendar.csv",
    REPO_ROOT / "train" / "train" / "questions.jsonl",
    REPO_ROOT / "public_test" / "public_test" / "questions.jsonl",
    REPO_ROOT / "data" / "public_test" / "questions.jsonl",
    REPO_ROOT / "colab_submission_pack" / "public_test" / "questions.jsonl",
]

for p in files_to_compare:
    print(f"{p.relative_to(REPO_ROOT)}: {hash_file(p)} (size: {p.stat().st_size if p.exists() else 0})")
