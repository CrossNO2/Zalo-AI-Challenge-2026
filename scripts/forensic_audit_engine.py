import sys
import json
import hashlib
import os
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = r"D:\Github\Zalo AI Challenge"
os.chdir(ROOT_DIR)

print("=== RUNNING FORENSIC AUDIT ENGINE ===")

# 1. HASH AUDIT OF ALL SUBMISSION FILES
sub_files = {}
for root, dirs, files in os.walk("submissions"):
    for f in files:
        if f.endswith(".jsonl"):
            p = os.path.join(root, f)
            with open(p, "rb") as fp:
                h = hashlib.sha256(fp.read()).hexdigest()
            # Count lines and types
            lines = []
            with open(p, "r", encoding="utf-8") as fp:
                for line in fp:
                    if line.strip():
                        lines.append(json.loads(line.strip()))
            types = pd.Series([x.get("type") for x in lines]).value_counts().to_dict()
            sub_files[p] = {
                "sha256": h,
                "total_lines": len(lines),
                "unique_ids": len(set(x.get("id") for x in lines)),
                "types": types,
                "mtime": os.path.getmtime(p)
            }

for p, info in sorted(sub_files.items()):
    print(f"\nFile: {p}")
    print(f"  SHA256: {info['sha256']}")
    print(f"  Lines: {info['total_lines']}, Unique IDs: {info['unique_ids']}")
    print(f"  Types: {info['types']}")
