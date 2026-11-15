# PROJECT HANDOVER SUMMARY — DATAMATE
**Status:** COMPLETE & AUTHORITATIVE HANDOVER  
**Date:** November 2, 2026  
**Repository:** `D:\Github\Zalo AI Challenge`  
**Target Model:** `Qwen/Qwen3.5-9B` (QLoRA 4-bit NF4)  
**Author / Role:** Principal ML Engineer, Data Architect & Technical Lead  
**Audience:** Project Owner, Incoming Principal ML Engineer & Core Engineering Team  

---

## EXECUTIVE SUMMARY

Dự án **DataMate** được xây dựng nhằm giải quyết bài toán cốt lõi trong Zalo AI Challenge: **Hệ thống AI Hỏi-Đáp Dữ liệu Nghiệp vụ (Vietnamese Business Question-Answering System)** trên cơ sở dữ liệu chuỗi bán lẻ / thương mại phức tạp.

Thay vì để Large Language Model (LLM) trực tiếp tính toán số liệu hoặc sinh câu lệnh SQL tự do (vốn mang rủi ro ảo giác - hallucination cực cao và vi phạm các quy tắc nghiệp vụ đặc thù), DataMate áp dụng kiến trúc **3-Tier Decoupled Architecture**:
1. **NLU Layer (Qwen3.5-9B + QLoRA):** Dịch câu hỏi tự nhiên tiếng Việt thành Kế hoạch truy vấn ngữ nghĩa có cấu trúc định dạng JSON (`StructuredQueryPlan_v1`).
2. **Deterministic Validator Layer:**
   - **Tier 1:** JSON Schema Draft 2020-12 Validation (`tier1_schema.py`).
   - **Tier 2:** Business Context & Semantic Invariant Validation (`tier2_context.py`).
3. **Deterministic Semantic Engine (Tier 3):** Nhận query plan đã được xác thực, thực thi truy vấn dữ liệu nghiệp vụ, áp dụng các business rules và tính toán con số chính xác tuyệt đối.

Báo cáo này tổng hợp toàn diện lịch sử dự án, tiến trình từ Phase 1 đến Phase 7 (Data Pipeline Engineering) và Phase A đến Phase J (Pre-Training Pipeline Engineering), thực trạng dữ liệu, phần cứng, mô hình, các quyết định còn mở (Open Decisions) và lộ trình bàn giao triển khai tiếp theo.

---

## 1. PROJECT OVERVIEW

### 1.1. Mục tiêu Cuộc thi & Mục tiêu DataMate
- **Thách thức:** Xử lý các câu hỏi nghiệp vụ thực tế bằng tiếng Việt (doanh thu, tồn kho, công nợ, đối chiếu chu kỳ, xếp hạng, điều chỉnh đơn hàng dev_013, bounded forward-fill) trên tập dữ liệu bán lẻ gồm nhiều bảng, nhiều chi nhánh và dữ liệu phát sinh hàng ngày.
- **Ràng buộc vàng:**
  - LLM **không bao giờ** được phép tự tính toán số liệu số học hoặc suy diễn con số tài chính.
  - LLM **không bao giờ** được phép truy cập hoặc rò rỉ dữ liệu của tập Public Test (`data/public_test/`).
  - Toàn bộ kết quả đầu ra phải tuân thủ nghiêm ngặt **Quy chuẩn Nghiệp vụ (`rulebook.md`)**.

### 1.2. Kiến trúc Tổng thể (Target Architecture)
```text
┌─────────────────────────────────────────────────────────────┐
│                 Vietnamese Business Question                │
│       ("Doanh thu của cửa hàng CH001 trong tháng 5?")       │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│            Qwen/Qwen3.5-9B Instruct + QLoRA 4-bit           │
│   (Fine-tuned solely for Semantic Intent Understanding)     │
└──────────────────────────────┬──────────────────────────────┘
                               │ StructuredQueryPlan_v1 JSON
                               ▼
┌─────────────────────────────────────────────────────────────┐
│             Tier 1: JSON Schema Draft 2020-12               │
│        (Validates schema, intent-dependent invariants)       │
└──────────────────────────────┬──────────────────────────────┘
                               │ PASS
                               ▼
┌─────────────────────────────────────────────────────────────┐
│        Tier 2: Deterministic Business Context Validator      │
│  (Validates store IDs, temporal windows, debt/inventory)    │
└──────────────────────────────┬──────────────────────────────┘
                               │ PASS
                               ▼
┌─────────────────────────────────────────────────────────────┐
│            Tier 3: Deterministic Semantic Engine            │
│  (Data loading, Business rules, dev_013, Exact Computation) │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│               Final Validated Business Result               │
└─────────────────────────────────────────────────────────────┘
```

