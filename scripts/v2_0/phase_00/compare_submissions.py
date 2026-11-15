import sys
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

def load_sub(path):
    data = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                data.append(json.loads(line))
    return {d["id"]: d for d in data}

v0 = load_sub(REPO_ROOT / "submissions" / "v0" / "submission.jsonl")
v1 = load_sub(REPO_ROOT / "submissions" / "v1" / "submission.jsonl")
v1_1 = load_sub(REPO_ROOT / "submissions" / "v1_1" / "submission.jsonl")
v1_2 = load_sub(REPO_ROOT / "submissions" / "v1_2" / "submission.jsonl")

print("Submission counts:")
print(f"v0: {len(v0)}")
print(f"v1: {len(v1)}")
print(f"v1_1: {len(v1_1)}")
print(f"v1_2: {len(v1_2)}")

def summarize(sub, name):
    types = {}
    for d in sub.values():
        t = d.get("type")
        types[t] = types.get(t, 0) + 1
    print(f"{name} summary: {types}")

summarize(v0, "v0")
summarize(v1, "v1")
summarize(v1_1, "v1.1")
summarize(v1_2, "v1.2")

diff_11_12 = []
for qid, d11 in v1_1.items():
    d12 = v1_2.get(qid)
    if d11 != d12:
        diff_11_12.append((qid, d11, d12))

print(f"\nDiff count between v1.1 and v1.2: {len(diff_11_12)}")
for qid, d11, d12 in diff_11_12[:25]:
    print(f"  {qid}: v1.1={d11} vs v1.2={d12}")
