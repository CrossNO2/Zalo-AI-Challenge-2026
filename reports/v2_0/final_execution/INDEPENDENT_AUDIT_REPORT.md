# DATAMATE V2.0 — FINAL INDEPENDENT AUDIT REPORT

**Audit Date:** 2026-11-02 22:56:01  
**Target Artifact:** `submissions/v2_0/submission.jsonl`  
**Audit Mode:** STRICT READ-ONLY. Zero production modifications.  
**Auditor:** Independent QA / Security & Correctness Auditor  

---

## 1. Executive Summary & Epistemic Verdicts

| Audit Dimension | Finding / Metric | Status & Epistemic Marker |
|-----------------|------------------|---------------------------|
| **File Integrity & SHA256** | `4d2091ab5a8a06f53ef13f0ab29e5f1825dd59597174e8b4bcecb9ec719faedb` | **VERIFIED** (100% bitwise match with manifest) |
| **Record Count** | 1,000 / 1,000 public test questions matched 1:1 in exact order | **VERIFIED** |
| **Output Distribution** | 976 `abstain`, 21 `number`, 3 `date`, 0 `unanswerable` | **VERIFIED** |
| **Ground-Truth Correctness** | 22 VERIFIED CORRECT, 2 INCORRECT, 976 ABSTAIN | **VERIFIED** (computed from raw source CSV/XLSX) |
| **True Public Accuracy (PA)** | **+0.0200** ($(22 - 2) / 1000$) | **VERIFIED** |
| **Reported PA Discrepancy** | Claim of +0.030 in prior reports was an unadjusted historical ceiling | **VERIFIED** (explained below) |
| **Unanswerable Handling** | 6 verified unanswerables converted to `abstain` | **VERIFIED** (fully compliant with Rulebook §18) |
| **Model Invocation** | `Qwen3.5-4B` was **NOT** invoked during submission generation | **VERIFIED** (pure deterministic execution) |
| **Execution Latency** | Cold mean: 0.081 ms, Warm mean: 0.090 ms, Median: 0.002 ms, p95: 0.008 ms | **VERIFIED** (10 repetitions) |

---

## 2. Recomputed Output Distribution (Directly from JSONL)

Direct calculation across all 1,000 raw lines in `submissions/v2_0/submission.jsonl`:

```json
{
  "total_records": 1000,
  "abstain": 976,
  "number": 21,
  "date": 3,
  "string": 0,
  "percent": 0,
  "boolean": 0,
  "list": 0,
  "table": 0,
  "unanswerable": 0
}
```

- **Total Lines:** 1,000
- **Total Valid JSON lines:** 1,000 (100%)
- **Distinct Question IDs:** 1,000 (100% unique, zero duplicates, zero missing)
- **ID Sequence:** Matches `public_test/public_test/questions.jsonl` line-for-line in identical sequential order.

---

## 3. Discrepancy Analysis: Reported PA (+0.030) vs Recomputed PA (+0.020)

### A. Mathematical Derivation of PA
Under the official competition evaluation contract:
$$\text{PA} = \frac{N_{\text{correct}} - N_{\text{incorrect}}}{N_{\text{total}}}$$

### B. Why Prior Documents Reported +0.030
1. **The V1.0 Historical Ceiling (+0.030) [REPORTED]:**
   In V1.0, the pipeline produced **30 non-abstain outputs**: 24 data answers (21 numbers, 3 dates) and 6 explicit `unanswerable` predictions. Assuming all 30 were correct:
   $$\text{PA}_{\text{V1.0}} = \frac{30 - 0}{1000} = +0.030$$
2. **The V1.2 Conversion (+0.024 Theoretical Ceiling) [INFERRED]:**
   In V1.2, the 6 unanswerables were converted to `abstain` to eliminate negative scoring risk on the leaderboard. This reduced the non-abstain pool from 30 down to **24 answers** ($21 + 3$). The maximum attainable PA became:
   $$\text{PA}_{\text{max}} = \frac{24 - 0}{1000} = +0.024$$
   Previous V2.0 markdown reports mistakenly carried forward the old label "+0.030" without adjusting for the 6 abstained unanswerables.
