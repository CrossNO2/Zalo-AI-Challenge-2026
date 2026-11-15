import json
from huggingface_hub import hf_hub_download, list_repo_files

candidates = ["Qwen/Qwen3.5-9B", "Qwen/Qwen3.5-4B", "Qwen/Qwen2.5-7B-Instruct"]

for repo_id in candidates:
    print(f"\n--- Checking {repo_id} ---")
    try:
        files = list_repo_files(repo_id)
        print(f"Files count: {len(files)}")
        config_path = hf_hub_download(repo_id=repo_id, filename="config.json")
        with open(config_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        print("Model type:", cfg.get("model_type"))
        print("Architectures:", cfg.get("architectures"))
        print("Hidden size:", cfg.get("hidden_size"))
        print("Num hidden layers:", cfg.get("num_hidden_layers"))
        print("Vocab size:", cfg.get("vocab_size"))
        if "layer_types" in cfg:
            print("Layer types:", cfg.get("layer_types")[:5], "...", len(cfg.get("layer_types")))
        elif "attention_types" in cfg:
            print("Attention types:", cfg.get("attention_types"))
        for k in cfg:
            if "delta" in k.lower() or "linear" in k.lower() or "hybrid" in k.lower() or "gate" in k.lower():
                print(f"  {k}: {cfg[k]}")
    except Exception as e:
        print(f"Error checking {repo_id}: {e}")
