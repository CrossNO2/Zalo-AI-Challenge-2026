# Task 03 summary

**Baseline for this task: v1 / v3-safe, not v2.** Portal v2 was −0.014; its extra
groups are disabled.

## Findings

- v1 vs v2: all 60 v1 answers unchanged; 142 new answers.
- 142 extra: **114 ORDER_COUNT**, **28 REVENUE feature slice**.
- ORDER_COUNT is over-broad: only 17/142 are real order counts; 19 ratio,
  18 revenue, 8 customer, 2 item, 1 trade-in, 77 other.
- CV failure: not scorer tolerance (exact integers); store-level
  `store_has_return` too coarse; **ORDER_COUNT routing** is the main cause.
- New gate rule: Wilson ≥0.60, worst-fold precision ≥0.60, ≥8 stores, n≥15.
- v3-safe groups: PERCENT, PEAK_DAY, CANCEL_COUNT only.
- v3-safe image `242a25411898`; Public 60 answered/940 abstain; content identical
  to v1.
- Two v3-safe Public runs: byte-identical
  `6eef7e9391201ecc27e97aefe83625e80f7766a696ae82a778898275ed477b75`.
- Runtime: per-question logs include route; incremental submission; kill after
  30 s left 104 valid lines; `/data:ro` verified.
- Model role: intent agreement 37.8%, agreement precision 75.7% vs 9.8%
  disagreement; below the 70%/85% bar, no model filter, no QLoRA, 0 accepted
  Qwen answers.
- 8B/14B not attempted (no weights, publication/license verification, 15B
  total limit); 4B retained.
- Rulebook defaults remain statically encoded; `rulebook.md` is not parsed at
  runtime. The `store_has_return` group is disabled, so no shipped rule depends
  on it.
- No Portal submission.

## Deliverables

- `reports/task03_diff.md`
- `reports/compliance_runtime.md`
- `reports/rulebook_param.md`
- `reports/model_role.md`
- `reports/shift_check.md`
- `gate_config_v3_safe.json`
- `SUBMIT_gated_v3_safe_submission.jsonl`
- Image `datamate-gated-v3-safe` (`242a25411898`)
- Two-run hash:
  `6eef7e9391201ecc27e97aefe83625e80f7766a696ae82a778898275ed477b75`
