# REJECTED SUBMISSIONS — DO NOT SUBMIT

Two candidate files from 2026-11-04 were archived here because both scored
**0.051** on the Portal, below the verified baseline **0.071**:

| File | Source script | Root cause |
|---|---|---|
| `BASELINE_PORTAL_091_CANDIDATE_REJECTED.jsonl` | `scripts/run_surgical_strike.py` | summed whole tables without applying the question's time window |
| `BASELINE_PORTAL_091_RESCUE_REJECTED.jsonl` | `scripts/rescue_091.py` | read the first sheet (a catalog) of `SoBanHang.xlsx` for dev_011/dev_014, ignored order-level filters, and merged answers without per-question audit |

These files are kept only as a negative record. They are **not** candidates.
The live baseline remains `submissions/BASELINE_PORTAL_071.jsonl`
(sha256 `bd0e3263f314b7b8cab383f1350530d0c060c0fc9bece1851ddd06dbebdea55d`).