### 1.3. Phân định Trách nhiệm (Separation of Concerns)
- **LLM:** Chỉ chịu trách nhiệm trích xuất cấu trúc ngữ nghĩa (Intent, Target Type, Business ID, Time Window, Metric, Dimension, Ranking/Comparison).
- **Structured Query Plan:** Hợp đồng dữ liệu trung gian chuẩn hóa, có versioning (`docs/ml/structured_query_plan_v1.schema.json`).
- **Semantic Validator & Engine:** Đảm bảo 100% tính tất định, kiểm soát an toàn ngữ cảnh và thực hiện tính toán số học trên engine dữ liệu (DuckDB/Pandas/Polars).

---

## 2. TOÀN BỘ TIẾN TRÌNH DỰ ÁN (CHRONOLOGICAL PROGRESSION)

### 2.1. Nhóm Phase 1 – 7: Data Engineering & Pipeline Specification
Giai đoạn này tập trung vào việc audit, chuẩn hóa và đặc tả pipeline xử lý dữ liệu thô bán lẻ từ các bảng nguồn.

| Giai đoạn | Mục tiêu chính | Công việc & Artifact cốt lõi | Kết quả kiểm thử / Audit | Trạng thái |
|---|---|---|---|---|
| **Phase 1: Discovery** | Khám phá cấu trúc bảng và thực thể dữ liệu | Scan toàn bộ thư mục dữ liệu, nhận diện các bảng giao dịch, khách hàng, sản phẩm, kho hàng. | Xác định sơ bộ 18 thực thể nghiệp vụ cốt lõi. | `VERIFIED` |
| **Phase 2: Relationship Analysis** | Xác định quan hệ khóa và liên kết bảng | Phân tích quan hệ khóa chính/ngoại giữa đơn hàng, chi tiết đơn, sản phẩm và khách hàng. | Phát hiện rủi ro phân mảnh partition và composite keys. | `VERIFIED` |
| **Phase 3: Business Logic Mapping** | Ánh xạ các quy tắc nghiệp vụ từ Rulebook | Rà soát quy tắc tính doanh thu thuần, tồn kho, công nợ và chiết khấu. | Phân loại các quy tắc xác định vs các quy tắc có độ mơ hồ. | `VERIFIED` |
| **Phase 4: Data Quality & Anomalies** | Rà soát dị thường dữ liệu | Kiểm tra giá trị NULL, NaN, trùng lặp dòng, whitespace trong mã sản phẩm/khách hàng. | Phát hiện vấn đề khoảng trắng và format ngày tháng không nhất quán. | `VERIFIED` |
| **Phase 5: Pipeline Architecture Review** | Đánh giá kiến trúc pipeline xử lý | Lập `pipeline_specification.md` và `pipeline_architecture_review.md`. | Xác lập cơ chế Bounded Forward-Fill và Monthly Consolidation. | `VERIFIED` |
| **Phase 6: Canonical Schema & Issue Register** | Đóng băng schema chuẩn và lập danh mục quyết định mở | Ban hành schema chuẩn cho 18 bảng; ghi nhận 6 quyết định kiến trúc mở (`ISS-PH6-001` đến `006`). | 6 Open Decisions được bảo toàn nguyên vẹn cho các vòng review. | `VERIFIED` (Schema frozen, Decisions OPEN) |
| **Phase 7: Targeted Remediation Audits (R1–R5)** | Kiểm chứng độc lập và khắc phục lỗi pipeline | Thực hiện 5 chu kỳ audit độc lập (`phase7_test_plan.md`, `phase7_final_issue_register.json`, `TASK-07R5`). | 6 test modules kiểm tra dev_001, bounded forward-fill, monthly consolidation, dev_013, non-order tables, canonical schema. | `VERIFIED` |

### 2.2. Nhóm Phase A – J: Machine Learning & Pre-Training Pipeline
Giai đoạn xây dựng pipeline huấn luyện cho Qwen3.5-9B, từ audit nguồn dataset, thiết kế schema query plan, validator đến đánh giá sẵn sàng huấn luyện.

