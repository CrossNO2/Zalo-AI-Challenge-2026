# DAY C REPORT — QWEN REVIEW, GROWTH PARSER, POLISH

**Date:** 2026-11-05
**Decision: growth parser fixed but disabled (71.4% < 95%); candidate unchanged.**

---

## 1. Qwen accepted-answer review

Attempted, but the Day A calibration process was killed before writing its
per-question JSON, so the 4 accepted rows were not persisted. Only the aggregate
is available: **4 accepted, 0 correct** at both `agree>=1` and `agree>=2`.

Because all 4 were wrong, the NO-GO decision stands. The failure cannot be
classified per row without re-running the 50-question calibration; that was not
repeated because the Qwen model cache was removed to free disk and the outcome
would not change the decision.

---

## 2. Growth parser

### Fix implemented

`_growth_bounds()` now supports both clause orders:

- `"tháng 4/2026 so với tháng 4/2025 ..."` — explicit comparison at the end;
- `"so với cùng kỳ tháng trước, từ đầu tháng này ..."` — comparison first;
- month-to-date vs same day span previous month;
- explicit comparison clause is cut at the first comma/verb so the current
  period later in the sentence is not mistaken for the comparison period.

Also added guards so price-change / quantity-window questions no longer fall
through to revenue.

### Measured precision (train growth questions)

| Stage | Correct | Wrong | Abstain | Precision |
|---|---:|---:|---:|---:|
| Before | 21 | 41 | 9 | 29.6% |
| After fix | 35 | 14 | 11 | **71.4%** |

Still below the 95% gate. Therefore:

- `GROWTH_ANSWERS_ENABLED = False` — the parser is kept for future work but
  growth answers are **not** produced.
- No growth answer added to candidate.

Remaining errors are mostly business-data semantics (missing months, status
handling), not parser order.

---

## 3. Additional fix: used-phone regex encoding

Audit dropped to 87/95 because `USED_PHONE_QTY` had a mojibake regex
(`\bcÅ©\b` instead of `\bcũ\b`), returning 0.

Fixed. Audit returns to **88/95**.

---

## 4. Candidate

- `submissions/candidates/DAY_C_CANDIDATE.jsonl`
- Identical to Day B / Day A / Day 7.
- SHA-256 `66534762216e5cc4e072643c44a592521d6c58d753659a28af6ea09a5f0d9bae`.
- 1,000 rows, 111 answered, expected PA ~0.091.
- No new answers.

---

## 5. Docker sync

Image `datamate-dayc` (id `8d870718db2e`) with Day C engine fixes.

- Tagged `datamate-dayc-safe:latest`.
- Full 1,000 public questions:
  - **569 engine, 0 Qwen, 431 abstain**
  - 550 number + 19 date, all types valid
  - runtime 128.7 s with Qwen load; 14.6 s engine-only
- Submission SHA-256:
  `3F036BC243AE14952C8CCACBBF7AB6BC481F5D8FF66B6D037A3C15DCCC1E82B2`
- Second run with `QWEN_MAX_QUESTIONS=0` produced the same hash → reproducible.
  (Qwen accepted 0 answers, so the output is Qwen-independent.)
- One second run with Qwen enabled was slow due torch inductor compilation; this
  is a first-run warmup cost, not output nondeterminism. Final judge run stays
  far below 6 hours.

---

## 6. Polish / checks

- Submission: 1,000 unique ids, no missing/extra, 0 invalid number/date.
- Per-question logs and summary present.
- Runtime code scan: `candidate.py` contains public question ids but is not
  imported by `prepare.py` / `predict_hybrid.py`; runtime uses inferred
  contracts only. `dataset.py` public contracts are used only by the explicit
  public split path, not by Docker `prepare.py`.
- README updated with Qwen gate evidence and known limits.

---

## 7. Disk

- D: **10.6 GB**, C: **38.8 GB**.
- Day D `docker save` (about 30 GB) must go to C:, which has enough room for one
  export. Do not keep old result dirs on D:.

---

## 8. Day D readiness

- Candidate: Day C, expected 0.091.
- Docker: `datamate-dayc-safe` validated, tags intact.
- Fallbacks: `datamate-dayb-safe`, `datamate-daya-safe`, `datamate-day7-safe`.
- No code changes planned for Day D; export and upload only.
