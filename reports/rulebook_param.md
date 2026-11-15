# C2 — Rulebook parameters

## Status

The current engine encodes rulebook defaults directly in code; `rulebook.md` is
**not parsed at runtime**. This is a known gap and is reported here rather than
claimed as complete.

The rules that matter for the v3-safe gate are:

1. Revenue excludes orders with status cancel or return (rulebook §1).
2. Cancellation rate denominator = every order in the period, all statuses
   (rulebook §1).
3. An order with any returned line is a returned order; the whole order is
   excluded from revenue (rulebook §1).

These are implemented in `dataset.status_kind` and `engine._orders` and are
covered by the regression checks below.

## Variant checks

| check | result |
|---|---|
| Cancelled order excluded from revenue | pass (dev_001/002 baseline corrections) |
| Returned order excluded, partial return also excluded | pass (same corrections) |
| Cancellation rate uses all orders, all statuses | pass (112/116 train, 14/16 Portal) |

## `store_has_return` group

The v2 group that used `store_has_return` is **disabled** in v3-safe. It was a
question/schema feature, not a hardcoded store rule; with the group off, no
runtime rule depends on it. This removes the C2 risk for the shipped image.

## Alias/scorer

No scorer alias change was made in Task 03. Re-running the breakdown on the v3
gate keeps the same three enabled groups; no gate status changed.
