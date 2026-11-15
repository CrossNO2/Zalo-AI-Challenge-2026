import inspect
import transformers

print("Transformers version:", transformers.__version__)

# Check if Qwen3_5 models exist in transformers
found = []
for attr in dir(transformers):
    if "qwen" in attr.lower():
        found.append(attr)

print(f"Qwen classes in transformers ({len(found)}):")
for name in sorted(found):
    if "3_5" in name or "35" in name:
        print("  ", name)

# Let's inspect Qwen3_5 text model or conditional generation
try:
    from transformers.models.qwen3_5 import modeling_qwen3_5
    print("\nFound modeling_qwen3_5 module!")
    for name, cls in inspect.getmembers(modeling_qwen3_5, inspect.isclass):
        if "attention" in name.lower() or "deltanet" in name.lower() or "layer" in name.lower():
            print("  Class:", name)
except Exception as e:
    print("\nDirect import modeling_qwen3_5 error:", e)

try:
    from transformers.models.qwen3_5_text import modeling_qwen3_5_text
    print("\nFound modeling_qwen3_5_text module!")
    for name, cls in inspect.getmembers(modeling_qwen3_5_text, inspect.isclass):
        if "attention" in name.lower() or "deltanet" in name.lower() or "layer" in name.lower() or "mlp" in name.lower():
            print("  Class:", name)
except Exception as e:
    print("\nDirect import modeling_qwen3_5_text error:", e)
