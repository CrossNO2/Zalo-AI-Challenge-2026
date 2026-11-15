# DAY B REPORT — LIST / DEBT / INVENTORY

**Date:** 2026-11-05
**Decision: no new metrics admitted. Candidate unchanged.**

---

## 1. List Top-N

Evaluated on train list questions with gold answers (12 stores, 31 questions),
comparing ranking variants:

| Variant | Correct | Total | Precision |
|---|---:|---:|---:|
| Current (qty, all statuses) | 4 | 31 | 12.9% |
| Exclude cancel/return | 4 | 31 | 12.9% |
| Revenue ranking | 4 | 31 | 12.9% |
| qty_sold ranking | 4 | 31 | 12.9% |

Exact-list match is dominated by item-name variants and tie ordering, not by
unit conversion. No variant approaches 80%, so per the rule this line is
**stopped**. No list answer is added to the candidate.

---

## 2. Debt / inventory

- The archetype classifier already labels `debt_payment` and `inventory`.
- The normalized model only has `orders` and `lines`; it does **not** carry
  debt amount, paid amount, opening/closing stock, or receipt/issue tables.
- Implementing these metrics would require extending the normalized schema and
  re-verifying on 20-30 questions per metric. That is not possible within the
  remaining safe time, and doing it without verification would violate the
  ≥95% precision rule.
- The guards therefore stay: these domains remain `abstain`.

## 3. Boolean

No train slice with 20-30 boolean questions backed by a normalized field was
found. No boolean metric was added.

---

## 4. Candidate

- `submissions/candidates/DAY_B_CANDIDATE.jsonl`
- Identical to Day A / Day 7: 1,000 rows, 111 answered, `q_b2bbe = 243`.
- SHA-256 `66534762216e5cc4e072643c44a592521d6c58d753659a28af6ea09a5f0d9bae`.
- Expected PA ~0.091.
- No new answers.

---

## 5. Docker sync

- No code change, so the Day A image remains correct.
- Tagged `datamate-dayb-safe:latest` (id `d2858197879a`).
- Full 1,000 public run in container: 579 engine, 0 Qwen, 421 abstain,
  **132 s**.
- Submission SHA-256 `617E5869BBAE8AD464D45E28CD21702235AA8E0B12E51953D44BC0760B794F0F`
  — identical to Day A, so reproducibility is maintained.

---

## 6. Disk

- D: free **21.3 GB**.
- No new large artifacts; old result dirs removed after use.
- `datamate-daya-safe` and `datamate-day7-safe` are intact.

---

## 7. Day C input

- Deterministic engine unchanged; Qwen no-go; List no-go.
- Remaining upside is small; Day C should decide **no QLoRA** and use the time
  for final review unless a new safe metric with verified ≥95% precision appears.
