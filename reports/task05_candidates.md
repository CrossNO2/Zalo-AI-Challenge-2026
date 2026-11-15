# Task 05 — candidates

## v3.1-safe — PASS

Image: `datamate-gated-v31-safe`, ID `c5e96f3632ef`, 30.4 GB.

Changes over v3-safe:

- `rulebook_guard.py` baked and called at runtime; a missing/changed dependency
  row disables the route.
- `đắt khách` PEAK guard: peak-by-orders is not answered by max-revenue peak.
- Incremental submission logging retained.

Public result:

- 60 answered / 940 abstain (23 number, 18 percent, 19 date).
- Content is **identical to v3-safe/v1** (all ids/type/answer equal).
- Two independent runs: byte-identical
  `6eef7e9391201ecc27e97aefe83625e80f7766a696ae82a778898275ed477b75`.
- File: `SUBMIT_v3_1_safe.jsonl`.

## v4a — model veto on base groups

Gate/veto evaluation on train (v1 base groups, 5 folds by store):

| mode | PA held-out | kept | vetoed | keep precision | veto precision |
|---|---:|---:|---:|---:|---:|
| none (v3-safe) | **0.0502** | 331 | 0 | 87.9% | — |
| strict | 0.0378 | 263 | 68 | 85.9% | **95.6%** |
| soft | 0.0474 | 311 | 20 | 88.1% | **85.0%** |

Strict veto removes mostly **correct** answers (95.6% precision), so it is
counterproductive. Soft veto is numerically within the allowed −0.005
(0.0474 ≥ 0.0452) but also removes 85%-precision answers; it is not a useful
filter and would not be a safe merge without Public evidence.

**Runtime blocker:** building/running v4a on this dev machine fails during Qwen
model load — the host has 16 GB RAM with ~3.4 GB free and the container is killed
mid-weights (`unexpected EOF`, no CUDA OOM after freeing GPU). This is a
dev-environment limit, not a code error. No Public v4a submission was produced.

## v4b — v4a + ORDER_COUNT|agree

Not built. Same model-load blocker; additionally the v2 Public leak test showed
ORDER_COUNT agree lets through 51/114 extra answers, so its Public precision is
unproven. No v4b image or submission.

## Decision

- Only **v3.1-safe** is validated for this round.
- v4a is not selected: soft veto has no demonstrated benefit and the runtime
  image cannot be produced reliably here.
- v4b is not selected: blocked and leak-prone.
- Final fallback remains v3.1-safe (Portal-identical to v3-safe).

## Disk

- D free **45.97 GB**, C free **~8.4 GB**.
- v3.1 image 30.4 GB; tar + 10 GB buffer still fits D.
- v4a/v4b candidate images were not added; no extra layers.

## Ten-line summary

1. v3.1-safe adds runtime rulebook fingerprint and `đắt khách` guard.
2. Public v3.1 output is identical to v3-safe: 60 answers.
3. Two v3.1 runs are byte-identical (hash `6eef...`).
4. SUBMIT_v3_1_safe.jsonl is ready.
5. Veto train: strict removes correct answers (95.6% precision), soft is neutral.
6. Soft veto PA 0.0474 vs 0.0502 baseline, within −0.005 but not useful.
7. v4a/v4b runtime image blocked by dev-host RAM/model-load crash.
8. No Public v4a/v4b output; no merge.
9. Final fallback: v3.1-safe; model role remains unproven.
10. No Portal submission from this environment.