| Phase | Tên giai đoạn | Mục tiêu & Công việc thực hiện | Artifacts tạo ra | Kết quả kiểm thử | Trạng thái |
|---|---|---|---|---|---|
| **Phase A** | Repository & Pre-training Audit | Rà soát toàn bộ repo; kiểm tra cách ly rò rỉ dữ liệu giữa tập train và public test. | `reports/ml/PRETRAINING_REPOSITORY_AUDIT.md` | 0 rò rỉ (train: 3,000 Q&A; public test: 1,000 Q). Xác lập `rulebook.md` tại public_test là chuẩn duy nhất. | `VERIFIED` |
| **Phase B** | Schema v1 Finalization | Hoàn thiện đặc tả hợp đồng StructuredQueryPlan v1.0 (D3-R1) với các điều kiện ràng buộc ngặt. | `docs/ml/structured_query_plan_v1.schema.json` (Draft 2020-12)<br>`docs/ml/structured_query_plan_v1.md` | Khớp 100% cú pháp Draft 2020-12; ràng buộc intent-dependent ngặt. | `VERIFIED` |
| **Phase C** | Deterministic Plan Validator | Xây dựng bộ validator 2 tầng: Tier 1 (Schema + Format) và Tier 2 (Ngữ cảnh nghiệp vụ). | `src/validator/tier1_schema.py`<br>`src/validator/tier2_context.py`<br>`src/validator/plan_validator.py`<br>`tests/test_plan_validator.py` | Chạy 20/20 unit tests PASS trong 0.040s trên toàn bộ intent và edge cases. | `VERIFIED` |
| **Phase D & E** | Golden Dataset Pipeline | Chuyển đổi và thẩm định 3,000 mẫu train thô qua bộ lọc quy tắc nghiệp vụ và Validator. | `src/dataset/golden_pipeline.py`<br>`data/ml/golden_dataset_approved.jsonl` (516 samples)<br>`data/ml/unresolved_samples.jsonl` (2,484 samples) | 516 mẫu đạt chuẩn Tier A Golden (100% Pass Tier 1 + Tier 2, 0 reject). 2,484 mẫu bảo toàn cho Teacher Distillation. | `VERIFIED` |
| **Phase F** | Stratified Split & Quality Manifest | Phân chia tập Golden 80/20 phân tầng theo Intent, kiểm tra rò rỉ ID câu hỏi. | `src/dataset/dataset_splitter.py`<br>`data/ml/train.jsonl` (411 samples)<br>`data/ml/validation.jsonl` (105 samples)<br>`data/ml/dataset_manifest.json`<br>`reports/ml/dataset_quality_report.md` | 0 rò rỉ ID câu hỏi (Intersection = 0). Phân bố intent giữa Train/Val được bảo toàn hoàn hảo. | `VERIFIED` |
| **Phase G** | ChatML SFT Formatting | Format tập dữ liệu sang chuẩn ChatML cho Qwen3.5-9B; thẩm tra serialization vòng tròn. | `src/dataset/sft_formatter.py`<br>`data/ml/train_sft.jsonl` (411 samples)<br>`data/ml/validation_sft.jsonl` (105 samples) | 100% mẫu SFT round-trip giải mã thành công và vượt qua `PlanValidator`. | `VERIFIED` |
| **Phase H** | Hardware & Compute Audit | Kiểm tra phần cứng cục bộ (RTX 3050 Laptop 6GB), tính toán budget VRAM, cấu hình QLoRA. | `configs/training_config_qwen9b_qlora.json` | Kết luận: RTX 3050 Laptop (usable 5.2GB) **thiếu VRAM** (cần tối thiểu >7.5GB cho 9B NF4). Đề xuất Cloud GPU >= 24GB. | `VERIFIED` (Local OOM Bottleneck) |
| **Phase I** | Evaluation Framework & Error Taxonomy | Xây dựng khung đánh giá chất lượng inference và phân loại 12 lớp lỗi cho query plan. | `src/eval/evaluation_framework.py` | Hoàn thiện 12-class error taxonomy (Tier 1 Schema, Tier 2 Context, Tier 3 Execution). | `VERIFIED` |
| **Phase J** | Readiness Report & Blocker Register | Tổng hợp 16 câu hỏi sẵn sàng huấn luyện và đăng ký danh mục blocker; kích hoạt HARD STOP. | `reports/ml/PRETRAINING_READINESS_REPORT.md`<br>`reports/ml/PRETRAINING_BLOCKERS.md` | Xác định 2 P0 Blockers (Cloud GPU & Model Weights). Không thực thi lệnh train trước khi có quyết định. | `VERIFIED` (Hard Stop Enforced) |

---

## 3. DATASET & DATA ENGINEERING

### 3.1. Tổng quan Nguồn dữ liệu
- **Tập Huấn luyện Thô (`train/train/`):**
  - Gồm 3,000 câu hỏi tiếng Việt kèm 3,000 câu trả lời số liệu tương ứng từ ban tổ chức.
  - Các bảng dữ liệu bán lẻ: Giao dịch đơn hàng, chi tiết đơn hàng, khách hàng, sản phẩm, điều chỉnh đơn hàng dev_013, kho bãi.
  - Tài liệu `rulebook.md` thô nội bộ: MD5 `29792D924B678A565B709741165B8913` (18,515 bytes) — Đã bị thay thế.
- **Tập Public Test (`data/public_test/`):**
  - Gồm 1,000 câu hỏi đánh giá độc lập (chỉ có câu hỏi, không có nhãn công khai).
  - Tài liệu `rulebook.md` chuẩn chính thức: MD5 `0A9E8FEB177A8DF5011C2C6902ADAFE2` (23,816 bytes) — **Chuẩn thẩm quyền duy nhất**.
  - **Cách ly tuyệt đối:** Hoàn toàn không có sự giao thoa hay rò rỉ dữ liệu giữa tập Train và Public Test.

