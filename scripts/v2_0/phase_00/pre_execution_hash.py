import sys
import hashlib
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

def hash_file(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()

target_files = []

# Zip archives and docx
for p in REPO_ROOT.glob("*.zip"):
    target_files.append(p)
for p in REPO_ROOT.glob("*.docx"):
    target_files.append(p)

# Submissions
for p in (REPO_ROOT / "submissions").rglob("*"):
    if p.is_file():
        target_files.append(p)

# Train files
for p in (REPO_ROOT / "train").rglob("*"):
    if p.is_file():
        target_files.append(p)

# Public test files
for p in (REPO_ROOT / "public_test").rglob("*"):
    if p.is_file():
        target_files.append(p)

# Colab submission pack
for p in (REPO_ROOT / "colab_submission_pack").rglob("*"):
    if p.is_file():
        target_files.append(p)

# Data folder
if (REPO_ROOT / "data").exists():
    for p in (REPO_ROOT / "data").rglob("*"):
        if p.is_file():
            target_files.append(p)

print(f"Total target files to hash: {len(target_files)}")
hashes = {}
for p in sorted(target_files):
    rel = p.relative_to(REPO_ROOT).as_posix()
    size = p.stat().st_size
    # Compute hash
    h = hash_file(p)
    hashes[rel] = {
        "size_bytes": size,
        "sha256": h
    }

out_path = REPO_ROOT / "reports" / "v2_0" / "phase_00" / "pre_hashes.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(hashes, f, indent=2)

print(f"Pre-hashes recorded for {len(hashes)} files in {out_path}")
