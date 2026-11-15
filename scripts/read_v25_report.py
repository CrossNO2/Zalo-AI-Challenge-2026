import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

with open('reports/v2_5/FINAL_ACCEPTANCE_REPORT.md', 'r', encoding='utf-8') as f:
    text = f.read()
    print(text[:3000])