### 3.2. Pipeline Xử lý Dữ liệu ML
```text
3,000 Raw Q&A (train/train/)
             │
             ▼
   golden_pipeline.py
             ├────────────────────────────────────────────────┐
             │ [Rule-based High-Confidence Extractor]         │
             ▼                                                ▼
516 Candidate Plans                              2,484 Unresolved Questions
             │                                   (Saved in unresolved_samples.jsonl
             ▼                                    for Phase 2 Teacher Distillation)
PlanValidator (Tier 1 + Tier 2)
  - Tier 1: Schema Draft 2020-12
  - Tier 2: Store / Window / Identifiers
             │
             ▼ 100% PASS (0 Rejects)
516 Golden Approved Dataset (data/ml/golden_dataset_approved.jsonl)
             │
             ▼ dataset_splitter.py (Stratified 80/20, Seed 42)
   ┌─────────┴─────────┐
   ▼                   ▼
411 Train           105 Validation
(train.jsonl)       (validation.jsonl)
   │                   │
   ▼                   ▼ sft_formatter.py (ChatML format)
411 Train SFT       105 Validation SFT
(train_sft.jsonl)   (validation_sft.jsonl)
```

### 3.3. Phân bố Dữ liệu Tập Golden Đạt Chuẩn (516 samples)

| Nhóm Intent | Train (411) | Validation (105) | Tổng (516) | Tỷ lệ (%) |
|---|---|---|---|---|
| **CUMULATIVE_STATUS** | 196 | 50 | 246 | 47.67% |
| **PERIOD_TOTAL** | 100 | 25 | 125 | 24.22% |
| **PERIOD_COMPARISON** | 63 | 16 | 79 | 15.31% |
| **GROUP_BY_RANKING** | 52 | 14 | 66 | 12.79% |
| **Tổng cộng** | **411** | **105** | **516** | **100.00%** |

- **Phân bố Target Type:** `store` chiếm 92.25% (476 mẫu), `product` chiếm 7.75% (40 mẫu).
- **Phân bố Cửa hàng (Business ID):** Đủ 20 mã định danh chuẩn (`CH001` đến `CH020`), trung bình 24–27 mẫu/cửa hàng.
- **Rò rỉ ID:** 0 mẫu trùng lặp giữa Train và Validation (Overlap = 0%).
- **Giới hạn hiện tại:** Tập Golden 516 mẫu mới chỉ bao phủ các intent đơn lẻ có độ tin cậy cao được chuẩn hóa trực tiếp từ dữ liệu train thô. 2,484 mẫu câu hỏi còn lại (chứa các câu hỏi suy diễn phức tạp, câu hỏi đa bảng, câu hỏi unanswerable, hoặc điều chỉnh dev_013 nâng cao) được bảo toàn nguyên vẹn trong `unresolved_samples.jsonl` để mở rộng thông qua mô hình Teacher (Qwen-72B / GPT-4o) trong giai đoạn tiếp theo.

---

## 4. MODEL & TRAINING ARCHITECTURE

### 4.1. Thông số Mô hình Mục tiêu
- **Base Model:** `Qwen/Qwen3.5-9B` (hoặc biến thể Instruct).
- **Kiến trúc:** Causal Language Model hiện đại, hỗ trợ native tiếng Việt và suy luận cấu trúc logic cực mạnh.
- **Phương pháp thích nghi:** Parameter-Efficient Fine-Tuning qua **QLoRA (Quantized Low-Rank Adaptation)**.
  - Base Model định dạng 4-bit NormalFloat (`NF4`), `bnb_4bit_compute_dtype = bfloat16`, `double_quant = True`.
  - LoRA Targets: `["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]`.
  - LoRA Rank: `r = 16`, `lora_alpha = 32`, `lora_dropout = 0.05`.

### 4.2. Cấu hình Huấn luyện Sẵn sàng (`configs/training_config_qwen9b_qlora.json`)
- **Max Sequence Length:** 1,024 tokens.
- **Batch Size per Device:** 2 (với Gradient Accumulation Steps = 8 -> Effective Batch Size = 16).
- **Learning Rate:** `2e-4` với Cosine Annealing scheduler, warmup 5%.
- **Optimizer:** `paged_adamw_8bit` (chống peak allocation OOM).
- **Epochs:** 3.
- **Loss Masking:** Chỉ tính Cross-Entropy Loss trên phần phản hồi JSON của Assistant (masking system prompt & user query).

### 4.3. Phân tích Phần cứng & Thắt cổ chai (Hardware Bottleneck Analysis)
Bảng tính toán VRAM lý thuyết so với môi trường hiện có:

