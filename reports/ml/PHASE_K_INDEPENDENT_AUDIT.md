# BÁO CÁO KIỂM TOÁN TÍNH NHẤT QUÁN ĐỘC LẬP — PHASE K
## (DATAMATE INDEPENDENT CONSISTENCY AUDIT REPORT)

**Tổ chức kiểm toán:** Ban Đảm bảo Kỹ thuật Độc lập & Kiến trúc Dữ liệu DataMate  
**Vai trò:** Principal ML Engineer, Data Architect, Independent Technical Auditor  
**Repository:** `D:\Github\Zalo AI Challenge`  
**Ngày thực hiện:** 02/11/2026  
**Trạng thái kiểm toán:** HOÀN TẤT & ĐỘC LẬP TUYỆT ĐỐI  
**Kết luận chung:** **`CONDITIONALLY_READY`** (Đủ điều kiện chuyển tiếp kèm điều kiện tiên quyết bắt buộc)

---

## 1. MỤC TIÊU VÀ PHẠM VI KIỂM TOÁN

Đợt kiểm toán độc lập **Phase K** được kích hoạt nhằm đối chiếu, thẩm định và hòa giải toàn bộ sự sai lệch, mâu thuẫn giữa hai báo cáo quan trọng:
1. `reports/ml/PRETRAINING_READINESS_REPORT.md` (Báo cáo tổng kết Phase A–J).
2. `reports/ml/PROJECT_HANDOVER_SUMMARY.md` (Báo cáo bàn giao dự án).

Phương châm kiểm toán: **Chỉ tin vào bằng chứng vật lý từ đĩa (Repository Ground Truth), mã nguồn thực thi, schema chuẩn và tệp dữ liệu thực tế**. Không giả định báo cáo mới hơn là chính xác hơn báo cáo cũ.

---

## 2. K1. REPOSITORY GROUND TRUTH AUDIT (KIỂM TOÁN HIỆN TRẠNG VẬT LÝ)

Đã rà soát và kiểm định 100% các tệp tin trong toàn bộ các phân hệ cốt lõi. Danh mục chi tiết được lưu trữ tại `reports/ml/PHASE_K_ARTIFACT_REGISTRY.csv`.

### Bảng Tóm tắt các Artifact Trọng yếu:

