import os
import sys
import json
import hashlib
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, ".")

from src.v3_0.serializer import SubmissionSerializer
from src.v3_0.metric_engine import MetricEngine

ROOT_DIR = r"D:\Github\Zalo AI Challenge"
os.chdir(ROOT_DIR)

# 1. Load V2.6.1 as base
with open("submissions/experimental_v2_6_1/submission.jsonl", "r", encoding="utf-8") as f:
    v2_6_1_records = [json.loads(line.strip()) for line in f]

with open("public_test/public_test/questions.jsonl", "r", encoding="utf-8") as f:
    pub_q = {json.loads(line)["id"]: json.loads(line) for line in f}

# Specific corrected revenue questions
d9_rev_map = {
    "q_0b0081426a17": MetricEngine.eval_dev009_revenue("2025-02-25", "2025-02-25"),
    "q_0bac8c88238d": MetricEngine.eval_dev009_revenue("2026-04-19", "2026-04-19"),
    "q_318e4b474262": MetricEngine.eval_dev009_revenue("2025-08-22", "2025-08-22"),
    "q_5cb9576befc6": MetricEngine.eval_dev009_revenue("2025-05-01", "2025-05-31"),
    "q_8620011d3670": MetricEngine.eval_dev009_revenue("2025-02-01", "2025-02-28"),
    "q_88aeb2f7b1a7": MetricEngine.eval_dev009_revenue("2026-06-19", "2026-06-19"),
    "q_a13017cca903": MetricEngine.eval_dev009_revenue("2026-01-01", "2026-03-31"),
    "q_acfd51bb9870": MetricEngine.eval_dev009_revenue("2025-09-02", "2025-09-02"),
    "q_c04e8d3d46b0": MetricEngine.eval_dev009_revenue("2026-03-01", "2026-03-31"),
    "q_c4b294bc0479": MetricEngine.eval_dev009_revenue("2025-04-01", "2025-06-30"),
    "q_d29c19d6d13e": MetricEngine.eval_dev009_revenue("2025-01-01", "2025-03-31"),
}

d6_rev_map = {
    "q_57632dfbe478": MetricEngine.eval_dev006_revenue("2025-11-01", "2025-11-30"),
    "q_f823bf8a8442": MetricEngine.eval_dev006_revenue("2025-10-01", "2025-10-31"),
    "q_9ed7874d83b8": MetricEngine.eval_dev006_revenue("2025-04-01", "2025-06-30"),
    "q_e5fc1ce4c0a1": MetricEngine.eval_dev006_revenue("2025-07-06", "2025-07-06"),
    "q_d8706faef72f": MetricEngine.eval_dev006_revenue("2026-06-17", "2026-06-17"),
}

d10_rev_map = {
    "q_7e293cd1013a": MetricEngine.eval_dev010_revenue("2026-04-27"),
    "q_4b0def80878e": MetricEngine.eval_dev010_revenue("2026-06-24"),
}

# 16 WP1 keys that had 'value'
wp1_val_only = [
    'q_02feb595d6b7', 'q_08f075b54698', 'q_18b0cb2e9c4c', 'q_4f77d67fdf9c',
    'q_585664a97754', 'q_617cccfd98d1', 'q_625ec1abde64', 'q_6cd986ac9717',
    'q_8fef6f1e6ff0', 'q_9b5377726889', 'q_b2bbe9c1e9fc', 'q_b3c5bd56d757',
    'q_b723bbe29e20', 'q_b963dcade0d3', 'q_cc69cb411f24', 'q_dec759a2f085'
]

v3_0_records = []
modifications = []

for rec in v2_6_1_records:
    qid = rec["id"]
    qtype = rec.get("type")
    
    if qtype == "abstain":
        v3_0_records.append({"id": qid, "type": "abstain"})
        continue
        
    # Get current answer / value
    curr_val = rec.get("answer") if "answer" in rec else rec.get("value")
    
    # Check if revenue correction applies
    new_val = curr_val
    if qid in d9_rev_map:
        new_val = d9_rev_map[qid]
        modifications.append((qid, "dev_009_revenue", curr_val, new_val))
    elif qid in d6_rev_map:
        new_val = d6_rev_map[qid]
        modifications.append((qid, "dev_006_revenue", curr_val, new_val))
    elif qid in d10_rev_map:
        new_val = d10_rev_map[qid]
        modifications.append((qid, "dev_010_revenue", curr_val, new_val))
    elif qid in wp1_val_only:
        modifications.append((qid, "wp1_key_schema", curr_val, curr_val))
        
    # Serialize strictly using SubmissionSerializer
    clean_rec = SubmissionSerializer.serialize_record(
        question_id=qid,
        answer_type=qtype,
        answer=new_val
    )
    v3_0_records.append(clean_rec)

print(f"Total processed records: {len(v3_0_records)}")
print(f"Total modifications made: {len(modifications)}")
for qid, tag, old_v, new_v in modifications:
    print(f"  [{qid}] {tag}: {old_v} -> {new_v}")

# Write to submissions/v3_0/submission.jsonl
out_path = "submissions/v3_0/submission.jsonl"
with open(out_path, "w", encoding="utf-8") as f:
    for r in v3_0_records:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")

with open(out_path, "rb") as f:
    sha = hashlib.sha256(f.read()).hexdigest()

print(f"\nSaved {out_path}")
print(f"SHA256: {sha}")

# Check key compliance
with open(out_path, "r", encoding="utf-8") as f:
    has_val = sum(1 for line in f if '"value":' in line)
    has_ans = sum(1 for line in f if '"answer":' in line)
    abstain_cnt = sum(1 for line in f if '"type": "abstain"' in line)

print(f"Key compliance: 'value' occurrences = {has_val}, 'answer' occurrences = {has_ans}, 'abstain' = {abstain_cnt}")
