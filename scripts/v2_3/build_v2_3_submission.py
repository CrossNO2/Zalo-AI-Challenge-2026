# -*- coding: utf-8 -*-
"""
Build submissions/v2_3/submission.jsonl and verify schema integrity
"""
import sys
import json
import hashlib
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
V2_1_FILE = REPO_ROOT / "submissions" / "v2_1" / "submission.jsonl"
V2_3_FILE = REPO_ROOT / "submissions" / "v2_3" / "submission.jsonl"

NEW_ANSWERS = {
    "q_08f075b54698": 14783,
    "q_8fef6f1e6ff0": 128,
    "q_625ec1abde64": 10056100,
    "q_b3c5bd56d757": 52,
    "q_b963dcade0d3": 56,
    "q_4f77d67fdf9c": 13,
    "q_18b0cb2e9c4c": 428,
    "q_b723bbe29e20": 181,
    "q_585664a97754": 135,
    "q_b2bbe9c1e9fc": 246,
    "q_dec759a2f085": 229,
    "q_9b5377726889": 9935,
    "q_02feb595d6b7": 69,
    "q_617cccfd98d1": 12,
    "q_6cd986ac9717": 20,
    "q_cc69cb411f24": 27,
}

HARD_LOCKED_13 = {
    'q_0f59f61affd1', 'q_15711c61bb0d', 'q_21c1f1a2bf98', 'q_35b891c4eebe',
    'q_55e2e56d2787', 'q_576830198619', 'q_5aef26f2ebb6', 'q_76bdadbeb802',
    'q_9a905959d8ff', 'q_d0fb06a1ebb2', 'q_dce7cb2e38a8', 'q_e2e4e0639619',
    'q_f8715dcf6ad0'
}

# 1. Read V2.1 records
v2_1_records = []
with open(V2_1_FILE, "r", encoding="utf-8") as f:
    for line in f:
        if line.strip():
            v2_1_records.append(json.loads(line))

print(f"Read {len(v2_1_records)} records from V2.1 submission.")
assert len(v2_1_records) == 1000

# 2. Build V2.3 records
v2_3_records = []
changed_ids = []

for rec in v2_1_records:
    qid = rec["id"]
    if qid in NEW_ANSWERS:
        val = NEW_ANSWERS[qid]
        new_rec = {
            "id": qid,
            "type": "number",
            "value": val
        }
        v2_3_records.append(new_rec)
        changed_ids.append(qid)
    else:
        v2_3_records.append(rec)

print(f"Changed {len(changed_ids)} records to substantive answers.")
assert len(changed_ids) == 16
assert len(v2_3_records) == 1000

# 3. Write V2.3 submission
with open(V2_3_FILE, "w", encoding="utf-8") as f:
    for rec in v2_3_records:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

print(f"Successfully wrote {V2_3_FILE}")

# 4. Verify SHA256
sha256 = hashlib.sha256(open(V2_3_FILE, "rb").read()).hexdigest()
print(f"V2.3 SHA256: {sha256}")

# 5. Check distribution
types_cnt = {}
for rec in v2_3_records:
    t = rec["type"]
    types_cnt[t] = types_cnt.get(t, 0) + 1

print("V2.3 Type distribution:", types_cnt)
assert types_cnt.get("abstain") == 960
assert types_cnt.get("number") == 37 # 21 (V2.1) + 16 (new) = 37
assert types_cnt.get("date") == 3   # 3 (V2.1) = 3
assert sum(types_cnt.values()) == 1000

# 6. Verify hard-locked abstains remain abstain
for h_id in HARD_LOCKED_13:
    rec = next(r for r in v2_3_records if r["id"] == h_id)
    assert rec["type"] == "abstain", f"Hard-locked {h_id} was modified!"
print("Verified all 13 hard-locked questions remain abstain.")

# 7. Verify all 24 V2.1 existing answers are strictly preserved
v2_1_answered = {r["id"]: r for r in v2_1_records if r["type"] != "abstain"}
print(f"Checking {len(v2_1_answered)} baseline V2.1 substantive answers...")
for qid, old_rec in v2_1_answered.items():
    new_rec = next(r for r in v2_3_records if r["id"] == qid)
    assert old_rec == new_rec, f"Regression on baseline answer {qid}!"
print("Verified zero regression on all 24 baseline V2.1 answers.")
