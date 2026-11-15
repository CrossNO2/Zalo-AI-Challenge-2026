import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

with open("scripts/v2_3/build_v2_3_submission.py", "r", encoding="utf-8") as f:
    text = f.read()

pos = text.find("q_08f075b54698")
print(text[pos-100:pos+800])