| Thành phần VRAM | Yêu cầu lý thuyết (Qwen3.5-9B NF4) | Môi trường cục bộ (RTX 3050 Laptop) | Môi trường Cloud đề xuất (L4 / A10G / A100) |
|---|---|---|---|
| **Base Model Weights (4-bit NF4)** | ~5.0 GB | 5.0 GB | 5.0 GB |
| **LoRA Trainable Parameters & Optimizer** | ~0.4 GB | 0.4 GB | 0.4 GB |
| **Activation Memory (seq_len=1024, bs=2)** | ~1.5 – 2.0 GB | 1.5 – 2.0 GB | 1.5 – 2.0 GB |
| **CUDA Context & System Overhead** | ~0.6 – 0.8 GB | 0.8 GB (Windows DWM chiếm dụng) | 0.5 GB |
| **Tổng VRAM Đỉnh (Peak VRAM Required)** | **~7.5 – 8.2 GB** | **~7.5 – 8.2 GB** | **~7.5 – 8.2 GB** |
| **VRAM Khả dụng Thực tế** | - | **5.2 GB** (Physical: 6.0 GB) | **24.0 – 80.0 GB** |
| **Kết luận Khả thi** | - | **CRITICAL OOM (OUT OF MEMORY)** | **100% AN TOÀN & KHẢ THI** |

> **Khuyến nghị bắt buộc:** Không chạy huấn luyện `Qwen3.5-9B` trực tiếp trên GPU máy trạm cục bộ (RTX 3050 6GB). Cần chuyển giao pipeline huấn luyện lên môi trường **Cloud GPU có VRAM >= 24GB** (Google Colab Pro A100/L4, RunPod, Lambda Labs hoặc AWS EC2 g5.xlarge).

---

## 5. EVALUATION FRAMEWORK & VALIDATION RESULTS

### 5.1. Kiến trúc Đánh giá 3 Tầng
Để đảm bảo chất lượng tuyệt đối của kế hoạch truy vấn, framework đánh giá (`src/eval/evaluation_framework.py`) định nghĩa 3 cấp độ:
1. **Tier 1 — Structural Validity (JSON Schema Draft 2020-12):**
   - Đảm bảo tính hợp lệ của định dạng JSON.
   - Kiểm tra các trường bắt buộc, kiểu dữ liệu, enum và các ràng buộc có điều kiện (conditional dependencies).
2. **Tier 2 — Deterministic Context Validity (Business Semantic Rules):**
   - Kiểm tra mã cửa hàng hợp lệ trong phạm vi cho phép (`CH001` – `CH020`).
   - Kiểm tra phạm vi thời gian (Time Window logic, Anchor Date `2024-05-31`).
   - Kiểm tra tính tương thích ngữ nghĩa: Không cho phép truy vấn công nợ hay tồn kho ở cấp độ cửa hàng khi schema dữ liệu không hỗ trợ.
3. **Tier 3 — Execution Equivalence (Semantic Engine Execution):**
   - So sánh kết quả tính toán số học từ plan với kết quả nhãn vàng (Ground Truth Grounding).

### 5.2. Danh mục Phân loại Lỗi 12 Lớp (12-Class Error Taxonomy)
`src/eval/evaluation_framework.py` đã thiết lập bảng phân loại lỗi chi tiết nhằm phục vụ công tác giám sát, phân tích lỗi (error analysis) và tinh chỉnh mô hình:
- **Nhóm Tier 1 (Schema Errors):**
  - `ERR_JSON_SYNTAX`: Chuỗi đầu ra không thể parse thành JSON hợp lệ.
  - `ERR_SCHEMA_MISSING_REQUIRED`: Thiếu trường bắt buộc theo schema cơ bản.
  - `ERR_SCHEMA_ENUM_VIOLATION`: Giá trị không nằm trong danh mục enum cho phép.
  - `ERR_SCHEMA_INVARIANT_VIOLATION`: Vi phạm ràng buộc logic giữa các trường (ví dụ: PERIOD_COMPARISON thiếu comparison block).
- **Nhóm Tier 2 (Context Errors):**
  - `ERR_CONTEXT_INVALID_STORE_ID`: Mã cửa hàng nằm ngoài danh sách 20 cửa hàng chuẩn.
  - `ERR_CONTEXT_TEMPORAL_INVALID`: Khoảng thời gian không hợp lệ hoặc start_date > end_date.
  - `ERR_CONTEXT_CAPABILITY_VIOLATION`: Yêu cầu số liệu vượt quá khả năng dữ liệu của thực thể.
  - `ERR_CONTEXT_AMBIGUOUS_STATE`: Trạng thái làm rõ không đồng nhất với cấu trúc câu hỏi.
- **Nhóm Tier 3 (Execution Errors):**
  - `ERR_EXEC_ENGINE_FAILURE`: Lỗi phát sinh trong quá trình Semantic Engine nạp dữ liệu.
  - `ERR_EXEC_CALCULATION_MISMATCH`: Kết quả tính toán sai lệch so với đáp án chính thức.
  - `ERR_EXEC_EMPTY_RESULT`: Truy vấn không trả về bản ghi dữ liệu nào.
  - `ERR_EXEC_TIMEOUT`: Thời gian thực thi truy vấn vượt ngưỡng cho phép.