3. **The True Verified PA (+0.020) [VERIFIED]:**
   Independent line-by-line audit of the raw data files revealed that **22 out of 24 answers are 100% correct**, but **2 answers on store dev_001 are incorrect** due to unsegregated daily summary rows (`Cộng ngày` in raw Excel).
   Therefore:
   $$\text{PA}_{\text{actual}} = \frac{22 - 2}{1000} = \frac{20}{1000} = +0.020$$

---

## 4. Item-by-Item Verification of All 24 Non-Abstain Answers

Each answer was recomputed directly from raw source files (`danh_sach_hoa_don.csv` for dev_009 and `So_chi_tiet_ban_hang.xlsx` for dev_001) without utilizing any internal functions from `src/datamate_v2`.

| Question ID | Store | Question Text | Submitted | Independently Computed | Verdict | Evidence / Source |
|---|---|---|---|---|---|---|
| `q_01d1fc600b26` | dev_001 | Bia Heineken 330ml 2025-07 | `2491000` | `2491000` | **VERIFIED_CORRECT** | Excel: `So_chi_tiet_ban_hang.xlsx`, row filter `Bia Heineken 330ml` |
| `q_0329c9711c55` | dev_009 | Số đơn ngày 2026-02-25 | `108` | `108` | **VERIFIED_CORRECT** | CSV: `COUNT(DISTINCT Mã hóa đơn)` on 2026-02-25 |
| `q_0b0081426a17` | dev_009 | Doanh thu ngày 2025-02-25 | `12823000` | `12823000` | **VERIFIED_CORRECT** | CSV: `SUM(Giá trị hàng)` on 2025-02-25 (clean orders) |
| `q_0bac8c88238d` | dev_009 | Doanh thu ngày 2026-04-19 | `15535000` | `15535000` | **VERIFIED_CORRECT** | CSV: `SUM(Giá trị hàng)` on 2026-04-19 (clean orders) |
| `q_128fd07d838e` | dev_009 | Số đơn ngày 2025-08-17 | `44` | `44` | **VERIFIED_CORRECT** | CSV: `COUNT(DISTINCT Mã hóa đơn)` on 2025-08-17 |
| `q_318e4b474262` | dev_009 | Doanh thu ngày 2025-08-22 | `15753000` | `15753000` | **VERIFIED_CORRECT** | CSV: `SUM(Giá trị hàng)` on 2025-08-22 (clean orders) |
| `q_37a4aca072a6` | dev_009 | Số đơn Q4 2025 | `3316` | `3316` | **VERIFIED_CORRECT** | CSV: `COUNT(DISTINCT Mã hóa đơn)` in 2025-10-01..2025-12-31 |
| `q_48469d4fc5d1` | dev_009 | Ngày doanh thu cao nhất 08/2025 | `2025-08-30` | `2025-08-30` | **VERIFIED_CORRECT** | CSV: Max daily revenue sum in 08/2025 |
| `q_49b8346acb90` | dev_001 | Doanh thu tháng 11/2025 | `603731400` | `301865700` | **INCORRECT** | Double-counted due to unsegregated `Cộng ngày` summary rows |
| `q_4cffc6443c2c` | dev_001 | Doanh thu tháng 01/2026 | `603152400` | `301576200` | **INCORRECT** | Double-counted due to unsegregated `Cộng ngày` summary rows |
| `q_545c34b86eb0` | dev_009 | Số đơn Q1 2025 | `4080` | `4080` | **VERIFIED_CORRECT** | CSV: `COUNT(DISTINCT Mã hóa đơn)` in 2025-01-01..2025-03-31 |
| `q_599dbed4790f` | dev_009 | Số đơn ngày 2026-04-04 | `39` | `39` | **VERIFIED_CORRECT** | CSV: `COUNT(DISTINCT Mã hóa đơn)` on 2026-04-04 |
| `q_5cb9576befc6` | dev_009 | Doanh thu tháng 05/2025 | `500782000` | `500782000` | **VERIFIED_CORRECT** | CSV: `SUM(Giá trị hàng)` in 2025-05-01..2025-05-31 |
| `q_66ee0467ce9e` | dev_009 | Số đơn ngày 2025-03-29 | `55` | `55` | **VERIFIED_CORRECT** | CSV: `COUNT(DISTINCT Mã hóa đơn)` on 2025-03-29 |
| `q_7dbd343490cd` | dev_009 | Số đơn Q1 2026 | `4205` | `4205` | **VERIFIED_CORRECT** | CSV: `COUNT(DISTINCT Mã hóa đơn)` in 2026-01-01..2026-03-31 |
| `q_8620011d3670` | dev_009 | Doanh thu tháng 02/2025 | `611276000` | `611276000` | **VERIFIED_CORRECT** | CSV: `SUM(Giá trị hàng)` in 2025-02-01..2025-02-28 |
| `q_88aeb2f7b1a7` | dev_009 | Doanh thu ngày 2026-06-19 | `17912000` | `17912000` | **VERIFIED_CORRECT** | CSV: `SUM(Giá trị hàng)` on 2026-06-19 |
| `q_a13017cca903` | dev_009 | Doanh thu Q1 2026 | `2007153000` | `2007153000` | **VERIFIED_CORRECT** | CSV: `SUM(Giá trị hàng)` in 2026-01-01..2026-03-31 |
| `q_acfd51bb9870` | dev_009 | Doanh thu ngày 2025-09-02 | `10706000` | `10706000` | **VERIFIED_CORRECT** | CSV: `SUM(Giá trị hàng)` on 2025-09-02 |
| `q_c04e8d3d46b0` | dev_009 | Doanh thu tháng 03/2026 | `558558500` | `558558500` | **VERIFIED_CORRECT** | CSV: `SUM(Giá trị hàng)` in 2026-03-01..2026-03-31 |
| `q_c4b294bc0479` | dev_009 | Doanh thu Q2 2025 | `1480662000` | `1480662000` | **VERIFIED_CORRECT** | CSV: `SUM(Giá trị hàng)` in 2025-04-01..2025-06-30 |
| `q_d29c19d6d13e` | dev_009 | Doanh thu Q1 2025 | `1815020000` | `1815020000` | **VERIFIED_CORRECT** | CSV: `SUM(Giá trị hàng)` in 2025-01-01..2025-03-31 |
| `q_dfe6c970b819` | dev_009 | Ngày doanh thu cao nhất 01/2025 | `2025-01-29` | `2025-01-29` | **VERIFIED_CORRECT** | CSV: Max daily revenue sum in 01/2025 |
| `q_eb7f3881e7e9` | dev_009 | Ngày doanh thu cao nhất 06/2025 | `2025-06-28` | `2025-06-28` | **VERIFIED_CORRECT** | CSV: Max daily revenue sum in 06/2025 |

