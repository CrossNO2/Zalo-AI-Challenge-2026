import json
from huggingface_hub import hf_hub_download

config_path = hf_hub_download(repo_id="Qwen/Qwen3.5-9B", filename="config.json")
with open(config_path, "r", encoding="utf-8") as f:
    cfg = json.load(f)

print("Root config keys:", list(cfg.keys()))
text_cfg = cfg.get("text_config", cfg)
print("\nText config summary:")
for k in ["model_type", "architectures", "hidden_size", "num_hidden_layers", "vocab_size", "intermediate_size", "num_attention_heads", "num_key_value_heads", "layer_types"]:
    print(f"  {k}: {text_cfg.get(k)}")

# Print keys related to deltanet or linear attention
print("\nAll text config keys with 'delta', 'linear', 'layer', 'head', 'proj', 'gate':")
for k, v in text_cfg.items():
    if any(term in k.lower() for term in ["delta", "linear", "layer", "head", "proj", "gate", "ssm", "conv"]):
        print(f"  {k}: {v}")
