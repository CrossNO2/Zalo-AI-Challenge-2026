# Task 07 — three candidates

## Candidate table

| candidate | image | Public answered | model-dependent | new family | train held-out PA | file hash |
|---|---|---:|---:|---|---:|---|
| v3.1-safe | `datamate-gated-v31-safe` (`c5e96f3632ef`) | 60 | 0 | none | 0.0502 | `6eef7e93...` |
| v4a (soft veto) | `datamate-gated-v4a` (`74a164c149e9`) | 59 | **59** | none (1 vetoed) | 0.0474 | `de9d83ac...` |
| v4b (veto + ORDER_COUNT agree) | `datamate-gated-v4b` (`9affe4c6cd2b`) | 96 | **96** | 37 ORDER_COUNT | 0.0626 | `1a33a982...` |

## v4a details

- Soft veto on the three v1 groups.
- Train: PA 0.0474 vs v3-safe 0.0502 (delta −0.0028, within −0.005).
- Kept 311 / vetoed 20; veto precision 85.0%, kept 88.1% (veto not clearly
  better, but PA stays inside the registered allowance).
- Public: 59 answers, **1 vetoed** (`q_f274c9241995`: engine PERCENT, model
  REVENUE).
- All 59 answers pass through the model (model-dependent), satisfying the
  “model has a real role” requirement.

## v4b details

- v4a + `ORDER_COUNT|number|agree` with the tightened question guard.
- Train combined estimate: **0.0626** (5 folds: 0.070/0.063/0.061/0.034/0.085).
- Public: 96 answers = 59 base + **37 new ORDER_COUNT-agree**.
- All 96 are model-dependent.
- Risk: Public ORDER_COUNT transfer is unproven; the Portal score decides.

## Registered selection rule (unchanged)

Let S31/S4a/S4b be Portal scores:

1. If S31 ≠ 0.036 ± 0.002 → stop and investigate.
2. Final = v4b if S4b ≥ S4a and S4b ≥ 0.030.
3. Else final = v4a if S4a ≥ 0.026.
4. Else final = v3.1-safe.

No additional variants after these three.

## Image verification

- `datamate-gated-v4a` default ENV `VETO_MODE=soft`; reproduces hash
  `de9d83ac...`.
- `datamate-gated-v4b` default ENV `VETO_MODE=soft`, `ORDER_AGREE=1`; reproduces
  hash `1a33a982...`.
- Both are layered on v31-safe (shared model/base layers, no extra 30 GB copy).

## Logs

Every per-question log now includes `route`, `model_route`, `model_decision`
(`accept`/`veto`/`n.a.`).