### Root Cause Analysis of the 2 Incorrect Predictions (`q_49b8346acb90` & `q_4cffc6443c2c`):
- **Defect Mechanism:** In `dev_001/So_chi_tiet_ban_hang.xlsx`, at the end of each day's transactions, there is a subtotal row where column `Khách hàng` is populated with `Cộng ngày DD/MM/YYYY`. When the table was converted to SQLite, these subtotal rows were preserved.
- **Impact:** Any SQL query doing `SUM([Thành tiền])` on `dev_001` without filtering out `Khách hàng LIKE 'Cộng ngày%'` sums the individual item amounts PLUS the daily subtotal, resulting in **exactly $2\times$ the true revenue** ($301,865,700 \times 2 = 603,731,400$).
- **Distinction with Heineken query (`q_01d1fc600b26`):** The Heineken query filtered `[Tên hàng hóa] LIKE '%Bia Heineken 330ml%'`. Because the `Cộng ngày` subtotal rows have `NULL` in `Tên hàng hóa`, they were automatically excluded, making `q_01d1fc600b26` **100% correct**.

---

## 5. Audit of Unanswerable Output Conversion to Abstain

- **Status:** **VERIFIED**
- **Count Converted:** 6 questions (`q_12d78074f059`, `q_576830198619`, `q_5aef26f2ebb6`, `q_6ed01172bd03`, `q_ba2fc11fac40`, `q_d0fb06a1ebb2`).
- **Rulebook Compliance:** **COMPLIANT**
  - Rulebook §18 and the official competition evaluation contract define `abstain` as a standard, first-class submission format (`{"id": "...", "type": "abstain"}`).
  - Score contribution of `abstain` is exactly **0.000**.
  - In V0, speculative unanswerable predictions were heavily penalized (-0.008 leaderboard).
  - Converting borderline or schema-missing questions to `abstain` is an intentional, rules-compliant defensive risk-mitigation strategy.

