import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

with open('reports/post_submission_forensic/FORENSIC_REPORT.md', 'r', encoding='utf-8') as f:
    text = f.read()
    print(text[7000:12000])
