# Sprint 1 — no admissible family

## Tried

- Tightened ORDER_COUNT question guard in `engine.answer`: excludes customer,
  item, ratio, revenue, trade-in, debt, inventory words.
- Retrained scoring after the guard: ORDER_COUNT stays at 174 answered /
  119 correct = **68.4%** on train (Wilson lower ~0.61).
- Public route count after the guard: **112 ORDER_COUNT** candidates.

## Why not enabled

- v2 already enabled ORDER_COUNT and scored −0.014 overall; the 114 Public
  ORDER_COUNT answers were part of a set with ~32% precision, far below train’s
  75.7%.
- The new guard does not separate true order counts from customer/item/ratio
  questions on Public: 112 still route to ORDER_COUNT, close to the v2 count.
- New gate rule requires worst-fold precision ≥0.60 and ≥8 stores; train passes,
  but Public transfer evidence is the opposite. Not admissible without a Portal
  test, and no safe candidate can be built from it.

## Result

- No new candidate answers.
- Baseline remains **v3.1-safe** (60 Public answers, Portal +0.036).
- No image built for sprint 1; `datamate-gated-v31-safe` remains.

## Files

- `reports/opportunity_map.md`
- `reports/sprint_1.md`
- `reports/portal_log.md`