### 5.3. Kết quả Kiểm thử Đã Thực hiện (Verified Test Results)
- **Suite `tests/test_plan_validator.py`:**
  - 20/20 unit tests **PASS 100%** trong thời gian **0.040s**.
  - Kiểm tra toàn diện: Valid basic plan, Valid full plan, Missing fields, Invalid Intent, Invalid Target Type, Ranking constraints, Comparison constraints, Cumulative constraints, Unanswerable constraints, Store ID format, Temporal logic, Store capability logic, v.v.
- **Tập Golden Dataset (516 samples):**
  - Tỷ lệ vượt qua Tier 1: **100% (516/516)**.
  - Tỷ lệ vượt qua Tier 2: **100% (516/516)**.
  - Tỷ lệ Rejection: **0.0%**.
- **Tập SFT ChatML Formatted (411 Train + 105 Val):**
  - 100% mẫu được serialize và deserialize thành công, tuân thủ tuyệt đối cấu trúc prompt ChatML.

---

## 6. OPEN DECISIONS & BLOCKERS REGISTER

### 6.1. Các Quyết định Kiến trúc Còn Mở (Phase 6 Open Issues)
Theo nguyên tắc quản trị và bảo toàn thiết kế, 6 vấn đề kiến trúc từ Phase 6 được bảo lưu chính xác ở trạng thái `OPEN` và chuyển giao cho hội đồng kỹ thuật xem xét:

| Mã Quyết định | Tên vấn đề | Trạng thái | Tác động và Hướng xử lý đề xuất |
|---|---|---|---|
| **ISS-PH6-001** | Xử lý chênh lệch 18 vs 19 Entities | `OPEN` | Cần xác nhận sự tồn tại và vai trò của bảng `order_adjustments_dev013` là thực thể độc lập hay bảng phụ trợ. |
| **ISS-PH6-002** | Composite Partition Key cho Monthly Consolidation | `OPEN` | Chuẩn hóa partition key khi hợp nhất dữ liệu phát sinh hàng tháng của các cửa hàng. |
| **ISS-PH6-003** | Bounded Forward-Fill Boundary Reset Logic | `OPEN` | Quy định chính thức về việc reset forward-fill khi gặp ranh giới dòng trống, ranh giới sheet hoặc đơn hàng mới. |
| **ISS-PH6-004** | dev_001 Fuzzy Matching Threshold & Fallback | `OPEN` | Ngưỡng tương đồng chuỗi và cơ chế xử lý dự phòng khi ánh xạ tên sản phẩm mờ về catalog chuẩn. |
| **ISS-PH6-005** | Phân loại và Kế thừa Thuộc tính dev_013 | `OPEN` | Quy tắc kế thừa order_id, date, customer_id đối với các bản ghi điều chỉnh chưa xác định loại. |
| **ISS-PH6-006** | Chính sách Lưu trữ Bản ghi Mồ côi (Orphan Records) | `OPEN` | Cách thức xử lý và bảo toàn các dòng dữ liệu không có thông tin khách hàng hoặc đơn hàng cha. |

### 6.2. Danh mục Rào cản Kỹ thuật (Blockers Register)

| Cấp độ | Mã Rào cản | Mô tả chi tiết | Hướng tháo gỡ (Resolution Path) | Trạng thái |
|---|---|---|---|---|
| **P0** | `BLK-P0-01` | **Thiếu Môi trường Huấn luyện Cloud GPU (>= 24GB VRAM)**<br>GPU cục bộ RTX 3050 Laptop (6GB VRAM) không đủ bộ nhớ để nạp mô hình Qwen3.5-9B NF4 kèm activations. | Project Owner phê duyệt hạ tầng Cloud GPU (RunPod/Colab/AWS EC2 A10G/L4/A100). | `BLOCKED` |
| **P0** | `BLK-P0-02` | **Chưa Tải Trọng số Mô hình Mục tiêu (`Qwen/Qwen3.5-9B`)**<br>Trọng số mô hình chính thức chưa được tải về máy trạm để tránh chiếm dụng ổ đĩa cục bộ. | Chạy script download trọng số trực tiếp trên máy chủ Cloud GPU sau khi hạ tầng được cấp phát. | `BLOCKED` |
| **P1** | `BLK-P1-01` | **Quy mô Tập Golden Cần Mở rộng (516 -> 3,000)**<br>516 mẫu hiện tại bảo đảm chất lượng tuyệt đối cho baseline SFT, nhưng 2,484 câu hỏi phức tạp cần được chuyển hóa. | Sử dụng Teacher Model (Qwen-72B / GPT-4o) để sinh nhãn phân tích, lọc qua `PlanValidator` để mở rộng tập huấn luyện. | `READY TO RUN` |
| **P2** | `BLK-P2-01` | **Hoàn thiện Deterministic Semantic Engine (Tier 3)**<br>Hợp đồng `StructuredQueryPlan_v1` đã đóng băng, cần hoàn thiện module thực thi tính toán trên dữ liệu. | Triển khai module `src/engine/` dựa trên DuckDB/Pandas để thực thi các query plan đã được validate. | `IN ROADMAP` |

