import os
import sys
import platform
import shutil
import subprocess
import json
import psutil
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")

info = {
    "timestamp": datetime.now().isoformat(),
    "os": platform.platform(),
    "python_version": sys.version,
    "python_executable": sys.executable,
    "cpu_count": psutil.cpu_count(logical=True),
    "ram_total_gb": round(psutil.virtual_memory().total / (1024**3), 2),
    "ram_available_gb": round(psutil.virtual_memory().available / (1024**3), 2),
}

total, used, free = shutil.disk_usage("D:")
info["disk_d_total_gb"] = round(total / (1024**3), 2)
info["disk_d_free_gb"] = round(free / (1024**3), 2)

try:
    smi = subprocess.check_output("nvidia-smi --query-gpu=name,memory.total,memory.free --format=csv,noheader", shell=True).decode()
    info["gpu_info"] = smi.strip()
except Exception as e:
    info["gpu_info"] = str(e)

md_content = f"""# DATAMATE V3.0 — ENVIRONMENT & BASELINE REPORT

**Generated:** {info['timestamp']}  
**OS:** {info['os']}  
**Python Executable:** `{info['python_executable']}`  
**Python Version:** {info['python_version']}  
**CPU Cores:** {info['cpu_count']}  
**System RAM:** {info['ram_available_gb']} GB available / {info['ram_total_gb']} GB total  
**Disk (D:):** {info['disk_d_free_gb']} GB free / {info['disk_d_total_gb']} GB total  
**GPU Info:** {info['gpu_info']}  

---

## Verified Base Environments
- Primary Environment: `D:\\Github\\Zalo AI Challenge\\.venv`
- Model Environment: `D:\\Github\\Zalo AI Challenge\\.venv_qwen35`
- Primary Execution Mode: Deterministic Parameterized Query Execution & Business Metric Engine.
"""

with open("reports/v3_0/ENVIRONMENT_REPORT.md", "w", encoding="utf-8") as f:
    f.write(md_content)

print("Saved reports/v3_0/ENVIRONMENT_REPORT.md")
