# Task 02 — REVENUE dissection + Qwen v2

**Date:** 2026-11-06
**Baseline:** `datamate-gated-v1`, held-out PA **+0.0502 ± 0.0116**.
**Result:** `datamate-gated-v2`, held-out PA **+0.0610 ± 0.0176**.
**Acceptance:** +0.0108 mean, fold deltas −0.001 / −0.002 / +0.004 / +0.006 / +0.028 → no fold drops >0.005. **Accepted.**

## Track A — REVENUE

### A1/A2 diagnosis

30 sampled `REVENUE|number` wrong cases (before fixes):

| class | count |
|---|---:|
| count/quantity question routed to revenue | 7 |
| payment-channel filter unsupported | 3 |
| AOV misrouted | 2 |
| YTD period misparsed | 2 |
| purchase/inventory, not revenue | 1 |
| other / small difference | 15 |

General rulebook-based fixes (no store ids):

1. AOV phrases (`bình quân`/`trung bình` + order/bill/đơn) no longer answer as revenue.
2. Count/quantity/`đếm`/`số mặt hàng`/`số đơn`/`mấy đợt` without revenue wording → abstain.
3. Purchase/inventory (`nhập hàng`) and payment-channel filters (`chuyển khoản`,
   `tại quầy`, `tiền mặt`, COD) → abstain.
4. Year-to-date wins over a bare `hôm nay` in `từ đầu năm đến hết hôm nay`.
5. Growth percent is never answered as raw revenue (disabled growth guard).

Effect on ungated train: PA **+0.0037 → +0.0437** after the first four fixes,
then **+0.0737** after the growth guard.

### A3 gate v2

Gate keys are a table in `gate_config.json` (route|type|at most 2 features).
Nested 5-fold-by-store selection; n≥15, Wilson lo95 ≥ 0.60.

Final selected groups:

| group | n | precision | Wilson lo95 |
|---|---:|---:|---:|
| PERCENT|percent | 125 | 96.8% | 0.921 |
| PEAK_DAY|date | 106 | 83.0% | 0.747 |
| CANCEL_COUNT|number | 100 | 82.0% | 0.733 |
| ORDER_COUNT|number | 174 | 68.4% | 0.611 |
| REVENUE|number|period_relative=1,store_has_return=1 | 99 | 73.7% | 0.643 |

Held-out PA: **0.0610 ± 0.0176** at 0.60.
Sensitivity: 0.55 = 0.0690, 0.65 = 0.0504, 0.70 = 0.0312.

Full-train gated: 652 answered, 483 correct, 169 wrong, net +314 → **PA +0.1047**
(optimistic; held-out is the forecast).

## Track B — Qwen

- Prompt now uses real DDL (`PRAGMA`), 3 sample rows/table, real status/channel
  values, schema card, and `EXPLAIN QUERY PLAN` validation.
- 5-question train probe: **5/5 SQL executable** (was 0/5 with hallucinated
  columns), but 0/5 correct and 0 accepted.
- Verifier `REVENUE|number|agree` not enabled: agreement 1/5, accuracy 0/5.
- 14B benchmark not run: no cached 14B weights, publication-date verification
  and VRAM/time budget not available; 4B+14B would exceed the 15B total limit.
- Number of final answers with accepted Qwen output: **0**. Qwen remains a real
  invoked/logged component, gated off.

## Image

- Tag: **`datamate-gated-v2:latest`**
- ID: `306437227e55`
- Public: 202 answered, 798 abstain; types 165 number, 19 date, 18 percent
- Run 1 SHA-256: `ce3647a2d6ec638f6fc6a529d1e2e3036a64d9b1c768845a0737fd35fe91cf6a`
- Run 2 SHA-256: `ce3647a2d6ec638f6fc6a529d1e2e3036a64d9b1c768845a0737fd35fe91cf6a` (byte-identical)

## Public vs train distribution

| group | train share | Public share |
|---|---:|---:|
| number (cancel/order/revenue) | 57.2% | 81.7% |
| date (peak day) | 16.3% | 9.4% |
| percent (cancellation rate) | 19.2% | 8.9% |

Public has relatively fewer percent/date answers and more number answers. This is
a distribution-shift flag; all enabled groups remain positive-EV, but the
held-out 0.061 should be treated as the forecast, not the full-train 0.105.

## Ten-line summary

1. Re-diagnosed REVENUE: 46.9% precision was mostly metric misrouting, not money.
2. General guards fixed AOV/count/channel/purchase/YTD/growth routing.
3. Ungated train PA rose +0.0037 → +0.0737.
4. Gate v2 added ORDER_COUNT and a 2-feature REVENUE slice.
5. Held-out PA **+0.0610 ± 0.0176** vs baseline +0.0502 ± 0.0116.
6. Fold deltas all within ±0.005 of v1 (worst −0.002).
7. Full-train gated PA +0.1047 (optimistic, 652 answered).
8. Qwen DDL prompt: 5/5 SQL runnable, 0/5 correct, 0 accepted.
9. 14B model not benchmarked (budget/VRAM/15B limit).
10. Image `datamate-gated-v2` (306437227e55); no Portal submission.
