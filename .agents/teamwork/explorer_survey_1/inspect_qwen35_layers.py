import sys
import inspect
from transformers.models.qwen3_5 import modeling_qwen3_5

print("Qwen3_5 modeling classes:")

def inspect_class(cls_name):
    cls = getattr(modeling_qwen3_5, cls_name, None)
    if cls is None:
        print(f"Class {cls_name} not found")
        return
    print(f"\n=== {cls_name} ===")
    src = inspect.getsource(cls.__init__)
    print("Init source lines containing Linear or proj or conv:")
    for line in src.split("\n"):
        if any(term in line.lower() for term in ["linear", "proj", "conv", "gate", "nn."]):
            print("  ", line.strip())

inspect_class("Qwen3_5Attention")
inspect_class("Qwen3_5GatedDeltaNet")
inspect_class("Qwen3_5MLP")
inspect_class("Qwen3_5DecoderLayer")
