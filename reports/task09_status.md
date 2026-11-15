# Task 09 — status report

## What was built

- Image **`datamate-gated-v5`**, ID **`2efa767ea68f`**.
- v5 = v4b base (96 answers) + OracleDSLRouter additions on abstained questions.
- Router gates selected from OOF sweep: PERCENT, ORDER_COUNT, PEAK_DAY,
  CANCEL_COUNT.
- Public result: **128 answered / 872 abstain**
  - 91 number, 19 date, 18 percent.
- v4b answers preserved: **0 changed**.
- New answers vs v4b: **32**; 31 of them are in the old v2 142-extra set.
- v5 answers 68 of the 142 v2-extra questions in total (including the 37
  ORDER_COUNT already in v4b).

## Files

| file | SHA-256 |
|---|---|
| `SUBMIT_v5_tier1.jsonl` | `d658bd2953287794d942162dc833f94b890edc0a5ee30be98e42bcf47bb96eb1` |
| `SUBMIT_v5_tier2.jsonl` | `d658bd2953287794d942162dc833f94b890edc0a5ee30be98e42bcf47bb96eb1` |

Two independent runs per tier are byte-identical.

## Why tier1 == tier2

The threshold sweep found **no additional group** meeting tier2 criteria
(precision ≥0.64, Wilson ≥0.55, ≥4/5 folds >0.50, n≥15, ≥8 stores):

- AOV: precision 0.645, Wilson 0.553, only 3/5 folds >0.50 → fail.
- ITEM_QTY: 3/5 folds >0.50 → fail.
- REVENUE: precision 0.587 <0.64 → fail.
- ITEM_REVENUE: Wilson 0.447 → fail.

So the tier2 config, by the registered rules, is the same four groups. The two
files are therefore identical. This is not a crash; it is the gate result.

## Errors encountered and fixes

1. **Docker daemon 500 / unexpected EOF** during Qwen model load on 16 GB host
   RAM. Fixed by restarting Docker, freeing GPU (CapCut), and using
   `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`.
2. **`exec format error`** on `predict_v5.sh`: Windows BOM + CRLF. Fixed by
   stripping BOM and converting to LF, then rebuilding.
3. **Threshold sweep initially rejected ORDER_COUNT/CANCEL_COUNT** on
   `worst_fold ≥0.60`; Task 09 uses the looser 4/5-folds rule, so both are
   admitted.
4. **Tier2 no extra group**: gate result, not an error.

## Why the earlier "stop"

Task 08B stopped because the old rule required `worst_fold ≥0.60`; ORDER_COUNT
(82.6%) and CANCEL_COUNT (81.2%) had one weak store-fold. Task 09 relaxed this to
“4/5 folds pass”, which admits them. QLoRA itself is still not runnable on 6 GB
VRAM; this router is the CPU-only alternative.

## Safety

- v4b baseline 96 answers preserved exactly.
- Disk D 45.7 GB free.
- No Portal submission.
