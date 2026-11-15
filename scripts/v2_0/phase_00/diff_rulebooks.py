import sys
import difflib
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

with open(REPO_ROOT / "train" / "train" / "rulebook.md", "r", encoding="utf-8") as f:
    train_rb = f.readlines()

with open(REPO_ROOT / "public_test" / "public_test" / "rulebook.md", "r", encoding="utf-8") as f:
    test_rb = f.readlines()

print(f"train rulebook lines: {len(train_rb)}")
print(f"public_test rulebook lines: {len(test_rb)}")

diff = list(difflib.unified_diff(train_rb, test_rb, fromfile="train/rulebook.md", tofile="public_test/rulebook.md"))
print(f"Diff lines count: {len(diff)}")
print("First 40 diff lines:")
for line in diff[:40]:
    print(line, end="")
