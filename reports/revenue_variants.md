# Revenue variants — diagnosis

## Grid

For 239 wrong `REVENUE|number` train questions, recomputed with:

- cancel: exclude / include
- return: exclude / include / subtract returned lines only
- date boundary: `<= end` / `< end`, start/end ±1 day
- status source: order status
- duplicate lines: raw vs dedup

## Result

| outcome | count |
|---|---:|
| some variant equals gold | **4 / 239 (1.7%)** |
| no variant equals gold | **235 / 239 (98.3%)** |

The 4 matches were questions actually asking for an item count (`mấy mặt hàng`)
and the “variant” match was accidental.

## Interpretation

The definition grid does **not** explain the revenue errors. More than 50% of
wrong revenue cases cannot be fixed by changing cancel/return, discount, VAT,
shipping, amount column or date boundaries.

Manual inspection shows the dominant cause is **metric misrouting**: questions
about item counts, customer counts, ratios, trade-in, purchase value and other
metrics are being answered as store revenue.

## Decision

- Stop chasing revenue formula variants; this is a route-classification problem.
- Do not enable REVENUE (train ungated precision remains 44.9%).
- Next work, if resumed: tighten the router with intent families, not money
  arithmetic.
