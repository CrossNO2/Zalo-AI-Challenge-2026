import sys
import json

info = {
    "sys.executable": sys.executable,
    "python_version": sys.version,
}

try:
    import torch
    info["torch_version"] = torch.__version__
    info["cuda_available"] = torch.cuda.is_available()
    if torch.cuda.is_available():
        info["cuda_device_name"] = torch.cuda.get_device_name(0)
        info["cuda_device_count"] = torch.cuda.device_count()
        info["cuda_version"] = torch.version.cuda
        info["total_vram_gb"] = round(torch.cuda.get_device_properties(0).total_memory / (1024**3), 2)
except Exception as e:
    info["torch_error"] = str(e)

for pkg in ["transformers", "peft", "bitsandbytes", "accelerate", "trl", "datasets", "unsloth"]:
    try:
        mod = __import__(pkg)
        info[pkg] = getattr(mod, "__version__", "installed")
    except Exception as e:
        info[pkg] = f"NOT INSTALLED: {str(e)}"

print(json.dumps(info, indent=2))
