import os
import sys
import hashlib
import json
from pathlib import Path

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

def get_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()

def detect_encoding(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            f.read(10240)
        return "utf-8"
    except UnicodeDecodeError:
        try:
            with open(filepath, "r", encoding="utf-8-sig") as f:
                f.read(10240)
            return "utf-8-sig"
        except UnicodeDecodeError:
            try:
                with open(filepath, "r", encoding="latin-1") as f:
                    f.read(10240)
                return "latin-1"
            except Exception:
                return "binary/unknown"

def scan_repo():
    print(f"Scanning repository: {REPO_ROOT}")
    inventory = []
    
    # We ignore virtualenvs (.venv, .venv_qwen35, .venv-bnb-test), git internal (.git)
    ignore_dirs = {".git", ".venv", ".venv_qwen35", ".venv-bnb-test", "__pycache__"}
    
    for root, dirs, files in os.walk(REPO_ROOT):
        # Filter directories
        dirs[:] = [d for d in dirs if d not in ignore_dirs and not d.startswith(".venv")]
        
        for file in files:
            full_path = Path(root) / file
            rel_path = full_path.relative_to(REPO_ROOT).as_posix()
            
            ext = full_path.suffix.lower()
            size = full_path.stat().st_size
            
            entry = {
                "rel_path": rel_path,
                "abs_path": str(full_path),
                "extension": ext,
                "size_bytes": size,
            }
            
            # Hash data, docs, configs, scripts, submissions
            # If file size is < 300MB, compute SHA256
            if size < 300 * 1024 * 1024:
                entry["sha256"] = get_sha256(full_path)
            else:
                entry["sha256"] = "SKIPPED_TOO_LARGE"
                
            if ext in [".csv", ".tsv", ".json", ".jsonl", ".txt", ".md"]:
                entry["encoding"] = detect_encoding(full_path)
                
            inventory.append(entry)
            
    output_json = REPO_ROOT / "reports" / "v2_0" / "phase_00" / "raw_repo_scan.json"
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(inventory, f, indent=2, ensure_ascii=False)
        
    print(f"Scan complete. Found {len(inventory)} files. Saved to {output_json}")

if __name__ == "__main__":
    scan_repo()
