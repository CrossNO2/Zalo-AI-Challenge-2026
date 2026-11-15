import sys
import os
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

def find_mojibake(root_dir):
    mojibake_files = []
    for root, dirs, files in os.walk(root_dir):
        for name in files + dirs:
            # Check characters typical of cp437 mojibake
            if any(c in name for c in ['├', '┤', '│', '─', '┬', '┴', '┼', '║', '═', 'ß', '║', '┐', '└', '┘', '┌']):
                full_path = Path(root) / name
                mojibake_files.append(full_path.relative_to(REPO_ROOT).as_posix())
    return mojibake_files

print("Mojibake files in train/:")
for f in find_mojibake(REPO_ROOT / "train"):
    print(" ", f)

print("\nMojibake files in public_test/:")
for f in find_mojibake(REPO_ROOT / "public_test"):
    print(" ", f)
