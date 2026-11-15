from pathlib import Path
import sys

ENGINE_V5_DIR = str(Path(__file__).resolve().parents[1])
if ENGINE_V5_DIR not in sys.path:
    sys.path.insert(0, ENGINE_V5_DIR)
