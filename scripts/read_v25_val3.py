import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

with open("scripts/v2_5_run_dual_track_validation.py", "r", encoding="utf-8") as f:
    text = f.read()

pos = text.find("q_78b932b4a560")
print(text[pos:pos+1500])
