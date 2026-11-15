import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

with open("scripts/v2_5_dual_track_setup.py", "r", encoding="utf-8") as f:
    text = f.read()

pos = text.find("q_77085d36e011")
print(text[pos-100:pos+1200])
