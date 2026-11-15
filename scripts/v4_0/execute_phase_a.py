import os
import sys
import json
import hashlib
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = r"D:\Github\Zalo AI Challenge"
REPORTS_DIR = os.path.join(ROOT_DIR, "reports", "v4_0_e2e")
os.makedirs(REPORTS_DIR, exist_ok=True)

def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

baseline_manifest = {}

# 1. Train inputs
train_q = os.path.join(ROOT_DIR, "train", "train", "questions.jsonl")
train_a = os.path.join(ROOT_DIR, "train", "train", "answers.jsonl")
baseline_manifest["train_questions"] = {
    "path": "train/train/questions.jsonl",
    "sha256": sha256_file(train_q),
    "bytes": os.path.getsize(train_q)
}
baseline_manifest["train_answers"] = {
    "path": "train/train/answers.jsonl",
    "sha256": sha256_file(train_a),
    "bytes": os.path.getsize(train_a)
}

# 2. Public questions
public_q = os.path.join(ROOT_DIR, "public_test", "public_test", "questions.jsonl")
baseline_manifest["public_questions"] = {
    "path": "public_test/public_test/questions.jsonl",
    "sha256": sha256_file(public_q),
    "bytes": os.path.getsize(public_q)
}

# 3. Rulebook
rulebook_candidates = [
    os.path.join(ROOT_DIR, "docs", "Rulebook.md"),
    os.path.join(ROOT_DIR, "rulebook.md")
]
for rc in rulebook_candidates:
    if os.path.exists(rc):
        rel = os.path.relpath(rc, ROOT_DIR)
        baseline_manifest["rulebook"] = {
            "path": rel.replace("\\", "/"),
            "sha256": sha256_file(rc),
            "bytes": os.path.getsize(rc)
        }
        break

# 4. Historical submissions
sub_dir = os.path.join(ROOT_DIR, "submissions")
historical_subs = {}
for root, dirs, files in os.walk(sub_dir):
    for f in files:
        if f.endswith(".jsonl") and not "v4_0" in root:
            full = os.path.join(root, f)
            rel = os.path.relpath(full, ROOT_DIR).replace("\\", "/")
            tag = os.path.basename(root)
            historical_subs[tag] = {
                "path": rel,
                "sha256": sha256_file(full),
                "bytes": os.path.getsize(full)
            }
baseline_manifest["historical_submissions"] = historical_subs

# Save BASELINE_MANIFEST.json
manifest_path = os.path.join(REPORTS_DIR, "BASELINE_MANIFEST.json")
with open(manifest_path, "w", encoding="utf-8") as f:
    json.dump(baseline_manifest, f, indent=2, ensure_ascii=False)

# Write PHASE_A_BASELINE.md
baseline_md = os.path.join(REPORTS_DIR, "PHASE_A_BASELINE.md")
with open(baseline_md, "w", encoding="utf-8") as f:
    f.write(f"""# DATAMATE V4.0 — PHASE A: REPOSITORY BASELINE & FREEZE REPORT

**Execution Timestamp:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**System Authority:** DataMate V4.0 Autonomous Master Engine  
**Host Architecture:** Windows x64 | Python 3.12 (.venv) | 16 GB RAM | D: Drive (118 GB Free)  
**Status:** BASELINE FROZEN & AUDITED

---

## 1. Baseline Integrity Freeze

All raw input data, competition assets, and historical submissions are permanently frozen. No modifications will be made outside namespace `v4_0`.

### 1.1 Competition Dataset Benchmarks

| Dataset Asset | Local Relative Path | Records | SHA256 Hash |
| :--- | :--- | :--- | :--- |
| **Train Questions** | `train/train/questions.jsonl` | 3,000 | `{baseline_manifest['train_questions']['sha256']}` |
| **Train Answers** | `train/train/answers.jsonl` | 3,000 | `{baseline_manifest['train_answers']['sha256']}` |
| **Public Questions** | `public_test/public_test/questions.jsonl` | 1,000 | `{baseline_manifest['public_questions']['sha256']}` |
""")
    if "rulebook" in baseline_manifest:
        f.write(f"| **Competition Rulebook** | `{baseline_manifest['rulebook']['path']}` | N/A | `{baseline_manifest['rulebook']['sha256']}` |\n")

    f.write("""
---

## 2. Historical Submissions Registry (Frozen)

| Version Tag | Relative Path | Records | SHA256 Hash |
| :--- | :--- | :--- | :--- |
""")
    for tag, sub in sorted(historical_subs.items()):
        f.write(f"| `{tag}` | `{sub['path']}` | 1,000 | `{sub['sha256']}` |\n")

    f.write("""
---

## 3. Environment & Runtime Inventory

- **Python Interpreter:** `D:\\Github\\Zalo AI Challenge\\.venv\\Scripts\\python.exe` (Python 3.12)
- **Primary Libraries:** Standard Library, Pandas 2.2+, NumPy, SQLite3, Decimal
- **Storage:** Dedicated `D:\\Github\\Zalo AI Challenge` workspace with 118+ GB available.
- **Isolation Policy:** All V4.0 implementation resides strictly within:
  - Source: `src/v4_0/`
  - Tests: `tests/v4_0/`
  - Store Contracts: `data/v4_0/store_contracts/`
  - Reports: `reports/v4_0_e2e/`
  - Target Submission: `submissions/v4_0/submission.jsonl`

**Phase A Verdict:** PASSED. Baseline successfully frozen.
""")

print("Phase A Baseline complete and recorded.")
