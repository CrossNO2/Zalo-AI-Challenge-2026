import sys
from pathlib import Path
import hashlib

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

def hash_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while chunk := f.read(1024*1024):
            h.update(chunk)
    return h.hexdigest()

print("data/training contents:")
for p in (REPO_ROOT / "data" / "training").rglob("*"):
    print(f"  {p.relative_to(REPO_ROOT)} ({p.stat().st_size} bytes)")

# Compare data/public_test vs public_test/public_test
diffs = 0
for p in (REPO_ROOT / "public_test" / "public_test").rglob("*"):
    if p.is_file():
        rel = p.relative_to(REPO_ROOT / "public_test" / "public_test")
        p2 = REPO_ROOT / "data" / "public_test" / rel
        if not p2.exists():
            print(f"Missing in data/public_test: {rel}")
            diffs += 1
        else:
            h1 = hash_file(p)
            h2 = hash_file(p2)
            if h1 != h2:
                print(f"Hash mismatch for {rel}")
                diffs += 1
print(f"data/public_test vs public_test/public_test diffs: {diffs}")
