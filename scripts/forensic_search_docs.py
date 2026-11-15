import os
import glob
import sys

sys.stdout.reconfigure(encoding="utf-8")

paths = glob.glob("public_test/**/*.*", recursive=True) + glob.glob("docs/**/*.*", recursive=True) + glob.glob("*.md")
keywords = ["private", "public", "leaderboard", "thang điểm", "công thức", "phần trăm", "tỉ lệ", "split", "tổng điểm", "penalized"]

for p in paths:
    if p.endswith((".md", ".txt", ".json")):
        try:
            with open(p, "r", encoding="utf-8", errors="ignore") as f:
                for idx, line in enumerate(f):
                    if any(k in line.lower() for k in keywords):
                        print(f"{p}:{idx+1}: {line.strip()[:120]}")
        except Exception as e:
            pass
