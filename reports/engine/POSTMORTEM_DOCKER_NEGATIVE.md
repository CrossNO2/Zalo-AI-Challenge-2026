# POSTMORTEM — Docker submission -0.259

**Date:** 2026-11-06
**Result:** Docker image submission scored **PA = -0.259** (155 correct, 414 wrong, 431 abstain).

---

## 1. What was submitted

- Image: `datamate-dayc-safe` / `datamate-final:latest` (id `8d870718db2e`).
- Real Docker output: `DOCKER_REAL_OUTPUT_DAYC_submission.jsonl`.
- 1,000 rows:
  - **569 answered** (550 number, 19 date)
  - **431 abstain**
- SHA-256: `3f036bc243ae14952c8ccacbbf7ab6bc481f5d8ff66b6d037a3c15dccc1e82b2`.

From PA = (C - I)/1000 = -0.259 and C + I = 569:

- **C = 155**
- **I = 414**
- Precision of the answered rows = **27.2%**

That is the direct cause of the negative score. Abstain is neutral; the loss
comes from answering 414 questions wrongly.

---

## 2. What was built over the project

### Data / schema layer

- Structural archetype classifier:
  `order_header`, `order_detail`, `catalog`, `debt_payment`, `inventory`,
  `delivery`, `ticket_log`, `summary_or_footer`, `unknown`.
- Vietnamese header folding / fuzzy matching, camel-case compact matching.
- Normalized SQLite model: `orders`, `lines`, plus schema cards.
- Automatic inference for unseen stores; manual forensic contracts for the 11
  public dev stores.
- Footer/summary filtering, generated order ids for flat line tables,
  item-code mapping, item-source joins, dedup guards.

### Deterministic engine

Supported metrics:

- revenue, order count, cancellation/return count, cancellation-rate percent;
- peak day, days/orders above threshold;
- item revenue, item quantity, item share, staff revenue;
- trade-in, warranty, used-phone quantity;
- average order value, list/top-N (weak);
- growth parser (implemented, disabled).

### Candidates and real Portal scores

| Artifact | Content | Portal PA |
|---|---|---:|
| `BASELINE_PORTAL_071` | 95 baseline answers | 0.071 |
| `BASELINE_PORTAL_081_CANDIDATE` | 5 forensic corrections | 0.081 |
| `DAY2_CANDIDATE` | +16 cancellation-rate percents | **0.091** |
| Probe of 081 alone | confirmed one correction wrong | 0.079 |

Day 2 candidate was the best real Portal result: **0.091**.
It had only **111 answered rows**, all carefully vetted.

### Item identity

- `canonical_key` keeps tone marks; case/spacing merge allowed, missing-diacritic
  merge forbidden.
- Unit alias prefers `Số lượng quy đổi`.
- q_b2bbe set to the logic value **243**, not the manual 246.
- Item-row dedup was rejected because it broke dev_006 Panadol 950→949.

### Qwen

- Qwen3.5-4B, 4-bit, prompting-only, baked into the image.
- Smoke test on 2 public questions: 2 answers, both unusable.
- Calibration on 50 train abstain questions: 4 agreeing answers, **0 correct**.
- Qwen answers are gated off (`ALLOW_QWEN_ACCEPT=0`); Qwen is called and logged,
  but does not contribute answers.

### Docker

- CUDA 12.8 base, model baked, offline, `/data:ro`, `/result` output.
- Full 1,000-question runs validated for format and reproducibility.
- Multiple safe tags kept: Day 7, Day A, Day B, Day C.

### Other work

- Growth parser fixed from 29.6% to **71.4%** train precision; disabled because
  below the 95% gate.
- List Top-N: 4/31 = **12.9%**; stopped.
- Debt/inventory: archetype exists but normalized schema has no debt/stock
  fields; no safe implementation.
- 2/16 cancellation-rate percent answers on public remain unverified.
- Used-phone encoding bug fixed; final audit **88/95**.

---

## 3. Root cause of -0.259

### 3.1 Candidate ≠ Docker output

The 0.091 candidate was a **curated 111-answer file**:

- 95 baseline answers in 11 forensic public stores;
- 16 cancellation-rate percent answers;
- every added answer had been checked against raw rows or train precision.

The Docker pipeline did **not** reproduce that file. At runtime the engine
answered **569 questions** — 458 more than the vetted candidate. Those extra
answers had no per-metric precision gate.

### 3.2 Audit 88/95 was misread as runtime precision

`audit --infer` 88/95 measures **only the baseline 95 questions**, which are
concentrated in 11 stores with known structure. It says nothing about the other
474 public questions the engine chose to answer at runtime.

The real runtime precision on the 569 answered rows was **27.2%**.

### 3.3 The broad whitelist

`predict_hybrid.py` accepted every supported metric:

`REVENUE, ORDER_COUNT, CANCEL_COUNT, PEAK_DAY, DAYS_ABOVE, ORDERS_ABOVE,
ITEM_REVENUE, ITEM_QTY, AOV, PERCENT, TRADEIN_SUM, WARRANTY_COUNT,
USED_PHONE_QTY`.

Only `PERCENT` (cancellation rate) had a strong train measurement (96.5%).
The rest were trusted because they worked on the forensic 11 stores, which was
not a sufficient sample for unseen stores.

### 3.4 Docker validation checked the wrong things

Before submitting, the Docker output was checked for:

- 1,000 ids,
- valid JSON/types,
- runtime,
- byte-identical reproducibility.

It was **not** checked for answer precision or answered-count discipline,
because public gold is not available. The answered count (569) was a visible
warning sign: it was 5× the vetted candidate's 111, yet it was not treated as a
red flag.

### 3.5 Qwen was not the cause

Qwen accepted 0 answers. The negative score comes entirely from the
deterministic engine over-answering with weak metrics.

---

## 4. What is still useful

- The 0.091 candidate file and its exact 111 answers remain valid artifacts.
- The forensic 11-store analysis and rulebook findings remain correct.
- The Docker packaging, offline execution, logging and reproducibility are
  sound and reusable.
- The failure is a **selection/precision-gating failure**, not a data or
  packaging failure.

---

## 5. Recovery plan to a positive score

1. **Do not use the broad engine whitelist.**
2. Keep only metrics with measured precision ≥95% on a large enough sample:
   - cancellation-rate percent (train 112/116 = 96.5%);
   - any metric that can be re-verified on ≥30 train/public questions.
3. For all other question shapes, **abstain**. A 100-answer set at 80% precision
   yields +0.06; a 569-answer set at 27% yields -0.259.
4. Target answered count in Docker ≈ 80-150, not 500+.
5. Rebuild, run full 1,000, and check:
   - answered count,
   - metric mix,
   - no metric outside the verified whitelist,
   - format/reproducibility.
6. Only submit when the answered composition matches the verified set.

A conservative Docker built this way should return roughly +0.09 (the Day 2
candidate) instead of -0.259.

---

## 6. Direct answer to "what went wrong"

The project spent most effort making the **curated candidate** correct and the
**Docker packaging** valid, but never enforced that the **runtime engine**
answer at the same precision as the curated candidate. The runtime then answered
458 unvetted questions at ~27% precision, which overwhelmed the 155 correct
answers.