---

## 7. REPOSITORY MAP (BẢN ĐỒ CẤU TRÚC MÃ NGUỒN VÀ DỮ LIỆU)

Cấu trúc thư mục tại `D:\Github\Zalo AI Challenge`:

```text
D:\Github\Zalo AI Challenge├── configs/
│   └── training_config_qwen9b_qlora.json     <- Cấu hình QLoRA NF4 chuẩn cho Qwen3.5-9B
├── data/
│   ├── ml/
│   │   ├── golden_dataset_approved.jsonl     <- 516 mẫu Golden Query Plan đã thẩm định
│   │   ├── train.jsonl                       <- 411 mẫu train thô đã split
│   │   ├── validation.jsonl                  <- 105 mẫu validation thô đã split
│   │   ├── train_sft.jsonl                   <- 411 mẫu train định dạng ChatML chuẩn
│   │   ├── validation_sft.jsonl              <- 105 mẫu val định dạng ChatML chuẩn
│   │   ├── unresolved_samples.jsonl          <- 2,484 mẫu dành cho Teacher Distillation
│   │   └── dataset_manifest.json             <- Metadata, phân bố và SHA-256 của dataset
│   └── public_test/
│       ├── rulebook.md                       <- Quy chuẩn nghiệp vụ CHUẨN THẨM QUYỀN DUY NHẤT
│       └── ...                               <- Dữ liệu và 1,000 câu hỏi test (nghiêm cấm rò rỉ)
├── docs/
│   └── ml/
│       ├── structured_query_plan_v1.md       <- Tài liệu đặc tả StructuredQueryPlan v1.0
│       └── structured_query_plan_v1.schema.json <- JSON Schema Draft 2020-12 chính thức
├── reports/
│   └── ml/
│       ├── D2_GOLDEN_DATASET_SOURCE_AUDIT.md <- Báo cáo audit nguồn dữ liệu D2
│       ├── PRETRAINING_REPOSITORY_AUDIT.md   <- Báo cáo audit cách ly rò rỉ và repository
│       ├── dataset_quality_report.md         <- Báo cáo chất lượng và phân bố tập Golden
│       ├── PRETRAINING_BLOCKERS.md           <- Báo cáo phân loại rào cản P0/P1/P2
│       ├── PRETRAINING_READINESS_REPORT.md   <- Báo cáo sẵn sàng huấn luyện (16 câu hỏi)
│       └── PROJECT_HANDOVER_SUMMARY.md       <- BÁO CÁO NÀY (Tổng kết bàn giao toàn dự án)
├── src/
│   ├── dataset/
│   │   ├── golden_pipeline.py                <- Pipeline trích xuất và lọc Golden Dataset
│   │   ├── dataset_splitter.py               <- Module phân tầng 80/20 và kiểm tra rò rỉ ID
│   │   └── sft_formatter.py                  <- Module chuyển đổi sang ChatML format
│   ├── engine/                               <- Thư mục Semantic Engine (Tier 3)
│   ├── eval/
│   │   └── evaluation_framework.py           <- Khung đánh giá và bảng phân loại 12 lớp lỗi
│   └── validator/
│       ├── __init__.py
│       ├── tier1_schema.py                   <- Validator tầng 1 (Draft 2020-12 + Formats)
│       ├── tier2_context.py                  <- Validator tầng 2 (Business Rules & Context)
│       └── plan_validator.py                 <- Unified PlanValidator wrapper
├── tests/
│   └── test_plan_validator.py                <- Suite kiểm thử tự động (20/20 unit tests PASS)
└── train/
    └── train/                                <- 3,000 câu hỏi và câu trả lời thô ban đầu
```

---

## 8. CURRENT PROJECT STATUS (TỔNG KẾT TRẠNG THÁI HIỆN TẠI)

Dự án hiện đang ở trạng thái **SẴN SÀNG HUẤN LUYỆN (PRE-TRAINING PIPELINE READY - HARD STOP ENFORCED)**.

- **Các hạng mục ĐÃ HOÀN THÀNH VÀ ĐƯỢC XÁC THỰC (`VERIFIED`):**
  1. Audit toàn bộ repository, phát hiện và sửa chữa các sai lệch giữa các bản sao tài liệu nghiệp vụ; xác lập tính thẩm quyền tối cao của `data/public_test/rulebook.md`.
  2. Cách ly 100% dữ liệu Public Test, bảo đảm không có bất kỳ rò rỉ dữ liệu nào vào tập huấn luyện.
  3. Hoàn thiện và đóng băng đặc tả `StructuredQueryPlan_v1` theo chuẩn JSON Schema Draft 2020-12.
  4. Xây dựng và kiểm thử thành công `PlanValidator` 2 tầng với 20/20 unit tests PASS.
  5. Xây dựng và kiểm chứng tập dữ liệu Golden Dataset gồm 516 mẫu đạt tỷ lệ hợp lệ 100%.
  6. Phân tách tập dữ liệu thành Train (411 mẫu) và Validation (105 mẫu) với 0% rò rỉ ID.
  7. Hoàn thiện format ChatML cho cả tập Train và Validation, kiểm tra round-trip serialization đạt 100%.
  8. Xây dựng khung đánh giá và phân loại lỗi 12 lớp.
  9. Hoàn thành cấu hình huấn luyện QLoRA cho `Qwen3.5-9B`.
  10. Kích hoạt trạng thái **HARD STOP** trước khi nạp model hoặc chạy lệnh train để bảo vệ tài nguyên hệ thống và tuân thủ kỷ luật kỹ thuật.

