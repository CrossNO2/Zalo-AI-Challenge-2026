# DATAMATE V2.0 — PHASE 0: TRAINING DATA & GROUND TRUTH READINESS AUDIT

**Project:** DataMate — Zalo AI Challenge 2026  
**Track:** SLM — Small Language Model (≤15B parameters)  
**Milestone:** V2.0 Discovery & Quality Profiling (Phase 0)  
**Execution Timestamp:** 2026-11-02T22:03:30+07:00  
**Audit Scope:** `train/train/questions.jsonl`, `train/train/answers.jsonl`, `data/ml/*`, `colab_submission_pack/*_chat_sft.jsonl`  

---

## 1. Executive Summary

This audit assesses the completeness, validity, label consistency, leakage risks, and structural readiness of the training data assets available in the repository.

**Key Findings:**
1. **Perfect ID Correspondence:** The official training dataset contains exactly **3,000 questions** and **3,000 ground truth answers**, with 100% bijective correspondence (0 missing, 0 extra, 0 duplicate IDs).
2. **Zero Evaluation Leakage:** Cross-set hash and ID set intersection audits verified that **0 training questions or plans overlap with the 1,000 public test questions**.
3. **Unanswerable Ground Truth Grounding:** Exactly **70 questions (2.33%)** in the training set have `"answer": null` with `"type": "unanswerable"`, providing gold-standard supervision for unanswerable question detection.
4. **StructuredQueryPlan Dataset Availability:** A curated golden set of **516 approved StructuredQueryPlan instances** (`data/ml/golden_dataset_approved.jsonl`) and **411 training instances** (`data/ml/train.jsonl`) exists in the repository, ready for fine-tuning without manual labeling overhead.

---

## 2. Official Training Set Inventory (`train/train/`)

### A. Volume and Identifiers
- **Questions File:** `train/train/questions.jsonl` (504,081 bytes, SHA256: `b258ebd978a6d51b3b0b431b26926f958e56522beeb7da2984fea8333e21cec1`)
- **Answers File:** `train/train/answers.jsonl` (244,269 bytes, SHA256: `91d904b7eafe55e3bb9774d75d27bc3e9be57d07ea505f0134bc295d9884c59a`)
- **Total Record Pairs:** Exactly 3,000 pairs.
- **Unique Question IDs:** 3,000 / 3,000 (100% unique, format `q_[a-f0-9]{12}`).
- **Unique Answer IDs:** 3,000 / 3,000 (100% unique, format `q_[a-f0-9]{12}`).
- **Schema Validation:** Every record is valid JSON lines, UTF-8 encoded without BOM.

### B. Business ID Distribution (30 Businesses)
The 3,000 questions cover 30 businesses (`biz_101` to `biz_130`):
- **40 questions each (7 businesses):** `biz_101`, `biz_107`, `biz_110`, `biz_113`, `biz_114`, `biz_125`, `biz_126`. These correspond to small stores with single flat files (e.g. `ban_hang.csv`, `SoBanHang.xlsx`).
- **118 to 119 questions each (23 businesses):** `biz_102`–`biz_106`, `biz_108`, `biz_109`, `biz_111`, `biz_112`, `biz_115`–`biz_124`, `biz_127`–`biz_130`. These correspond to complex multi-table POS / inventory environments.

### C. Ground Truth Answer Type Distribution

| Output Answer Type | Record Count | Percentage | Description / Example |
|:---|---:|---:|:---|
| `number` | 2,462 | 82.07% | Revenue, order counts, quantities, inventory balances, debt |
| `string` | 233 | 7.77% | Product names, customer names, partner names, dates (`YYYY-MM-DD`) |
| `list` | 193 | 6.43% | Top-N items, lists of order IDs, product rankings |
| `null` (`unanswerable`) | 70 | 2.33% | Questions where required data is absent from schemas |
| `bool` | 23 | 0.77% | Verification questions (e.g. "có phải...", "đã thu hết chưa") |
| `dict` (table / record) | 19 | 0.63% | Multi-column summaries or comparative tables |
| **Total** | **3,000** | **100.00%** | |

---

## 3. Training & Validation Leakage Audit

A comprehensive leakage audit was conducted between all training subsets and the official `public_test/public_test/questions.jsonl` (1,000 questions across 14 stores: `dev_001` to `dev_014`):

| Dataset Evaluated | Total Records | Source Questions | Overlap with `public_test` IDs | Leakage Risk Level |
|:---|---:|:---|:---:|:---|
| `train/train/questions.jsonl` | 3,000 | `biz_101`–`biz_130` | **0** | **ZERO RISK** |
| `data/ml/golden_dataset_approved.jsonl` | 516 | `biz_101`–`biz_130` | **0** | **ZERO RISK** |
| `data/ml/train.jsonl` | 411 | `biz_101`–`biz_130` | **0** | **ZERO RISK** |
| `data/ml/validation.jsonl` | 105 | `biz_101`–`biz_130` | **0** | **ZERO RISK** |
| `colab_submission_pack/train_chat_sft.jsonl` | 366 | `biz_101`–`biz_130` | **0** | **ZERO RISK** |
| `colab_submission_pack/val_chat_sft.jsonl` | 41 | `biz_101`–`biz_130` | **0** | **ZERO RISK** |

**Conclusion:** Strict domain isolation is maintained. Public test stores (`dev_001` to `dev_014`) are completely disjoint from training stores (`biz_101` to `biz_130`).

---

## 4. StructuredQueryPlan Training Readiness

The repository already includes an established query plan framework (`src/validator/tier1_schema.py`, `src/dataset/golden_pipeline.py`) that decomposes Vietnamese business questions into deterministic execution plans:

```json
{
  "schema_version": "v1.0",
  "question_id": "q_a299aa3af73a",
  "business_id": "biz_115",
  "as_of_date": "2025-07-06",
  "target_type": "number",
  "intent": "METRIC_AGGREGATE",
  "metric": "gross_revenue",
  "aggregation": "SUM",
  "time_window": {
    "type": "TODAY",
    "start_date": "2025-07-06",
    "end_date": "2025-07-06"
  },
  "filters": [],
  "ranking": null,
  "detail_attribute": null,
  "unanswerable_context": null
}
```

### Readiness Assessment:
1. **Schema Maturity:** The plan schema supports all major intents: `METRIC_AGGREGATE`, `RANKING_ORDER`, `ENTITY_ATTRIBUTE`, `LIST_EXTRACTION`, and `UNANSWERABLE`.
2. **Gold Labels Available:** 516 fully validated instances are ready for immediate SFT training.
3. **SFT Chat Formatting:** Conversational training formats (compatible with Qwen chat template) are already prepared in `data/ml/train_sft.jsonl` and `colab_submission_pack/train_chat_sft.jsonl`.
4. **Readiness Verdict:** **READY FOR PHASE 1 & BEYOND** (no further manual labeling required).
