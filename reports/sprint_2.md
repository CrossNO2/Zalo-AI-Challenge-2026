# Sprint 2 — negative checks

No family reached the gate; this sprint records the attempted families and why
they were rejected.

## Top customer (89 Public, potential −89 to positive if fixed)

- Heuristic: top customer by revenue over valid orders, excluding blank customer.
- Train check on 38 simple “khách mua nhiều tiền nhất” questions: **0 correct**.
- Cause: normalized `orders.customer` contains `Khách lẻ` / blank in many stores;
  the real customer names live in a different column/sheet. Fixing this needs a
  customer-identity layer, not a quick gate.
- Not implemented.

## Debt / inventory / profit (60 Public)

- Debt: 116 train, mixed number/table/list; normalized schema has no debt ledger.
- Inventory: 32 train; no stock fields.
- Profit: 17 train; no cost-of-goods fields.
- No implementation possible without schema extension; abstain stays.

## List/Top-N (32 Public)

- Train exact-match precision remains ~12.9% after ranking variants; failures are
  item-name/tie/unit issues, not a simple ordering bug.
- Stopped per earlier rule.

## Growth (72 Public)

- Previous 71.4% train precision; below gate. Not enabled.

## Result

- No new answers, no new image.
- `datamate-gated-v31-safe` remains the candidate; tag
  `datamate-final-candidate` points to it.
- Portal baseline +0.036 unchanged.