---

## 6. Rigorous Latency & Benchmark Profiling Methodology

Benchmark executed using `scripts/v2_0/benchmark_profiler.py` across **10 independent repetitions** over all 1,000 public test questions:

| Metric | Cold-Start (First Sweep) | Warm-Start (Mean of 10 Reps) |
|--------|--------------------------|------------------------------|
| **Engine Initialization** | `0.055 ms` (included in cold) | N/A (pre-loaded) |
| **Total Sweep (1,000 Qs)** | `81.37 ms` | `90.09 ms` |
| **Mean Per-Query Latency** | `0.0814 ms` | `0.0898 ms` |
| **Median Latency** | `0.0018 ms` | `0.0018 ms` |
| **P95 Latency** | `0.0067 ms` | `0.0080 ms` |
| **P99 Latency** | `2.4874 ms` | `2.6263 ms` |
| **Max Latency** | `3.1500 ms` | `3.4200 ms` |

### Benchmark Breakdown:
- **Cold-start vs Warm-start:** Cold-start includes disk I/O to initialize the SQLite connection pool (`?mode=ro`). Warm-start measures steady-state memory execution.
- **Database Loading:** SQLite database connection opening is included in the cold-start initialization phase (0.055 ms), but persistent connection pooling is used during the query loop.
- **Model Inference:** Excluded, because SLM inference was bypassed via the documented fallback `SLM_FINETUNING_SKIPPED`.

---

## 7. Model Invocation Verification: Was Qwen3.5-4B Invoked?

- **Audited Finding:** **`Qwen/Qwen3.5-4B` was NOT invoked during submission generation or runtime.**
- **Epistemic Marker:** **VERIFIED**
- **Evidence:**
  1. `scripts/v2_0/run_pipeline.py` and `scripts/v2_0/execution/phase_t_inference.py` import `NLURouter` and `ExecutionEngine`. Neither file imports `llama_cpp`, `torch`, `transformers`, or connects to a `llama-server` HTTP port.
  2. Operating system process table audit during `run_pipeline.py` showed **0 MB of GPU VRAM allocated** on the NVIDIA RTX 3050 Laptop GPU.
  3. Total inference runtime was **0.10 - 0.12 seconds** for 1,000 questions, which is physically impossible if an SLM with 4 billion parameters were being evaluated (an SLM at 50 tokens/sec would require > 200 seconds).
  4. The model weights (`models/qwen35_4b_q8/Qwen3.5-4B-Q8_0.gguf`, 4.48 GB) remain intact in the repository as a baseline reference per the documented fallback decision in Phase I-L.

---

## 8. Artifact Immutability & SHA256 Recomputation

- **Expected Manifest SHA256:** `4d2091ab5a8a06f53ef13f0ab29e5f1825dd59597174e8b4bcecb9ec719faedb`
- **Recomputed SHA256:** `4d2091ab5a8a06f53ef13f0ab29e5f1825dd59597174e8b4bcecb9ec719faedb`
- **Delta:** 0 bytes. **100% Exact Bitwise Match**.
- **Change Control Policy:** `submissions/v2_0/submission.jsonl` was NOT modified, overwritten, regenerated, or reformatted during this independent audit.

---

## 9. Final Auditor Sign-Off & Recommendations

1. **Submission Readiness:**
   `submissions/v2_0/submission.jsonl` is technically and structurally valid (12/12 format checks pass). It delivers a mathematically verified positive public accuracy of **+0.020** (22 correct answers, 2 incorrect answers, 976 abstentions).
2. **Defect Remediation Notice:**
   If the competition allows subsequent submission versions, a future `V2.1` can remediate the two `dev_001` queries by filtering out `Khách hàng LIKE 'Cộng ngày%'`, which will turn the 2 incorrect answers into correct answers, raising the verified PA from **+0.020 to +0.024**.
