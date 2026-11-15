import glob

for p in glob.glob("scripts/**/*.py", recursive=True):
    with open(p, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()
        if "abstain" in content and "answer" in content:
            for i, line in enumerate(content.splitlines()):
                if "abstain" in line and ("answer" in line or "null" in line):
                    print(f"{p}:{i+1}: {line.strip()[:100]}")
