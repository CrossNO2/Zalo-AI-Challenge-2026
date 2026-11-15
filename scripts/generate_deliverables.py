import os
import sys
import json
import hashlib
from datetime import datetime
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = r"D:\Github\Zalo AI Challenge"
os.chdir(ROOT_DIR)

print("=== GENERATING DELIVERABLE 2: SUBMISSION_HASH_COMPARISON.csv ===")
sub_dir = "submissions"
sub_list = []

portal_known = {
    "v0": -0.0080,
    "v1": +0.0080,
    "v1_1": "Unknown (Internal +0.030)",
    "v1_2": "Unknown (Internal +0.020)",
    "v2_0": "Unknown (Internal +0.020)",
    "v2_1": "Unknown (Internal +0.024)",
    "v2_3": "Unknown (Internal +0.040)",
    "v2_4": "Unknown (Internal +0.067)",
    "v2_5": "Unknown (Internal +0.086)",
    "v2_6": "Candidate for Portal #4 (0.02600)",
    "experimental_v2_6_1": "Candidate for Portal #4 (0.02600)"
}

for item in sorted(os.listdir(sub_dir)):
    sub_path = os.path.join(sub_dir, item)
    if os.path.isdir(sub_path):
        jsonl_path = os.path.join(sub_path, "submission.jsonl")
        if os.path.exists(jsonl_path):
            with open(jsonl_path, "rb") as f:
                content = f.read()
                h = hashlib.sha256(content).hexdigest()
            mtime = datetime.fromtimestamp(os.path.getmtime(jsonl_path)).strftime("%Y-%m-%d %H:%M:%S")
            size_bytes = len(content)
            
            lines = []
            with open(jsonl_path, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        lines.append(json.loads(line.strip()))
            
            ids = [x.get("id") for x in lines]
            types = pd.Series([x.get("type") for x in lines]).value_counts().to_dict()
            abstain_c = types.get("abstain", 0)
            number_c = types.get("number", 0)
            date_c = types.get("date", 0)
            unans_c = types.get("unanswerable", 0)
            substantive_c = len(lines) - abstain_c - unans_c
            
            # Key checks
            key_val_only = sum(1 for x in lines if x.get("type") != "abstain" and "value" in x and "answer" not in x)
            key_ans_only = sum(1 for x in lines if x.get("type") != "abstain" and "answer" in x and "value" not in x)
            key_both = sum(1 for x in lines if x.get("type") != "abstain" and "answer" in x and "value" in x)

            sub_list.append({
                "submission_name": item,
                "file_path": jsonl_path.replace("\\", "/"),
                "sha256": h,
                "file_size_bytes": size_bytes,
                "file_mtime": mtime,
                "total_records": len(lines),
                "unique_ids": len(set(ids)),
                "abstain_count": abstain_c,
                "number_count": number_c,
                "date_count": date_c,
                "unanswerable_count": unans_c,
                "substantive_count": substantive_c,
                "key_answer_only": key_ans_only,
                "key_value_only": key_val_only,
                "key_both": key_both,
                "expected_pa_internal": round((len(lines) - abstain_c) / 1000.0, 4) if unans_c == 0 else -0.008,
                "portal_score": portal_known.get(item, "N/A")
            })

df_sub = pd.DataFrame(sub_list)
os.makedirs("reports/post_submission_forensic", exist_ok=True)
df_sub.to_csv("reports/post_submission_forensic/SUBMISSION_HASH_COMPARISON.csv", index=False)
print("Saved reports/post_submission_forensic/SUBMISSION_HASH_COMPARISON.csv")
