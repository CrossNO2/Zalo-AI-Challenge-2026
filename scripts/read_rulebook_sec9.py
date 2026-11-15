import sys
sys.stdout.reconfigure(encoding="utf-8")

with open("public_test/public_test/rulebook.md", "r", encoding="utf-8") as f:
    lines = f.readlines()

for i in range(140, min(185, len(lines))):
    print(f"{i+1}: {lines[i].strip()}")
