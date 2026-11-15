import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

with open("scripts/v2_3/generate_independent_validation.py", "r", encoding="utf-8") as f:
    text = f.read()

pos = text.find("q_b2bbe9c1e9fc")
print(text[pos:pos+2000])
