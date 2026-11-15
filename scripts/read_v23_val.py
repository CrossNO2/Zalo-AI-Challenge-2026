import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

with open("scripts/v2_3/generate_independent_validation.py", "r", encoding="utf-8") as f:
    text = f.read()

print(text[:3000])
