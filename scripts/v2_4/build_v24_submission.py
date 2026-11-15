import sys, json, csv, hashlib, re, sqlite3
from pathlib import Path
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
DATA_DIR = REPO_ROOT / "public_test" / "public_test" / "data"
PUB_TEST = REPO_ROOT / "public_test" / "public_test" / "questions.jsonl"
SUB_V23 = REPO_ROOT / "submissions" / "v2_3" / "submission.jsonl"
SUB_V24_DIR = REPO_ROOT / "submissions" / "v2_4"
REP_V24_DIR = REPO_ROOT / "reports" / "v2_4"

SUB_V24_DIR.mkdir(parents=True, exist_ok=True)
REP_V24_DIR.mkdir(parents=True, exist_ok=True)

# 1. Verify V2.3 Baseline
with open(SUB_V23, "rb") as f:
    v23_bytes = f.read()
v23_sha = hashlib.sha256(v23_bytes).hexdigest()
assert v23_sha == "de58869cb9a163292b278d2b452873191988ce7668ebafba0c63b26d26e5ba00", f"V2.3 hash mismatch: {v23_sha}"
print(f"Verified V2.3 SHA256: {v23_sha}")

# Load all public test questions
with open(PUB_TEST, encoding="utf-8") as f:
    all_qs = [json.loads(line) for line in f]
qs_by_id = {q["id"]: q for q in all_qs}

# Load V2.3 submissions
with open(SUB_V23, encoding="utf-8") as f:
    v23_subs = [json.loads(line) for line in f]

# 37 Promoted Questions & Verified Answers
from run_exact_dual_track import candidates, results

promoted_answers = {r["question_id"]: r["predicted_value"] for r in results}
print(f"Loaded {len(promoted_answers)} promoted answers for WP2")

# Check all 37 are in dev_006 or dev_010
for qid in promoted_answers:
    assert qs_by_id[qid]["business_id"] in ("dev_006", "dev_010"), f"{qid} not in dev_006/dev_010"

# Build V2.4 submissions
v24_subs = []
for sub in v23_subs:
    qid = sub["id"]
    if qid in promoted_answers:
        # Promoted to number
        v24_subs.append({
            "id": qid,
            "answer": promoted_answers[qid]
        })
    else:
        # Preserve exact V2.3 prediction
        v24_subs.append(sub)

assert len(v24_subs) == 1000, f"Expected 1000 lines, got {len(v24_subs)}"

# Write submissions/v2_4/submission.jsonl
v24_sub_path = SUB_V24_DIR / "submission.jsonl"
with open(v24_sub_path, "w", encoding="utf-8", newline="\n") as f:
    for item in v24_subs:
        f.write(json.dumps(item, ensure_ascii=False) + "\n")

with open(v24_sub_path, "rb") as f:
    v24_bytes = f.read()
v24_sha = hashlib.sha256(v24_bytes).hexdigest()
print(f"Generated submissions/v2_4/submission.jsonl (SHA256: {v24_sha})")

# Distribution check
sub_counts = Counter()
for s in v24_subs:
    ans = s["answer"]
    if ans == "abstain":
        sub_counts["abstain"] += 1
    elif isinstance(ans, (int, float)):
        sub_counts["number"] += 1
    elif isinstance(ans, str) and re.match(r"^\d{4}-\d{2}-\d{2}$", ans):
        sub_counts["date"] += 1
    else:
        sub_counts["other"] += 1

print("V2.4 Distribution:", dict(sub_counts))
assert sub_counts["abstain"] == 923
assert sub_counts["number"] == 74
assert sub_counts["date"] == 3
assert sub_counts["other"] == 0

print("All assertion gates passed for submission!")
