# Task 07 summary

1. Revenue variant grid: only **4/239** wrong cases match any cancel/return/
   discount/date variant; **98.3%** do not. Revenue errors are metric routing,
   not money arithmetic.
2. Stop rule triggered: >50% no-match → do not chase revenue formula.
3. ORDER_COUNT diagnosis: counting is distinct-order and excludes cancel/return;
   the failure is route classification. Public v2: only 17/142 extra are true
   order counts.
4. Tightened ORDER_COUNT guard + model agreement yields 37 new Public answers in
   v4b, train combined held-out **0.0626**.
5. Customer identity: simple revenue-top heuristic is 0/38 on train; real names
   are outside `orders.customer`. Not shipped.
6. date_period: only PEAK_DAY is enabled; no new date sub-family passes.
7. Three candidates built and verified:
   - v3.1-safe: 60 answers, hash `6eef7e93...`
   - v4a soft veto: 59 answers, hash `de9d83ac...`
   - v4b veto + ORDER_COUNT agree: 96 answers, hash `1a33a982...`
8. v4a/v4b are model-dependent on every answer; logs have `model_route` and
   `model_decision`.
9. Disk remains >42 GB free; images share v31 layers.
10. No Portal submission from this environment; registered selection rule applies.

## Deliverables

- `reports/revenue_variants.md`
- `reports/ordercount_variants.md`
- `reports/dateperiod_breakdown.md`
- `reports/customer_identity.md`
- `reports/task07_candidates.md`
- `reports/portal_log.md`
- `SUBMIT_v3_1_safe.jsonl`, `SUBMIT_v4a.jsonl`, `SUBMIT_v4b.jsonl`
- Images `datamate-gated-v31-safe`, `datamate-gated-v4a`, `datamate-gated-v4b`
