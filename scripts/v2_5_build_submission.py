import sys
import json
import hashlib
from pathlib import Path
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

def get_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

# Load V2.4 submission
v24_lines = []
with open("submissions/v2_4/submission.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        v24_lines.append(json.loads(line.strip()))

print(f"Loaded {len(v24_lines)} lines from V2.4 submission.")

# Load WP3 promoted answers
df_val = pd.read_csv("reports/v2_5/INDEPENDENT_VALIDATION.csv")
promoted = {}
for idx, r in df_val.iterrows():
    qid = r['question_id']
    ans = r['verified_answer']
    q_type = "date" if "-" in str(ans) else "number"
    ans_val = str(ans) if q_type == "date" else (int(ans) if float(ans).is_integer() else float(ans))
    promoted[qid] = {
        "id": qid,
        "type": q_type,
        "answer": ans_val
    }

print(f"Loaded {len(promoted)} promoted answers from WP3.")

# Check for collision with V2.4 substantive answers
v24_substantive = {x["id"]: x for x in v24_lines if x.get("type") != "abstain"}
print(f"V2.4 has {len(v24_substantive)} substantive answers.")

for qid in promoted:
    if qid in v24_substantive:
        print(f"ERROR: Collision on {qid} with V2.4 substantive answer!")
        sys.exit(1)

# Build V2.5 submission
v25_lines = []
promoted_count = 0
preserved_count = 0
retained_abstain_count = 0

for item in v24_lines:
    qid = item["id"]
    if qid in promoted:
        v25_lines.append(promoted[qid])
        promoted_count += 1
    else:
        v25_lines.append(item)
        if item.get("type") != "abstain":
            preserved_count += 1
        else:
            retained_abstain_count += 1

out_dir = Path("submissions/v2_5")
out_dir.mkdir(parents=True, exist_ok=True)
out_file = out_dir / "submission.jsonl"

with open(out_file, "w", encoding="utf-8") as f:
    for line in v25_lines:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")

print(f"\nWrote {len(v25_lines)} lines to {out_file}.")
print(f"Preserved baseline substantive: {preserved_count}")
print(f"Newly promoted WP3 answers: {promoted_count}")
print(f"Total substantive in V2.5: {preserved_count + promoted_count}")
print(f"Retained abstains: {retained_abstain_count}")

v25_sha = get_sha256(out_file)
print(f"V2.5 SHA256: {v25_sha}")

# Manifest
manifest = {
    "version": "v2.5",
    "work_package": "WP3 - Retail Summary-Row Controlled Integration",
    "target_stores": ["dev_007", "dev_008"],
    "created_at": "2026-11-03T00:36:00+07:00",
    "total_questions": len(v25_lines),
    "baseline_version": "v2.4",
    "baseline_sha256": "56284d49c6101fdd4ad1a94cc050a1b7228b18baf3e68198a1457ef7f0088c6d",
    "v2_5_sha256": v25_sha,
    "metrics": {
        "total_substantive": preserved_count + promoted_count,
        "preserved_from_v2_4": preserved_count,
        "newly_promoted_wp3": promoted_count,
        "total_abstain": retained_abstain_count,
        "expected_pa": round((preserved_count + promoted_count) / 1000.0, 4)
    },
    "type_distribution": {
        "abstain": retained_abstain_count,
        "number": sum(1 for x in v25_lines if x.get("type") == "number"),
        "date": sum(1 for x in v25_lines if x.get("type") == "date")
    }
}

with open(out_dir / "manifest.json", "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)

print("Wrote manifest.json successfully.")

