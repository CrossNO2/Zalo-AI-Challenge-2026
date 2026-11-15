import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

with open("scripts/v2_3/generate_independent_validation.py", "r", encoding="utf-8") as f:
    text = f.read()

pos = text.find("q_02feb595d6b7")
print(text[pos:pos+1500])
