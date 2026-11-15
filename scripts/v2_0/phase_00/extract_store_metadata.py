import sys
import os
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

def analyze_stores(base_dir, prefix):
    results = {}
    data_dir = base_dir / "data"
    for s_dir in sorted(data_dir.iterdir()):
        if not s_dir.is_dir():
            continue
        store_id = s_dir.name
        readme_path = s_dir / "README.md"
        readme_text = ""
        if readme_path.exists():
            with open(readme_path, "r", encoding="utf-8", errors="replace") as f:
                readme_text = f.read()
                
        files = []
        for f in s_dir.iterdir():
            if f.is_file():
                files.append({
                    "name": f.name,
                    "size_bytes": f.stat().st_size,
                    "ext": f.suffix.lower()
                })
                
        # Extract title / business description from README
        first_lines = [l.strip() for l in readme_text.splitlines() if l.strip()][:5]
        desc = " ".join(first_lines) if first_lines else "No README"
        
        results[store_id] = {
            "store_id": store_id,
            "business_description": desc,
            "readme_len": len(readme_text),
            "files_count": len(files),
            "files": files
        }
    return results

pub_stores = analyze_stores(REPO_ROOT / "public_test" / "public_test", "dev")
train_stores = analyze_stores(REPO_ROOT / "train" / "train", "biz")

print(f"Analyzed {len(pub_stores)} public test stores and {len(train_stores)} train stores.")

out_path = REPO_ROOT / "reports" / "v2_0" / "phase_00" / "store_metadata.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump({
        "public_test_stores": pub_stores,
        "train_stores": train_stores
    }, f, indent=2, ensure_ascii=False)

print(f"Saved to {out_path}")
