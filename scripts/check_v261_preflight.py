import sys
import json
import os
import hashlib

sys.stdout.reconfigure(encoding="utf-8")

# Check if v2_6_1 exists
p_v2_6_1 = "submissions/v2_6_1/submission.jsonl"
print(f"Does {p_v2_6_1} exist?", os.path.exists(p_v2_6_1))

# Check v2_6 hash
with open("submissions/v2_6/submission.jsonl", "rb") as f:
    h_v2_6 = hashlib.sha256(f.read()).hexdigest()
print("v2_6 SHA256:", h_v2_6)
assert h_v2_6 == "94a4e3bd4735b658094de9721c0033d8af4bd2a8aa2dd787dc89f991b7bad9b6", "v2_6 hash mismatch!"

# Check abstain lines format in v2_6, v2_5, v2_0
for v in ["v2_0", "v2_1", "v2_3", "v2_4", "v2_5", "v2_6"]:
    p = f"submissions/{v}/submission.jsonl"
    with open(p, "r", encoding="utf-8") as f:
        first_line = json.loads(f.readline())
        print(f"{v} first line:", first_line)
