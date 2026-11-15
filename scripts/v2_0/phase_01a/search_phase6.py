import sys
import os
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

print("Files matching 'canonical' or 'phase6' or 'phase_6':")
for p in REPO_ROOT.rglob("*"):
    if p.is_file():
        name = p.name.lower()
        if "phase" in name or "canonical" in name or "schema" in name:
            if not any(ign in str(p) for ign in [".git", ".venv", "__pycache__"]):
                print(f"  {p.relative_to(REPO_ROOT)} ({p.stat().st_size} bytes)")
