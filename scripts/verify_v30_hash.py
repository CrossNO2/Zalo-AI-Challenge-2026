import os
import sys
import json
import hashlib

sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = r"D:\Github\Zalo AI Challenge"
os.chdir(ROOT_DIR)

sub_file = "submissions/v3_0/submission.jsonl"
with open(sub_file, "rb") as f:
    h = hashlib.sha256(f.read()).hexdigest()

print(f"Verified V3.0 SHA256: {h}")
expected = "c8bf674c74f644fe2aad34d0618c4657783570c1d506c256f1cd0b2d6923c64b"
print(f"Matches Expected ({expected})? {h == expected}")
