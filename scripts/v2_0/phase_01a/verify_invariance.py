import sys
import json
import hashlib
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

def hash_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while chunk := f.read(1024*1024):
            h.update(chunk)
    return h.hexdigest()

with open(REPO_ROOT / "reports" / "v2_0" / "phase_00" / "pre_hashes.json", "r", encoding="utf-8") as f:
    pre_hashes = json.load(f)

checks = [
    "public_test.zip",
    "train.zip",
    "colab_submission_pack.zip",
    "public_test/public_test/questions.jsonl",
    "train/train/questions.jsonl",
    "train/train/answers.jsonl",
    "submissions/v0/submission.jsonl",
    "submissions/v1/submission.jsonl",
    "submissions/v1_1/submission.jsonl",
    "submissions/v1_2/submission.jsonl"
]

all_ok = True
for c in checks:
    cur = hash_file(REPO_ROOT / c)
    exp = pre_hashes.get(c, {}).get("sha256")
    if cur != exp:
        print(f"FAILED on {c}: {cur} != {exp}")
        all_ok = False
    else:
        print(f"[OK] {c}")

print("Hash invariance check passed:", all_ok)
