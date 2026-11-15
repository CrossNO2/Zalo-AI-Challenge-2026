"""Build a review-only candidate from proven baseline corrections.

This script never writes into submissions/. It requires every changed id to
have a rulebook-based reason in CORRECTIONS.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .config import BASELINE_071, OUT, PUBLIC_DIR, SOURCE_ROOT

CORRECTIONS = {
    "q_49b8346acb90": {
        "value": 288326400,
        "reason": "dev_001 11/2025: baseline included cancelled (8,915,300) and returned (4,624,000) lines; rulebook §1 excludes both.",
    },
    "q_4cffc6443c2c": {
        "value": 283530300,
        "reason": "dev_001 01/2026: baseline included cancelled (9,048,300) and returned (8,997,600) lines; rulebook §1 excludes both.",
    },
    "q_01d1fc600b26": {
        "value": 3142000,
        "reason": "dev_001 07/2025 Heineken: baseline missed the double-space spelling variant (798,000) and included cancel/return (147,000).",
    },
    "q_b2bbe9c1e9fc": {
        "value": 269,
        "reason": "dev_002 02/2025 coffee (M): baseline missed the unaccented spelling variant (26 cups) and included cancelled/returned cups.",
    },
    "q_4067c5f50ef7": {
        "value": 470,
        "reason": "dev_012 02/2026 ticket count: baseline counted a footer note row; the sheet has 470 repair tickets.",
    },
}


def load_jsonl(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def main():
    base = load_jsonl(BASELINE_071)
    qids = {q["id"] for q in load_jsonl(PUBLIC_DIR / "questions.jsonl")}
    assert {r["id"] for r in base} == qids, "baseline id set mismatch"

    out = []
    changed = []
    for r in base:
        if r["id"] in CORRECTIONS:
            new = dict(r)
            new["answer"] = CORRECTIONS[r["id"]]["value"]
            changed.append({"id": r["id"], "old": r.get("answer"), "new": new["answer"]})
            out.append(new)
        else:
            out.append(r)

    suffix = "081" if len(changed) == 5 else f"0{71 + 2 * len(changed)}"
    out_path = OUT / "candidates" / f"BASELINE_PORTAL_{suffix}_CANDIDATE.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        for r in out:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    manifest = {
        "source": str(BASELINE_071),
        "source_sha256": hashlib.sha256(open(BASELINE_071, "rb").read()).hexdigest(),
        "candidate": str(out_path),
        "candidate_sha256": hashlib.sha256(open(out_path, "rb").read()).hexdigest(),
        "n_rows": len(out),
        "n_changed": len(changed),
        "changes": [{**c, "reason": CORRECTIONS[c["id"]]["reason"]} for c in changed],
        "status": "REVIEW_ONLY_NOT_SUBMITTED",
    }
    (OUT / "candidates" / f"BASELINE_PORTAL_{suffix}_MANIFEST.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
