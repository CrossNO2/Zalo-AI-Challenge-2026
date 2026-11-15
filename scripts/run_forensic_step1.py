import os
import sys
import json
import hashlib
import pandas as pd
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = r"D:\Github\Zalo AI Challenge"
os.chdir(ROOT_DIR)

print("=== STEP 1: SUBMISSION HASH COMPARISON ===")
sub_dir = "submissions"
sub_list = []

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
            
            # Read lines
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
            
            # Expected PA
            # For V0: 20 unanswerable -> expected PA was -0.008 (actual)
            # For V1: 24 sub + 6 unans
            # For V1.1: 24 sub + 6 unans
            # For V1.2: 24 sub
            # For V2.0: 24 sub
            # For V2.1: 24 sub
            # For V2.3: 40 sub
            # For V2.4: 67 sub
            # For V2.5: 86 sub
            # For V2.6: 116 sub
            # For V2.6.1: 115 sub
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
                "active_predictions": len(lines) - abstain_c,
                "expected_pa_internal": round((len(lines) - abstain_c) / 1000.0, 4) if unans_c == 0 else "N/A"
            })

df_sub = pd.DataFrame(sub_list)
os.makedirs("reports/post_submission_forensic", exist_ok=True)
df_sub.to_csv("reports/post_submission_forensic/SUBMISSION_HASH_COMPARISON.csv", index=False)
print("Saved SUBMISSION_HASH_COMPARISON.csv")
print(df_sub[["submission_name", "sha256", "substantive_count", "abstain_count", "file_mtime"]])