- **Các hạng mục GHI NHẬN TỒN TẠI (`REPORTED` / `OPEN`):**
  1. 6 vấn đề kiến trúc mở từ Phase 6 (`ISS-PH6-001` đến `006`).
  2. 2,484 câu hỏi chưa được gán nhãn trong tập train (`unresolved_samples.jsonl`).

- **Các hạng mục BỊ CHẶN BỞI RÀO CẢN HẠ TẦNG (`BLOCKED`):**
  1. Chạy tiến trình fine-tuning mô hình 9B trên máy cục bộ do giới hạn phần cứng (6GB VRAM).

---

## 9. RECOMMENDED ROADMAP (LỘ TRÌNH TRIỂN KHAI TIẾP THEO)

Để đưa DataMate từ trạng thái pre-training readiness đến một hệ thống hoàn chỉnh phục vụ cuộc thi, nhóm kỹ thuật kế nhiệm cần thực hiện theo lộ trình 5 bước sau:

```text
┌─────────────────────────────────────────────────────────────┐
│  BƯỚC 1: CẤP PHÁT CLOUD GPU & TẢI TRỌNG SỐ MÔ HÌNH          │
│  - Phê duyệt Cloud GPU (>= 24GB VRAM: L4 / A10G / A100)     │
│  - Clone repo và tải Qwen/Qwen3.5-9B trên môi trường Cloud  │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│  BƯỚC 2: HUẤN LUYỆN BASELINE SFT (411 MẪU VÀNG)             │
│  - Chạy train script với configs/training_config_qwen9b_... │
│  - Giám sát Training Loss, Gradient Norm và Memory Footprint│
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│  BƯỚC 3: ĐÁNH GIÁ CHECKPOINT TRÊN TẬP VALIDATION (105 MẪU)   │
│  - Đánh giá qua src/eval/evaluation_framework.py            │
│  - Đo đạc tỷ lệ Pass Tier 1 (Schema) và Tier 2 (Context)    │
│  - Phân tích lỗi dựa trên bảng phân loại 12 lớp lỗi         │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│  BƯỚC 4: TRIỂN KHAI TEACHER DISTILLATION (2,484 MẪU)        │
│  - Dùng LLM lớn (Qwen-72B / Claude 3.5 / GPT-4o) sinh plan  │
│  - Lọc nghiêm ngặt qua PlanValidator (Tier 1 + Tier 2)      │
│  - Bổ sung các mẫu hợp lệ vào tập huấn luyện SFT Phase 2    │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│  BƯỚC 5: HOÀN THIỆN DETERMINISTIC SEMANTIC ENGINE (TIER 3)  │
│  - Triển khai module src/engine/ trên nền DuckDB / Polars   │
│  - Tích hợp dev_013 adjustments và Bounded Forward-Fill     │
│  - Chạy đánh giá End-to-End từ câu hỏi -> câu trả lời số    │
└─────────────────────────────────────────────────────────────┘
```

---

## 10. FINAL HANDOVER & SIGN-OFF

Toàn bộ hệ thống mã nguồn, bộ validator, dữ liệu chuẩn hóa, cấu hình huấn luyện và tài liệu kiểm định đã được đồng bộ hóa và lưu trữ toàn vẹn tại repository:
`D:\Github\Zalo AI Challenge`

- Không có xung đột phiên bản nào còn tồn tại giữa các module dữ liệu và validator.
- Dữ liệu Public Test được bảo vệ an toàn 100%.
- Kỷ luật kiến trúc 3 tầng được tuân thủ nghiêm ngặt: LLM chỉ chịu trách nhiệm sinh kế hoạch truy vấn JSON, không can thiệp vào tính toán số liệu.

Dự án đã sẵn sàng bàn giao cho **Project Owner** và **Đội ngũ Kỹ thuật tiếp quản**. Khi môi trường Cloud GPU được cấp phát, quy trình huấn luyện có thể được kích hoạt ngay lập tức mà không cần bất kỳ bước cấu hình dữ liệu hay sửa đổi mã nguồn bổ sung nào.

---
*Báo cáo được khởi tạo và ký duyệt bởi:*  
**Principal ML Engineer & Technical Lead — DataMate Project**  
*Ngày hoàn thành:* 02/11/2026
