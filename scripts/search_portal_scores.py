import glob
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")

print("=== SEARCHING FOR PORTAL OR SUBMISSION SCORE REFERENCES ===")
for p in glob.glob("reports/**/*.md", recursive=True):
    with open(p, "r", encoding="utf-8", errors="ignore") as f:
        text = f.read()
        for i, line in enumerate(text.splitlines()):
            ll = line.lower()
            if any(k in ll for k in ["public score", "lần ", "submission lần", "portal score", "0.02"]):
                print(f"{p}:{i+1}: {line.strip()[:100]}")