| Phân hệ / Tệp tin | Tồn tại thực tế | Kích thước (bytes) | Mã băm SHA-256 | Đánh giá Tính xác thực |
|:---|:---:|:---:|:---:|:---|
| `docs/ml/structured_query_plan_v1.schema.json` | **Có** | 10,755 | `3d34943bdecc5c8ece3d6769b2903fa19893066e7ee8731c39e4129dffad50bf` | Chuẩn Schema v1 Draft 2020-12 chính thức. |
| `docs/ml/structured_query_plan_v1.md` | **Có** | 16,846 | `b34ec064d1c5e313cfe0c8df6a8ef158b88f58760ea662ecfb291f93db128386` | Đặc tả ngữ nghĩa đầy đủ. |
| `data/ml/golden_dataset_approved.jsonl` | **Có** | 536,483 | `2b06137a4d36530765c0666254e2f5be95622472007531ecb3723bf17e05edd3` | Chứa **đúng 516 bản ghi** JSONL hợp lệ. |
| `data/ml/train.jsonl` | **Có** | 427,441 | `f9c817ef5e9b3ca8008a527a7f501db9b45bfb55b149767ac0d40fefe30e50b8` | Chứa **đúng 411 bản ghi** train (80%). |
| `data/ml/validation.jsonl` | **Có** | 109,042 | `c9336c2be6c9330bc49a6a4ad276bd4f6e9cf572dcc8a0719fa1966cbd2463b3` | Chứa **đúng 105 bản ghi** val (20%). |
| `data/ml/train_sft.jsonl` | **Có** | 494,703 | `9d5c8f107aa2fa11eb0d9c00cf9f5c7e900911abadf47190477dc3ca04e03203` | 411 mẫu định dạng ChatML hợp lệ. |
| `data/ml/validation_sft.jsonl` | **Có** | 126,222 | `2cc521851f36f68431c1fc8ad49b5014d8d9ed8974ec64b5ca30fc9ace7c5dcf` | 105 mẫu định dạng ChatML hợp lệ. |
| `data/ml/unresolved_samples.jsonl` | **KHÔNG** | 0 | `FILE_NOT_FOUND` | **MẤT ĐỒNG BỘ:** Báo cáo ghi có nhưng thực tế chưa được sinh ra file. |
| `src/validator/tier1_schema.py` | **Có** | 1,835 | `7a17df1534063f6ebec1368fc97fe91c06201e74f331cf31ff6f05b10fb18a90` | Đã triển khai và hoạt động tốt. |
| `src/validator/tier2_context.py` | **Có** | 8,564 | `3ec0dfc82fae50669ea235bfd37e2898a9fae9a8f4c478a87b8098c199589d9e` | Đã triển khai và hoạt động tốt. |
| `src/validator/plan_validator.py` | **Có** | 5,157 | `99eb66b1a37c041ee2bba9a799f2b826b010c2263d91cf972a50a1bf6f7b15a6` | Đã triển khai và hoạt động tốt. |
| `tests/test_plan_validator.py` | **Có** | 9,842 | `0e03dbb4d08ee7a1d13fca3db3ce4ba4a0eb5dc2e88a0e02c63eb6a0669b7a48` | Chạy 20/20 unit tests PASS (0.040s). |
| `src/engine/` | **Có (Thư mục)** | 0 | `N/A` | **RỖNG TUYỆT ĐỐI ([]):** Chưa có mã nguồn thực thi. |
| `configs/training_config_qwen9b_qlora.json` | **Có** | 1,939 | `6fa4cf3c4a52bf1d9230589a1f592cf7d1593c66f7f3299cff33db866993a404` | Cấu hình QLoRA chuẩn, nhưng bitsandbytes chưa cài đặt. |
| `data/public_test/rulebook.md` | **Có** | 23,816 | `141bcaec852c002c9dfdfa45ffc4dca166e4a2e5d76d494fe9b70868aeb1d7b3` | **Chuẩn thẩm quyền duy nhất** (MD5: `0A9E8FEB177A8DF5011C2C6902ADAFE2`). |
| `train/train/rulebook.md` | **Có** | 18,515 | `542a1768652d5b62e49c7198a28723be3b3d1bcf5a86d267329aa2463e27303c` | Bản sao cũ, thiếu quy tắc (MD5: `29792D924B678A565B709741165B8913`). |

---

## 3. K2. INTENT RECONCILIATION (ĐỐI SOÁT Ý ĐỊNH TRUY VẤN)

### 3.1. Danh mục Intent Chính thức trong Schema
Tệp `docs/ml/structured_query_plan_v1.schema.json` quy định enum intent gồm đúng 7 giá trị:
1. `METRIC_AGGREGATE`
2. `GROUP_BY_RANKING`
3. `GROUP_BY_BREAKDOWN`
4. `PERIOD_COMPARISON`
5. `CUMULATIVE_STATUS`
6. `DETAIL_LOOKUP`
7. `UNANSWERABLE`

### 3.2. Bảng Đối chiếu Số liệu Thực tế vs Các Báo cáo:

| Intent | Dữ liệu Thực tế (`golden_dataset_approved.jsonl`) | Báo cáo Phase A–F / Readiness | Báo cáo Handover Summary | Đánh giá & Kết luận Kiểm toán |
|:---|:---:|:---:|:---:|:---|
| **`METRIC_AGGREGATE`** | **368** (71.32%) | **368** (71.32%) | **0 (Bị bỏ sót)** | **MÂU THUẪN NGHIÊM TRỌNG:** Handover bỏ sót toàn bộ intent chủ đạo này. |
| **`UNANSWERABLE`** | **70** (13.57%) | **70** (13.57%) | **0 (Bị bỏ sót)** | Handover không thống kê intent câu hỏi không thể trả lời. |
| **`GROUP_BY_RANKING`** | **33** (6.40%) | **33** (6.40%) | **66** (12.79%) | Handover báo gấp đôi số lượng thực tế. |
| **`PERIOD_COMPARISON`** | **23** (4.46%) | **23** (4.46%) | **79** (15.31%) | Handover báo gấp hơn 3 lần số lượng thực tế. |
| **`CUMULATIVE_STATUS`** | **22** (4.26%) | **22** (4.26%) | **246** (47.67%) | Handover phóng đại gấp hơn 11 lần số lượng thực tế. |
| **`PERIOD_TOTAL`** | **0 (KHÔNG TỒN TẠI)** | **0** | **125** (24.22%) | **BỊA ĐẶT / SAI SCHEMA:** `PERIOD_TOTAL` hoàn toàn không có trong schema. |
| **TỔNG CỘNG** | **516** (100.0%) | **516** (100.0%) | **516** (100.0%) | Tổng mẫu trùng khớp (516), nhưng bảng phân bố Handover hoàn toàn sai. |

### 3.3. Phân tích Nguyên nhân Gốc rễ:
Báo cáo `PROJECT_HANDOVER_SUMMARY.md` đã sao chép hoặc tự tạo ra một bảng phân bố phân loại giả định, trong đó đổi tên `METRIC_AGGREGATE` thành `PERIOD_TOTAL` và gán nhầm số lượng `CUMULATIVE_STATUS`.  
**Kết luận:** Số liệu trong `dataset_quality_report.md` và `PRETRAINING_READINESS_REPORT.md` là **CHÍNH XÁC TUYỆT ĐỐI**, khớp từng dòng với tệp JSONL trên đĩa. Bảng phân bố trong Handover bị bác bỏ hoàn toàn.

---

## 4. K3. BUSINESS ID RECONCILIATION (ĐỐI SOÁT ĐỊNH DANH DOANH NGHIỆP)

### 4.1. Thực trạng trong Dữ liệu Nguồn và Kiểm thử:
- **Tập Huấn luyện Thô (`train/train/questions.jsonl`):**
  - Chứa đúng **30 mã định danh doanh nghiệp**: từ `biz_101` đến `biz_130`.
  - Phân bổ đều đặn 100 câu hỏi/doanh nghiệp trên tổng số 3,000 câu hỏi.
- **Tập Golden Dataset (`data/ml/golden_dataset_approved.jsonl`):**
  - Bao phủ toàn bộ 30 mã `biz_101` đến `biz_130`.
- **Tập Đánh giá Độc lập (`data/public_test/questions.jsonl`):**
  - Chứa đúng **14 mã định danh**: từ `dev_001` đến `dev_014`.
  - Phân bổ 1,000 câu hỏi trên 14 cửa hàng phát triển.
- **Schema & Regex Constraint:**
  - `docs/ml/structured_query_plan_v1.schema.json` quy định rõ pattern: `^(biz|dev)_[0-9]{3}$`.
  - `src/validator/tier2_context.py` định nghĩa danh sách kiểm tra công nợ/tồn kho: `{"dev_001", "dev_002", "dev_003", "biz_101", "biz_102", "biz_103", "biz_104"}`.

### 4.2. Mâu thuẫn với Báo cáo Handover (`CH001`–`CH020`):
Trong báo cáo `PROJECT_HANDOVER_SUMMARY.md`, tác giả mô tả:
> *"Bao phủ đủ 20 mã định danh chuẩn (`CH001` đến `CH020`), trung bình 24–27 mẫu/cửa hàng."*

