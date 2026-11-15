import sys
sys.stdout.reconfigure(encoding="utf-8")

with open("public_test/public_test/rulebook.md", "r", encoding="utf-8") as f:
    lines = f.readlines()

for i in range(0, 35):
    print(f"{i+1}: {lines[i].strip()}")
