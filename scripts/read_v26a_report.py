import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

with open('reports/v2_6a/FINAL_AUDIT_REPORT.md', 'r', encoding='utf-8') as f:
    print(f.read())