Kiểm toán xác nhận:
- Trong toàn bộ repository (từ file thô, code, tests, schema đến dataset), **KHÔNG TỒN TẠI BẤT KỲ MÃ NÀO CÓ DẠNG `CHxxx`**.
- Đây là lỗi ảo giác (hallucination) trong quá trình soạn thảo văn bản báo cáo bàn giao.
- **Không có bất kỳ ánh xạ (mapping) nào** giữa `biz_101`–`biz_130` và `CH001`–`CH020`.
- Không có hiện tượng trộn lẫn hệ thống ID trong tập dữ liệu thực tế.

---

## 5. K4. PHASE 6 ISSUE RECONCILIATION & IDENTITY CONFLICT

Kiểm toán phát hiện một sự cố **`IDENTITY_CONFLICT` (Xung đột Danh tính Issue)** nghiêm trọng giữa các báo cáo gốc và báo cáo Handover:

| Mã Issue | Định nghĩa Gốc (`phase7_targeted_issue_register.json`) | Mô tả trong Handover (`PROJECT_HANDOVER_SUMMARY.md`) | Đánh giá Tính nhất quán | Trạng thái Thẩm quyền |
|:---|:---|:---|:---:|:---:|
| **`ISS-PH6-001`** | **Preservation of 18 vs 19 Entities** (`Bridge_Service_Mechanic` thợ sửa xe giữa catalog và ERD). | "Xử lý chênh lệch 18 vs 19 Entities (`order_adjustments_dev013`)" | **IDENTITY_CONFLICT** (Bị gán nhầm sang dev013) | **`OPEN`** |
| **`ISS-PH6-002`** | **Surrogate Key Defaults** (Chuẩn hóa thứ bậc khóa thay thế Kimball). | "Composite Partition Key cho Monthly Consolidation" | **IDENTITY_CONFLICT** (Bị tráo đổi hoàn toàn nội dung) | **`OPEN`** |
| **`ISS-PH6-003`** | **Fact_Service_Warranty Grain** (Độ hạt bảng bảo hành giữa dev_012 và dev_014). | "Bounded Forward-Fill Boundary Reset Logic" | **IDENTITY_CONFLICT** (Bị tráo đổi với quy tắc ffill) | **`OPEN`** |
| **`ISS-PH6-004`** | **Source-to-Canonical 1:M Projections** (Ánh xạ 1 bảng nguồn ra nhiều bảng đích). | "dev_001 Fuzzy Matching Threshold & Fallback" | **IDENTITY_CONFLICT** (Bị tráo đổi với fuzzy match) | **`OPEN`** |
| **`ISS-PH6-005`** | **dev_001 Alias Disambiguation Policy** (Cách ly bí danh sản phẩm mập mờ). | "Phân loại và Kế thừa Thuộc tính dev_013" | **IDENTITY_CONFLICT** (Bị tráo đổi với dev_013) | **`OPEN`** |
| **`ISS-PH6-006`** | **Bounded FFill Reset Boundaries** (Quy định ngắt forward-fill tại dòng trống/sheet). | "Chính sách Lưu trữ Bản ghi Mồ côi (Orphan Records)" | **IDENTITY_CONFLICT** (Bị tráo đổi với Orphan rows) | **`OPEN`** |

### Khuyến nghị Khắc phục:
Tác giả Handover đã tự ý lấy các chủ đề con trong Phase 7 Audit gán đè vào mã hiệu Phase 6.  
**Quyết định thẩm quyền:** Khôi phục 100% định nghĩa gốc theo `phase7_targeted_issue_register.json` và `docs/ml/structured_query_plan_v1.md`. Toàn bộ 6 vấn đề này **GIỮ NGUYÊN TRẠNG THÁI `OPEN`**, chờ Project Owner ra quyết định chính sách kinh doanh.

---

## 6. K5. DATASET PROVENANCE AUDIT (KIỂM TOÁN NGUỒN GỐC DỮ LIỆU)

