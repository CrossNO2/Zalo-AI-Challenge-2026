"""Read-only source paths and writable output paths for the DataMate rebuild."""
import os
from pathlib import Path

SOURCE_ROOT = Path(r"D:\Github\Zalo AI Challenge")
WORK_ROOT = Path(__file__).resolve().parent.parent
_DEFAULT_OUT = WORK_ROOT / "reports" if SOURCE_ROOT.exists() else Path("/tmp/dm_reports")
OUT = Path(os.environ.get("DM_REPORT_DIR", str(_DEFAULT_OUT)))

TRAIN_DIR = SOURCE_ROOT / "train" / "train"
PUBLIC_DIR = SOURCE_ROOT / "public_test" / "public_test"
TRAIN_DATA = TRAIN_DIR / "data"
PUBLIC_DATA = PUBLIC_DIR / "data"
TRAIN_Q = TRAIN_DIR / "questions.jsonl"
TRAIN_A = TRAIN_DIR / "answers.jsonl"
PUBLIC_Q = PUBLIC_DIR / "questions.jsonl"
PUBLIC_A = PUBLIC_DIR / "answers.jsonl"
CALENDAR = PUBLIC_DIR / "calendar.csv"
BASELINE_071 = SOURCE_ROOT / "submissions" / "BASELINE_PORTAL_071.jsonl"
BASELINE_067 = SOURCE_ROOT / "submissions" / "BASELINE_PORTAL_067.jsonl"


def ensure_report_dirs() -> None:
    """Create report output subdirectories lazily when explicitly requested."""
    for _sub in ("profiles", "baseline", "engine", "train_eval"):
        (OUT / _sub).mkdir(parents=True, exist_ok=True)
