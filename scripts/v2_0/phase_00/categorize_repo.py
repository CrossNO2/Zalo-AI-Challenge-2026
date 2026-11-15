import json
from pathlib import Path

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
scan_path = REPO_ROOT / "reports" / "v2_0" / "phase_00" / "raw_repo_scan.json"

with open(scan_path, "r", encoding="utf-8") as f:
    files = json.load(f)

categories = {
    "zip_archives": [],
    "sqlite_databases": [],
    "raw_csv_public_test": [],
    "raw_excel_public_test": [],
    "raw_csv_train": [],
    "raw_excel_train": [],
    "data_dir": [],
    "colab_pack": [],
    "submissions": [],
    "questions_and_labels": [],
    "rulebook_and_docs": [],
    "configs": [],
    "models": [],
    "reports": [],
    "scripts": [],
    "src": [],
    "other": []
}

for item in files:
    rp = item["rel_path"]
    ext = item["extension"]
    
    if ext == ".zip":
        categories["zip_archives"].append(item)
    elif ext in [".db", ".sqlite", ".sqlite3"]:
        categories["sqlite_databases"].append(item)
    elif "public_test" in rp and ext == ".csv":
        categories["raw_csv_public_test"].append(item)
    elif "public_test" in rp and ext in [".xlsx", ".xls"]:
        categories["raw_excel_public_test"].append(item)
    elif "train" in rp and ext == ".csv":
        categories["raw_csv_train"].append(item)
    elif "train" in rp and ext in [".xlsx", ".xls"]:
        categories["raw_excel_train"].append(item)
    elif rp.startswith("submissions/"):
        categories["submissions"].append(item)
    elif "test.json" in rp or "train.json" in rp or "train_answers" in rp or "question" in rp or "label" in rp or "ground_truth" in rp:
        categories["questions_and_labels"].append(item)
    elif ext in [".md", ".docx", ".pdf"] and ("rule" in rp.lower() or "doc" in rp.lower() or "readme" in rp.lower() or "zalo" in rp.lower()):
        categories["rulebook_and_docs"].append(item)
    elif rp.startswith("colab_submission_pack/"):
        categories["colab_pack"].append(item)
    elif rp.startswith("data/"):
        categories["data_dir"].append(item)
    elif rp.startswith("configs/"):
        categories["configs"].append(item)
    elif rp.startswith("reports/"):
        categories["reports"].append(item)
    elif rp.startswith("scripts/"):
        categories["scripts"].append(item)
    elif rp.startswith("src/"):
        categories["src"].append(item)
    else:
        categories["other"].append(item)

print("Categorization summary:")
for k, v in categories.items():
    print(f"  {k}: {len(v)} files")

with open(REPO_ROOT / "reports" / "v2_0" / "phase_00" / "repo_categories.json", "w", encoding="utf-8") as f:
    json.dump(categories, f, indent=2, ensure_ascii=False)