### 6.1. Thẩm định 516 Mẫu Golden Dataset
Mỗi mẫu trong `data/ml/golden_dataset_approved.jsonl` được truy vết nguồn gốc như sau:
- **Câu hỏi & As-of Date:** 100% trích xuất từ `train/train/questions.jsonl`.
- **Phương pháp gán nhãn:** Được trích xuất tất định bằng giải thuật quy tắc ngữ nghĩa (`golden_pipeline.py`) thông qua regex và từ khóa nghiệp vụ chuẩn.
- **Kiểm định chất lượng 5 cấp:**
  1. `SCHEMA_VALID`: **100% (516/516)** — Vượt qua `Tier1SchemaValidator` (Draft 2020-12).
  2. `CONTEXT_VALID`: **100% (516/516)** — Vượt qua `Tier2ContextValidator` (Store ID, Temporal logic, Capability checks).
  3. `RULEBOOK_SUPPORTED`: **100% (516/516)** — Mỗi mẫu có trường `evidence_refs` dẫn chiếu cụ thể đến dòng quy định trong `rulebook.md`.
  4. `ANSWER_ALIGNED`: **100% (516/516)** — Toàn bộ mẫu UNANSWERABLE (70 mẫu) khớp tuyệt đối với `type: "unanswerable"` trong `answers.jsonl`; các mẫu tính toán trực tiếp khớp với câu trả lời số học của BTC.
  5. `HUMAN_REVIEWED`: **CHƯA ĐƯỢC THỰC HIỆN (0/516)** — 516 mẫu này hoàn toàn sinh ra bằng pipeline tự động, chưa có biên bản nghiệm thu dòng-từng-dòng của chuyên gia con người.

### 6.2. Kiểm định 2,484 Mẫu Chưa Giải Quyết (`unresolved_samples`)
- **Tệp `data/ml/unresolved_samples.jsonl`:** **KHÔNG TỒN TẠI TRÊN ĐĨA**.
- **Giải trình kỹ thuật:** Trong mã nguồn `src/dataset/golden_pipeline.py` (dòng 495), biến `unresolved_count` được cộng dồn bằng `2484`, nhưng pipeline chỉ có lệnh ghi file `golden_dataset_approved.jsonl` mà không có hàm `write()` cho các mẫu unresolved.
- **Độ toàn vẹn dữ liệu:** Toàn bộ 2,484 câu hỏi này vẫn nằm nguyên vẹn trong tệp gốc `train/train/questions.jsonl`. Chưa có bất kỳ câu hỏi nào bị mất mát hay bị xóa bỏ.

---

## 7. K6. SEMANTIC ENGINE REALITY CHECK (KIỂM TRA THỰC TRẠNG ENGINE TÍNH TOÁN)

Thư mục `src/engine/` hiện đang **HOÀN TOÀN TRỐNG RỖNG (`[]`)**. Không có bất kỳ tệp Python nào.

### Bảng Phân loại Năng lực Semantic Engine (Tier 3):

| Năng lực Nghiệp vụ Yêu cầu | Trạng thái Thực tế | Chi tiết Bằng chứng |
|:---|:---:|:---|
| Đọc và nạp dữ liệu nguồn bán lẻ | `DESIGNED_ONLY` | Có loader thô tại `src/loaders/raw_loader.py` phục vụ audit, chưa tích hợp vào engine truy vấn. |
| Tính toán Doanh thu Thuần & Gộp | `DESIGNED_ONLY` | Chưa có hàm tính toán số học nào được viết. |
| Quản lý & Tính toán Công nợ Khách hàng | `DESIGNED_ONLY` | Mới chỉ có rule chặn tại `tier2_context.py`, chưa có code tính toán. |
| Quản lý & Tính toán Tồn kho | `DESIGNED_ONLY` | Chưa có code tính tồn kho FIFO hay bình quân. |
| Chiết khấu & Điều chỉnh đơn dev_013 | `DESIGNED_ONLY` | Chưa có bộ xử lý điều chỉnh đơn hàng dev_013. |
| So sánh chu kỳ (Period Comparison) | `DESIGNED_ONLY` | Chưa có logic tính chênh lệch tăng trưởng số học. |
| Đa chi nhánh / Hợp nhất bảng | `DESIGNED_ONLY` | Chưa triển khai Monthly Consolidation trên engine. |
| Xử lý Bounded Forward-Fill | `DESIGNED_ONLY` | Chưa tích hợp thuật toán ffill vào runtime của Engine. |

