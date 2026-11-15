# DAY A REPORT — QWEN CALIBRATION + DOCKER SYNC

**Date:** 2026-11-05
**Decision: NO-GO for Qwen answers. Candidate and Docker output unchanged.**

---

## 1. Disk management

- D: was at ~0.6 GB free during the second Docker run; prepare hung.
- Cleaned old result dirs, duplicate Qwen HF caches, old test images.
- `docker builder prune -f` reclaimed 1.6 GB.
- D: free after cleanup: **21.3 GB**.
- Only tags were used; no `docker save` tar.

Current images:

| Tag | ID | Role |
|---|---|---|
| `datamate-final:latest` | `d2858197879a` | current best |
| `datamate-daya-safe:latest` | `d2858197879a` | Day A safe archive |
| `datamate-daya2:latest` | `d2858197879a` | build alias |
| `datamate-daya:latest` | `90b7c07e9876` | first Day A build |
| `datamate-day7-safe:latest` | `64411e45b297` | fallback |

---

## 2. Qwen calibration

Setup:

- Train split, engine-abstain questions only.
- 2 sampled generations per question (`temperature=0.7`, `top_p=0.9`).
- SQL executed read-only; both samples must agree on value and type.
- Gold from `train/train/answers.jsonl` (train only, no public/private).

Result at 50/100 completed:

| Threshold | Accepted | Coverage | Precision |
|---|---:|---:|---:|
| agree >= 1 | 4 | 8% | **0%** |
| agree >= 2 | 4 | 8% | **0%** |

The run was stopped at 50/100 because precision was already 0% at every
threshold; extending it could not produce a >=95% threshold.

**Decision:** no Qwen answer is admitted. `ALLOW_QWEN_ACCEPT` defaults to `0`.
Qwen is still called and logged, so its role in the pipeline is real, but its
output is rejected by the calibration gate.

---

## 3. Candidate

- `submissions/candidates/DAY_A_CANDIDATE.jsonl`
- Content identical to Day 7: 1,000 rows, 111 answered, `q_b2bbe = 243`.
- SHA-256 `66534762216e5cc4e072643c44a592521d6c58d753659a28af6ea09a5f0d9bae`.
- No new answers, because no metric reached >=95% precision.
- Conservative expected PA: **0.091**.

---

## 4. Docker sync

New image (code updated with Qwen self-consistency + accept gate):

- `datamate-daya2` / tagged `datamate-daya-safe` and `datamate-final`.
- Full 1,000 public questions with `--gpus all --network none`, `/data:ro`.
- Result: **579 engine, 0 Qwen accepted, 421 abstain**, 560 number + 19 date.
- Runtime: 109-138 s including model load.
- Submission SHA-256: `617E5869BBAE8AD464D45E28CD21702235AA8E0B12E51953D44BC0760B794F0F`
- Same hash as two earlier independent Day 7 runs and Day A run A4 →
  reproducibility confirmed, `|ΔPA| = 0`.

One Day A run (A3/A5) was interrupted by a full disk; after cleanup the rerun
(A4) reproduced the exact hash. The interruption was environmental, not a
pipeline nondeterminism.

---

## 5. Rollback / continue decision

- Qwen path: **stop investing**; calibration is 0% precision.
- Deterministic engine: unchanged, still 88/95 audit.
- Candidate: unchanged.
- Safe fallback `datamate-day7-safe` is intact.
- Day B should focus on List / debt / inventory metrics, not Qwen.
