# Task 08B summary

1. Built 2,960 Oracle QueryDSL labels; 930 oracle-solvable (ceiling +0.31).
2. Trained a lightweight router: TF-IDF + engine-route + schema features +
   logistic regression (no Qwen backward pass).
3. 5-fold store CV: only PERCENT (96.8%, worst fold 83.3%) and PEAK_DAY
   (83.0%, worst fold 69.6%) pass.
4. ORDER_COUNT: 82.6% precision but worst fold 52.6% → fails.
5. CANCEL_COUNT: 81.2% precision but worst fold 50.0% → fails.
6. REVENUE/AOV/ITEM_QTY/ITEM_REVENUE all have one fold at 8–14% → store transfer
   failure; no new group.
7. No v5 group can exceed v4b by +0.01; stop condition triggered.
8. No `datamate-gated-v5`, no `SUBMIT_v5_*` produced.
9. Artifacts: `qwen_pipeline/oracle_router.joblib` (2.1 MB),
   `qwen_pipeline/train_oracle_router.py`, `reports/oracle_router_cv.md`.
10. Baseline remains **v4b** (96 Public answers, Portal +0.046); disk 45.8 GB free.

## Why this route could not break through

The router can reproduce existing correct groups but cannot find a new group
that is both accurate and stable across stores. Every new family has at least
one store-fold near chance, which is the same distribution-shift failure seen
on Public. Enabling it would repeat the v2 mistake.

## Next levers

- More training data per intent / stronger Vietnamese semantic features.
- QLoRA on a larger GPU (24 GB+) to learn period/filter slots.
- Schema-grounded QueryDSL execution for debt/inventory/cost (needs new fields).