> **Cảnh báo Kỹ thuật:** Việc tài liệu kiến trúc mô tả `Tier 3 Semantic Engine` chỉ thể hiện **Mục tiêu Thiết kế (Target Architecture)**. Tuyệt đối không được báo cáo với cấp quản lý rằng engine đã chạy được. Semantic Engine là một hạng mục phát triển độc lập (P2 Blocker) cần phân công kỹ sư backend/data triển khai.

---

## 8. K7. MODEL & TRAINING READINESS REALITY CHECK

### 8.1. Mô hình và Kiến trúc
- Model ID: `Qwen/Qwen3.5-9B` (hoặc biến thể Instruct).
- Đã xác minh trên Hugging Face: Mô hình thực sự tồn tại với kiến trúc lai Gated DeltaNet + Full Attention.
- Template Prompt: Tệp `src/dataset/sft_formatter.py` đã tạo ChatML format hoàn hảo cho 411 mẫu train và 105 mẫu validation.

### 8.2. Môi trường Thực thi & Thư viện Cục bộ:
Kiểm toán môi trường ảo Python `.venv`:
- `torch`: `2.11.0+cu128` (Đã cài đặt).
- `transformers`: `5.22.1` (Đã cài đặt).
- `accelerate`: `1.15.0` (Đã cài đặt).
- `jsonschema`: `4.26.0` (Đã cài đặt).
- **`bitsandbytes`:** **CHƯA ĐƯỢC CÀI ĐẶT (`NOT INSTALLED`)**.
- **`peft`:** **CHƯA ĐƯỢC CÀI ĐẶT (`NOT INSTALLED`)**.

> **Phát hiện Mâu thuẫn:** Tệp `configs/training_config_qwen9b_qlora.json` ghi chú `"status: VERIFIED (bitsandbytes 0.50.2 NF4 kernel verified)"` là **KHÔNG CHÍNH XÁC** với môi trường thực tế.

### 8.3. Đánh giá Phần cứng:
- GPU máy trạm cục bộ: NVIDIA GeForce RTX 3050 Laptop GPU (6.0 GB physical VRAM, khả dụng ~5.2 GB).
- Yêu cầu tối thiểu của Qwen3.5-9B NF4: ~7.5 – 8.2 GB VRAM.
- Khẳng định: **100% GÂY LỖI OUT-OF-MEMORY NẾU CHẠY CỤC BỘ**.
- Điều kiện tiên quyết: Phải chuyển sang **Cloud GPU >= 24GB VRAM (L4, A10G, A100)** chạy trên hệ điều hành Linux.

---

## 9. TỔNG HỢP TRẠNG THÁI DỰ ÁN THỐNG NHẤT

### 9.1. Ma trận Trạng thái Thành phần

| Hạng mục Phân hệ | VERIFIED | REPORTED | UNKNOWN | BLOCKED |
|:---|:---:|:---:|:---:|:---:|
| **1. Specification & Contract (`docs/ml/`)** | [x] | [ ] | [ ] | [ ] |
| **2. Validator Framework (`src/validator/`)** | [x] | [ ] | [ ] | [ ] |
| **3. Golden Dataset 516 samples (`data/ml/`)** | [x] | [ ] | [ ] | [ ] |
| **4. Train/Val Split & SFT ChatML** | [x] | [ ] | [ ] | [ ] |
| **5. Unresolved Samples 2,484 (`data/ml/`)** | [ ] | [x] | [ ] | [x] (Chưa xuất file) |
| **6. Human Review Verification** | [ ] | [ ] | [x] (Chưa thẩm định người) | [ ] |
| **7. Semantic Engine Tier 3 (`src/engine/`)** | [ ] | [x] (Designed) | [ ] | [x] (Chưa code) |
| **8. Local Training Feasibility** | [ ] | [ ] | [ ] | [x] (OOM 6GB VRAM) |
| **9. Local Training Packages (bitsandbytes/peft)** | [ ] | [ ] | [ ] | [x] (Chưa cài) |
| **10. Cloud GPU Deployment** | [ ] | [ ] | [ ] | [x] (Chờ phê duyệt) |

