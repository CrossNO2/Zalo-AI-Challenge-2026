# Task 06 summary

1. Opportunity map built for 13 question families on 3,000 train / 1,000 Public.
2. Revenue is the largest Public family (281 questions) but train precision is
   44.9%; enabling it is strongly negative.
3. Order_count is the only train-positive family (+6.3 potential) but Public v2
   evidence is ~32% precision; not transferable.
4. Tightened ORDER_COUNT guard leaves 174 train / 112 Public candidates; train
   precision stays 68.4%, no Public separation.
5. No family passes the new gate with transferable evidence.
6. Sprint 1 adds no answers; v3.1-safe remains the candidate.
7. v3.1-safe: image `c5e96f3632ef`, 60 Public answers, two-run hash
   `6eef7e9391201ecc27e97aefe83625e80f7766a696ae82a778898275ed477b75`.
8. Disk D free ≈45.9 GB; image 30.4 GB; tar + 10 GB buffer fits.
9. No new image was built (no admissible family); no Portal submission.
10. Baseline Portal score remains +0.036.

## Deliverables

- `reports/opportunity_map.md`
- `reports/sprint_1.md`
- `reports/portal_log.md`
- `SUBMIT_v3_1_safe.jsonl`

## Stop-condition check

- No two consecutive rejected submissions (no submissions made).
- No Portal rerun noise.
- Runtime < 1 hour; disk > 42 GB.
- v3.1-safe intact.
