import sys, json, hashlib
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
SUB_V23 = REPO_ROOT / "submissions" / "v2_3" / "submission.jsonl"
SUB_V24 = REPO_ROOT / "submissions" / "v2_4" / "submission.jsonl"
PUB_TEST = REPO_ROOT / "public_test" / "public_test" / "questions.jsonl"

with open(SUB_V23, encoding="utf-8") as f:
    v23_lines = [json.loads(line) for line in f]
v23_dict = {x["id"]: x for x in v23_lines}

with open(SUB_V24, encoding="utf-8") as f:
    v24_lines = [json.loads(line) for line in f]
v24_dict = {x["id"]: x for x in v24_lines}

with open(PUB_TEST, encoding="utf-8") as f:
    pub_lines = [json.loads(line) for line in f]
pub_dict = {x["id"]: x for x in pub_lines}

# Test 1: Zero regression on 40 baseline substantive answers
v23_substantive = [x for x in v23_lines if x.get("type") != "abstain"]
assert len(v23_substantive) == 40

regression_failures = []
for item in v23_substantive:
    qid = item["id"]
    v23_val = item.get("value", item.get("answer"))
    v24_item = v24_dict[qid]
    v24_val = v24_item.get("value", v24_item.get("answer"))
    if v23_val != v24_val or item.get("type") != v24_item.get("type"):
        regression_failures.append((qid, item, v24_item))

print(f"Regression Check on 40 V2.3 baseline answers: {len(regression_failures)} failures")
assert len(regression_failures) == 0

# Test 2: Check 13 hard-locked abstains
HARD_LOCKED_13 = [
    "q_07b94ad70c67", "q_205d15c7fcb4", "q_2475479b1d5c", "q_30d24bf51cf1",
    "q_4b8f54c9c118", "q_583ebdc9da04", "q_6a79854746ec", "q_7662c140ae42",
    "q_9aa2ef84d762", "q_9c0b11c6d7d5", "q_9f5060fbe224", "q_b2e1bf249216",
    "q_df8c519aa9a1"
]
hard_locked_failures = []
for qid in HARD_LOCKED_13:
    if v24_dict[qid].get("type") != "abstain":
        hard_locked_failures.append((qid, v24_dict[qid]))

print(f"Hard-locked abstains check: {len(hard_locked_failures)} failures")
assert len(hard_locked_failures) == 0

# Test 3: Check only dev_006 and dev_010 were promoted in V2.4
diff_qids = []
for qid in v24_dict:
    if v24_dict[qid] != v23_dict[qid]:
        diff_qids.append(qid)

print(f"Total changed predictions in V2.4 vs V2.3: {len(diff_qids)}")
assert len(diff_qids) == 27
for qid in diff_qids:
    bid = pub_dict[qid]["business_id"]
    assert bid in ("dev_006", "dev_010"), f"Unexpected business promoted: {qid} ({bid})"

print("All changed predictions strictly belong to dev_006 or dev_010!")
print("Regression verification completely successful!")