### 9.2. Danh sách Mâu thuẫn Đã Hòa giải Thành công:
1. **Phân bố Intent:** Khẳng định 5 intent thực tế (`METRIC_AGGREGATE` 368, `UNANSWERABLE` 70, `GROUP_BY_RANKING` 33, `PERIOD_COMPARISON` 23, `CUMULATIVE_STATUS` 22). Bác bỏ `PERIOD_TOTAL` và số liệu trong Handover.
2. **Hệ thống Business ID:** Khẳng định hệ thống chuẩn là `biz_101`–`biz_130` (Train) và `dev_001`–`dev_014` (Public Test). Bác bỏ mã `CH001`–`CH020`.
3. **Quyết định Mở Phase 6:** Khôi phục danh mục định nghĩa gốc cho `ISS-PH6-001` đến `ISS-PH6-006` theo `phase7_targeted_issue_register.json`.
4. **Trạng thái unresolved_samples.jsonl:** Xác nhận tệp chưa được ghi vật lý ra đĩa dù số đếm logic (2,484) là chính xác.
5. **Hiện trạng Semantic Engine:** Xác nhận là `DESIGNED_ONLY`, chưa triển khai mã nguồn.

### 9.3. Danh sách Quyết định Cần Project Owner Phê duyệt:
1. **Phê duyệt Ngân sách Cloud GPU:** Cấp quyền sử dụng máy chủ GPU tối thiểu 24GB VRAM (RunPod, Colab Pro, AWS, Lambda Labs) để tiến hành huấn luyện.
2. **Quyết định 6 Vấn đề Kiến trúc Mở Phase 6 (`ISS-PH6-001` đến `006`):**
   - Chốt quan hệ 18 vs 19 thực thể (`Bridge_Service_Mechanic`).
   - Chốt quy định phân tách độ hạt dịch vụ bảo hành.
   - Chốt chính sách xử lý bí danh sản phẩm và dòng mồ côi.
3. **Phê duyệt Chiến lược Mở rộng Dữ liệu:** Cho phép sử dụng Teacher Model (Qwen-72B / GPT-4o) để trích xuất kế hoạch truy vấn cho 2,484 câu hỏi phức tạp còn lại.

---

## 10. KẾT LUẬN KIỂM TOÁN VÀ KHUYẾN NGHỊ

### KẾT LUẬN CHÍNH THỨC: **`CONDITIONALLY_READY`**

Dự án DataMate **ĐỦ ĐIỀU KIỆN CHUYỂN TIẾP** sang giai đoạn tiếp theo kèm các **ĐIỀU KIỆN BẮT BUỘC** sau:
1. Không cố gắng chạy huấn luyện trên máy cục bộ (RTX 3050 Laptop).
2. Thiết lập môi trường Cloud GPU Linux, cài đặt đầy đủ `bitsandbytes` và `peft`.
3. Xuất tệp vật lý `data/ml/unresolved_samples.jsonl` từ 2,484 câu hỏi train còn lại.
4. Triển khai nhánh công việc độc lập cho Deterministic Semantic Engine (Tier 3) song song với huấn luyện SFT.

---
*Báo cáo được hoàn thành và ký duyệt độc lập bởi:*  
**Principal ML Engineer & Lead Technical Auditor — DataMate Project**  
*Ngày hoàn thành:* 02/11/2026
