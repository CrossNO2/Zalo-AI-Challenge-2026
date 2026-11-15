import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

with open("scripts/v2_5_dual_track_setup.py", "r", encoding="utf-8") as f:
    text = f.read()

pos = text.find("def eval_track1")
if pos == -1:
    pos = text.find("inventory_valuation")
print(text[pos:pos+2500])
