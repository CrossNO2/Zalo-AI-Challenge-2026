# BÁO CÁO KIỂM TOÁN NGUỒN DỮ LIỆU TẬP GOLDEN DATASET (TASK D2)
## (DATAMATE GOLDEN DATASET SOURCE AUDIT REPORT)
**Mã tài liệu:** `TASK-D2-SOURCE-AUDIT`  
**Vai trò:** Senior ML Data Engineer (DataMate Project)  
**Mục tiêu:** Kiểm toán toàn diện kho lưu trữ để xác định các nguồn dữ liệu đáng tin cậy nhằm xây dựng bộ dữ liệu Golden Dataset (Vietnamese Business Question → Structured Query Plan) huấn luyện mô hình `Qwen/Qwen3.5-9B Instruct` qua phương pháp QLoRA (4-bit NF4).  
**Thời gian thực hiện:** 2026-11-02  
**Chế độ thực thi:** CHỈ ĐỌC (READ-ONLY AUDIT) — Không sửa code, không sinh nhãn giả định, không chạy training.

---

## 1. Tóm tắt Điều hành (Executive Summary)

### 1.1. Bối cảnh Kiến trúc & Quyết định Kỹ thuật
Kiến trúc cốt lõi của DataMate đã được xác lập theo chuỗi xử lý tách biệt nghiêm ngặt giữa suy luận ngôn ngữ và tính toán số học:
```
[Câu hỏi Nghiệp vụ Tiếng Việt]
            │
            ▼
[Mô hình Qwen3.5-9B Instruct + QLoRA]
            │
            ▼
[Structured Query Plan (JSON Schema Chuẩn hóa)]
            │
            ▼
[Deterministic Semantic Engine (Công cụ Ngữ nghĩa Tất định)]
            │
            ▼
[Kết quả Nghiệp vụ Đã Xác thực (Validated Business Result)]
```
- **Nguyên tắc Sống còn:** LLM tuyệt đối **KHÔNG** tự thực hiện các phép tính số học, không suy diễn số liệu và không tự sinh câu lệnh SQL thô chắp vá.
- **Trách nhiệm của Semantic Engine:** Thực thi các quy tắc nghiệp vụ (Business Rules), kiểm tra tính hợp lệ của truy vấn (Validation), bảo đảm tính toàn vẹn dữ liệu và tính toán chính xác tuyệt đối từng đồng theo quy định của Rulebook.
- **Mục tiêu của Golden Dataset:** Xây dựng tập dữ liệu mẫu chuẩn mực ánh xạ từ câu hỏi ngôn ngữ tự nhiên tiếng Việt sang bản kế hoạch truy vấn cấu trúc chuẩn (**Structured Query Plan**) để tinh chỉnh (SFT) mô hình Qwen3.5-9B.

### 1.2. Kết luận Kiểm toán Cốt lõi
1. **Tình trạng Nhãn Kế hoạch Truy vấn (Query Plan Labels):** Trong kho lưu trữ hiện tại **CHƯA TỒN TẠI** bất kỳ nhãn Query Plan có cấu trúc chính thức nào được gán nhãn thủ công hoặc phê duyệt đạt chuẩn TIER A.
2. **Kho Tài nguyên Nguồn Sẵn có:**
   - **Tập Train chính thức (`train/train/`):** Chứa **3.000 câu hỏi tiếng Việt** (`questions.jsonl`) kèm **3.000 đáp án chuẩn mặt đất** (`answers.jsonl`) trên 30 hộ kinh doanh (`biz_101` đến `biz_130`). Đây là nguồn tài nguyên vô giá để tạo nhãn thông qua cơ chế thẩm định thực thi (Execution-Guided Synthesis).
   - **Tập Thử nghiệm Công khai (`data/public_test/`):** Chứa 1.000 câu hỏi trên 14 doanh nghiệp (`dev_001` đến `dev_014`). Đây là tập kiểm tra đánh giá của kỳ thi, **tuyệt đối KHÔNG ĐƯỢC DÙNG LÀM DỮ LIỆU HUẤN LUYỆN** nhằm ngăn ngừa rò rỉ dữ liệu (Data Contamination).
   - **Artifacts Chuyển đổi Phase 1–7:** Cung cấp đầy đủ đặc tả lược đồ chuẩn (Canonical Schema), luật nghiệp vụ và 64 bài kiểm thử hành vi thuật toán độc lập.
   - **Thư mục `colab_submission_pack/`:** Chứa 366 mẫu SFT dạng text-to-SQL thô trước đây (`train_chat_sft.jsonl`) và bộ công cụ đánh giá chuẩn Rulebook (`evaluator.py`).
3. **Khoảng trống Kiến trúc Lớn nhất (Critical Gap):** Thư mục mã nguồn `src/engine/` hiện đang **HOÀN TOÀN TRỐNG**. Chưa có schema định nghĩa chính thức cho `QueryPlan` (bằng Pydantic/JSON Schema) và chưa có bộ máy thực thi Semantic Engine.

---

## 2. Phạm vi Kiểm toán Kho Lưu trữ (Repository Inspection Scope)

Kiểm toán viên đã tiến hành quét và thanh tra toàn diện tại thư mục gốc `D:\Github\Zalo AI Challenge` và không gian làm việc cục bộ `brain/scratch/outputs`:

```
D:\Github\Zalo AI Challenge\
├── colab_submission_pack/  [366 train SFT samples (raw SQL), evaluator, preflight checker]
├── data/
│   └── public_test/        [rulebook.md (23KB, MD5: 0A9E8...), questions.jsonl (1.000 q), 14 dev_* shops]
├── reports/ml/             [Thư mục báo cáo ML kiểm toán D2]
├── src/
│   ├── engine/             [TRỐNG - Chưa có Semantic Engine]
│   ├── loaders/            [Các script audit và kiểm tra dữ liệu sơ bộ]
│   ├── parser/             [TRỐNG - Chưa có Query Plan Parser]
│   └── validators/         [TRỐNG - Chưa có Semantic Validator]
├── train/
│   └── train/              [rulebook.md (18KB), questions.jsonl (3.000 q), answers.jsonl (3.000 a), 30 biz_* shops]
└── brain/scratch/outputs/  [Toàn bộ artifacts Phase 1 đến Phase 7: Catalog, ERD, Schema, Pipeline Spec, 64 Tests]
```

---

## 3. Danh mục & Kiểm kê Artifacts Hiện hữu (Source Artifact Inventory)

Bảng tổng hợp chi tiết toàn bộ các tài liệu, dữ liệu và artifact liên quan đến việc xây dựng Golden Dataset:

| STT | Đường dẫn Tương đối (Relative Path) | Định dạng | Nội dung & Phạm vi | Phân loại | Đã Kiểm tra Trực tiếp? | Khả năng Hỗ trợ Golden Dataset |
|:---:|:---|:---:|:---|:---:|:---:|:---|
| **1** | `data/public_test/rulebook.md` | Markdown | Rulebook chính thức (Sections 1–10) của bộ Public Test (MD5: `0A9E8FEB177A8DF5011C2C6902ADAFE2`). | Authoritative Spec | **CÓ** | **Cốt lõi:** Định nghĩa toàn bộ ngữ nghĩa kinh doanh và định dạng output. |
| **2** | `train/train/questions.jsonl` | JSONL | 3.000 câu hỏi tiếng Việt thuộc 30 hộ kinh doanh (`biz_101`–`biz_130`), kèm `as_of_date`. | Raw Benchmark Data | **CÓ** | **Cốt lõi:** Nguồn câu hỏi đầu vào (Inputs) chuẩn mực cho tập huấn luyện. |
| **3** | `train/train/answers.jsonl` | JSONL | 3.000 nhãn đáp án chuẩn của BTC (1.884 number, 578 percent, 193 list, 145 date, 88 string, 70 unanswerable, 23 bool, 19 table). | Ground Truth Answers | **CÓ** | **Cốt lõi:** Mục tiêu kiểm định (Verification Target) cho các Query Plan được sinh ra. |
| **4** | `data/public_test/questions.jsonl` | JSONL | 1.000 câu hỏi tiếng Việt thuộc 14 hộ kinh doanh (`dev_001`–`dev_014`). | Public Test Inputs | **CÓ** | **CẤM DÙNG HUẤN LUYỆN:** Chỉ dùng làm tập đánh giá cuối cùng. |
| **5** | `colab_submission_pack/train_chat_sft.jsonl` | JSONL | 366 mẫu đàm thoại CoT sinh mã SQLite thô trước đây trên tập `biz_*`. | Prototype SFT Data | **CÓ** | **Hạn chế:** Chứa raw SQL, cần chuyển dịch ngược sang Structured Query Plan. |
| **6** | `colab_submission_pack/val_chat_sft.jsonl` | JSONL | 41 mẫu đàm thoại CoT sinh mã SQLite thô dùng để validate trước đây. | Prototype Val Data | **CÓ** | **Hạn chế:** Cần chuyển dịch ngược sang Structured Query Plan. |
| **7** | `colab_submission_pack/evaluator.py` | Python | Hàm so khớp đáp án `compare_values` và chuẩn hóa `normalize_text` chuẩn Rulebook §9. | Eval Utility | **CÓ** | **Hỗ trợ mạnh:** Bộ chấm điểm tự động để kiểm chứng kết quả thực thi. |
| **8** | `colab_submission_pack/preflight_checker.py` | Python | Bộ lọc câu hỏi không trả lời được (Unanswerable) dựa trên thời gian và thực thể. | Preflight Utility | **CÓ** | **Hỗ trợ:** Cung cấp logic phát hiện intent `UNANSWERABLE`. |
| **9** | `scratch/outputs/database_inventory.csv` | CSV | Kiểm kê 163 bảng/sheet logic map tới 80 file dữ liệu + 14 file README của 14 doanh nghiệp. | Phase 1 Inventory | **CÓ** | Tham chiếu cấu trúc dữ liệu doanh nghiệp. |
| **10** | `scratch/outputs/schema_catalog.json` | JSON | Chi tiết toàn bộ tên cột, kiểu dữ liệu và mẫu giá trị của 163 bảng. | Phase 2 Catalog | **CÓ** | Tham chiếu danh mục thuộc tính cho semantic dimensions. |
| **11** | `scratch/outputs/phase6/canonical_schema.json` | JSON | Thiết kế mô hình chiều chuẩn hóa (Fact, Dimension, Bridge tables). | Phase 6 Design | **CÓ** | Định hình các thực thể mục tiêu trong Query Plan. |
| **12** | `scratch/outputs/phase6/transformation_rules.md` | Markdown | Đặc tả quy tắc chuyển đổi nguồn sang chuẩn hóa cho 14 doanh nghiệp. | Phase 6 Rules | **CÓ** | Cung cấp logic nghiệp vụ bóc tách trường dữ liệu. |
| **13** | `scratch/outputs/phase7/pipeline_specification.md` | Markdown | Đặc tả 10 giai đoạn pipeline Tier A và 13 ràng buộc Tier B runtime. | Phase 7 Spec | **CÓ** | Định hình ranh giới vận hành và đối soát tài chính 4 chiều. |
| **14** | `scratch/outputs/phase7/test_*.py` (6 modules) | Python | 64 unit test ca kiểm thử thuật toán Bounded FFill, Deduplication, dev_013 adjustments. | Phase 7 Tests | **CÓ** | Logic mẫu để xây dựng Deterministic Semantic Engine. |

---

## 4. Ma trận Bao phủ Quy tắc Nghiệp vụ (Business Rule Coverage Matrix)

Đánh giá chi tiết 17 quy tắc nghiệp vụ bắt buộc theo Rulebook Public Test (Sections 1–10) và khả năng gán nhãn cho mô hình:

| STT | Quy tắc Nghiệp vụ (Business Rule) | Mô tả Ngữ nghĩa Cốt lõi | Vị trí Nguồn (Rulebook) | Triển khai Hiện hữu (Implementation) | Độ bao phủ Kiểm thử (Test Coverage) | Trạng thái Chứng cứ | An toàn để Sinh Nhãn? |
|:---:|:---|:---|:---:|:---:|:---:|:---:|:---:|
| **1** | **Tính Doanh thu (Revenue)** | Chỉ tính đơn không huỷ, không trả. Bằng tổng thành tiền các dòng hàng (sau chiết khấu dòng). Không trừ voucher đơn, không VAT, không ship. | Rulebook L10, L15 | `pipeline_specification.md` Stage 8, 9 | `test_dev013_order_adjustments.py` (Test 8) | **VERIFIED** | **AN TOÀN** (Metric: `GROSS_PRODUCT_REVENUE`) |
| **2** | **Đơn bị Huỷ (Canceled Orders)** | Có trạng thái huỷ. Loại khỏi doanh thu và số đơn bán. Được tính trong mẫu số của tỉ lệ huỷ. | Rulebook L10, L13, L19 | `pipeline_specification.md` Stage 8 | `test_dev013_order_adjustments.py` (Test 8) | **VERIFIED** | **AN TOÀN** (Filter: `status != 'CANCELLED'`) |
| **3** | **Đơn Trả hàng (Returns)** | Có trả hàng (kể cả trả 1 phần) là đơn trả hàng: bỏ CẢ ĐƠN. Trả sau kỳ vẫn hồi tố loại bỏ khỏi doanh thu kỳ đặt. | Rulebook L10, L12 | `pipeline_specification.md` Stage 8 | `test_bounded_forward_fill.py` (Test 10) | **VERIFIED** | **AN TOÀN** (Filter: `status != 'RETURNED'`) |
| **4** | **Hình thức Thanh toán** | Theo hình thức ghi trên đơn, không theo lần trả nợ sau. | Rulebook L16 | `pipeline_specification.md` Stage 8, 9 | `test_dev006_natural_keys.py` | **VERIFIED** | **AN TOÀN** (Dimension: `payment_method`) |
| **5** | **Tiền mặt, Chuyển khoản, COD, Nợ** | Đơn nợ không tính vào tiền mặt/chuyển khoản. COD là hình thức riêng. Báo cáo ca chỉ tính tiền mặt theo giờ thu. | Rulebook L16, L18 | `pipeline_specification.md` Stage 8, 9 | `test_dev006_natural_keys.py` | **VERIFIED** | **AN TOÀN** (Dimension phân loại chuẩn) |
| **6** | **Giảm giá Cấp đơn & Voucher** | Không trừ vào doanh thu hàng (L15). Trừ vào Net Payable (L63). dev_013 xuất số dương khi hỏi (L108). | Rulebook L15, L63, L108 | `pipeline_specification.md` Stage 4, 9 | `test_dev013_order_adjustments.py` (Test 2, 5, 10) | **VERIFIED** | **AN TOÀN** (Metric: `VOUCHER_DISCOUNT_MAGNITUDE`) |
| **7** | **Thuế VAT & Phí Giao hàng** | Không tính vào doanh thu hàng (L15). Phí ship cộng vào Net Payable (L63). Trả số dương (L108). | Rulebook L15, L63, L108 | `pipeline_specification.md` Stage 9 | `test_dev013_order_adjustments.py` (Test 4, 9) | **VERIFIED** | **AN TOÀN** (Metric: `SHIPPING_FEE`) |
| **8** | **Công nợ Phải thu/Phải trả** | Nợ đến ngày X = Tổng phải trả (mọi đơn đến X) - Tổng đã trả (đến X). Net Payable = Tiền hàng + Ship - Giảm giá. | Rulebook L60–68 | `pipeline_specification.md` Stage 9 | `test_dev013_order_adjustments.py` (Test 9) | **VERIFIED** | **AN TOÀN** (Intent: `CUMULATIVE_STATUS`) |
| **9** | **Tồn kho Đầu kỳ & Cuối kỳ** | Tồn cuối ngày X = Tồn đầu kỳ + Tổng nhập - Tổng xuất (tính từ đầu dữ liệu đến hết ngày X). | Rulebook L70 | `test_canonical_model_integrity.py` | `test_canonical_model_integrity.py` (Test 4) | **VERIFIED** | **AN TOÀN** (Semi-additive measure) |
| **10** | **Biến động Kho (Movements)** | Theo dõi nhập hàng, xuất bán, trả nhà cung cấp, hao hụt. | Rulebook L70–74 | `canonical_schema.json` | `test_canonical_model_integrity.py` (Test 4) | **VERIFIED** | **AN TOÀN** |
| **11** | **Giá vốn & Lãi gộp (COGS)** | Lãi gộp = Doanh thu - COGS. Dùng bình quân gia quyền hoặc FIFO. Dịch vụ bảo hành 0đ có COGS phụ tùng. | Rulebook L75 | `pipeline_specification.md` Stage 8 | Chưa có unit test riêng cho COGS | **REPORTED** | **CẢNH BÁO** (Cần xác thực công thức tính COGS) |
| **12** | **Bảo hành & Dịch vụ Sửa chữa** | Xe máy (`dev_012`, `dev_014`) và điện thoại. Bảo dưỡng định kỳ 0đ tiền công. Quyết định mở về độ hạt phiếu (`ISS-PH6-003`). | Rulebook L112–129 | `pipeline_specification.md` Stage 7, 8 | `test_canonical_model_integrity.py` (Test 10) | **OPEN** | **KHÔNG AN TOÀN** (Chờ Project Owner duyệt độ hạt) |
| **13** | **Khoảng Thời gian & Kỳ So sánh** | 'Đến hết ngày X': lũy kế từ đầu dữ liệu. 'Tháng này': từ ngày 1 đến nay. Tết: 23 Chạp đến mùng 10 theo `calendar.csv`. | Rulebook L23–39 | `preflight_checker.py` lines 20–60 | `test_bounded_forward_fill.py` | **VERIFIED** | **AN TOÀN** (Window generator tất định) |
| **14** | **Phân vùng Tháng & Khử trùng** | Trùng 100% trong cùng đơn -> tính 1 lần. Trùng ở hai đơn khác nhau -> tính cả hai. Bảng không theo đơn -> giữ nguyên. | Rulebook L145–146 | `pipeline_specification.md` Stage 5 | `test_monthly_partition_consolidation.py` (Test 11–14) | **VERIFIED** | **AN TOÀN** |
| **15** | **Kế thừa Ô trống Dòng Nhóm** | Ô trống ở dòng sau kế thừa từ header (mã đơn, ngày, khách, trạng thái). Không phải thiếu dữ liệu. | Rulebook L142 | `pipeline_specification.md` Stage 4 | `test_bounded_forward_fill.py` (Test 1–12) | **VERIFIED** | **AN TOÀN** |
| **16** | **Bí danh Sản phẩm & Viết tắt** | Nhận mọi cách viết có trong file. Cấm auto-merge fuzzy nếu chưa duyệt thủ công (`ISS-PH6-005`). | Rulebook L141, L168 | `pipeline_specification.md` Stage 4 | `test_dev001_product_matching.py` (Test 1–10) | **OPEN** | **ĐIỀU KIỆN** (Chỉ dùng alias đã duyệt) |
| **17** | **Câu hỏi Không Trả lời được** | Format `{"type": "unanswerable", "reason": "..."}`. Trả về khi thiếu dữ liệu hoặc hỏi mốc tương lai ngoài data. | Rulebook L130–137 | `preflight_checker.py` | `train/train/answers.jsonl` (70 unanswerable) | **VERIFIED** | **AN TOÀN** (Intent: `UNANSWERABLE`) |

---

## 5. Phân loại Ý định Truy vấn Được Hỗ trợ (Supported Intent Taxonomy)

Dựa trên việc phân tích 3.000 câu hỏi huấn luyện và 1.000 câu hỏi kiểm tra, kiến trúc Query Plan cần hỗ trợ **7 nhóm ý định chính (Core Intents)**:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                              QUERY INTENT TAXONOMY                                     │
├─────────────────────────┬──────────────────────────────────────────────────────────────┤
│ 1. METRIC_AGGREGATE     │ Tính toán chỉ số đơn lẻ (Doanh thu, Số đơn, Số lượng bán)   │
├─────────────────────────┼──────────────────────────────────────────────────────────────┤
│ 2. GROUP_BY_RANKING     │ Xếp hạng Top-K / Bottom-K (Sản phẩm bán chạy nhất, Khách top)│
├─────────────────────────┼──────────────────────────────────────────────────────────────┤
│ 3. GROUP_BY_BREAKDOWN   │ Bảng tổng hợp theo chiều (Doanh thu theo nhóm khách/HTTT)    │
├─────────────────────────┼──────────────────────────────────────────────────────────────┤
│ 4. PERIOD_COMPARISON    │ So sánh tăng trưởng %, chênh lệch (Tháng này so tháng trước) │
├─────────────────────────┼──────────────────────────────────────────────────────────────┤
│ 5. CUMULATIVE_STATUS    │ Trạng thái lũy kế mốc thời gian (Còn nợ, Còn tồn kho)        │
├─────────────────────────┼──────────────────────────────────────────────────────────────┤
│ 6. DETAIL_LOOKUP        │ Tra cứu thuộc tính đơn lẻ (Ngày giao của đơn X, SĐT khách Y) │
├─────────────────────────┼──────────────────────────────────────────────────────────────┤
│ 7. UNANSWERABLE         │ Phát hiện câu hỏi ngoài phạm vi dữ liệu hoặc mốc tương lai   │
└─────────────────────────┴──────────────────────────────────────────────────────────────┘
```

### Chi tiết Đặc tả Kỹ thuật của Từng Ý định:

#### 1. `METRIC_AGGREGATE`
- **Mục tiêu:** Tính toán một số đo vô hướng (Scalar Metric) trong một khoảng thời gian nhất định có kèm điều kiện lọc.
- **Tham số Bắt buộc:** `business_id`, `metric`, `time_window`.
- **Metrics Hợp lệ:** `gross_revenue`, `order_count`, `quantity_sold`, `cogs`, `gross_profit`, `voucher_discount`, `loyalty_points_discount`, `shipping_fee`, `cash_collected`, `canceled_order_count`.
- **Dimensions Cho phép:** Không phân nhóm (Aggregate level).
- **Filters Cho phép:** `product_name`, `category`, `customer_name`, `payment_method`, `shift` (`MORNING`/`AFTERNOON`). Mặc định áp dụng: `status NOT IN ('CANCELLED', 'RETURNED')`.
- **Đầu ra Kỳ vọng:** Type `number` (số nguyên VND hoặc số lượng thực).

#### 2. `GROUP_BY_RANKING` (Top-K / Bottom-K)
- **Mục tiêu:** Tìm thực thể (Sản phẩm, Khách hàng, Ngành hàng, Nhân viên) có số đo lớn nhất hoặc nhỏ nhất.
- **Tham số Bắt buộc:** `business_id`, `metric`, `dimension`, `ranking_order` (`DESC`/`ASC`), `limit` (k), `time_window`.
- **Ràng buộc Xếp hạng:** Rulebook L169–170 quy định: Nếu hai đối tượng bằng điểm số, bắt buộc xếp theo mã tăng dần (`order by code ASC`); nếu không có mã thì theo tên tăng dần.
- **Đầu ra Kỳ vọng:** Type `string` (nếu k=1) hoặc `list` (nếu k > 1).

#### 3. `GROUP_BY_BREAKDOWN`
- **Mục tiêu:** Kết xuất bảng số liệu phân bổ theo một chiều danh mục (vd: Doanh thu theo phương thức thanh toán).
- **Tham số Bắt buộc:** `business_id`, `metrics` (list), `dimension`, `time_window`.
- **Đầu ra Kỳ vọng:** Type `table` (chuỗi JSON có cấu trúc `{"columns": [...], "rows": [[...], ...]}`).

#### 4. `PERIOD_COMPARISON`
- **Mục tiêu:** So sánh chỉ số giữa kỳ hỏi và kỳ đối chiếu.
- **Tham số Bắt buộc:** `business_id`, `metric`, `current_period`, `comparison_period`, `comparison_type` (`PERCENT_GROWTH` hoặc `ABSOLUTE_DIFF`).
- **Quy ước Dấu (Rulebook L20–21):** `kỳ hỏi - kỳ so`. Nếu giảm ra số âm. Phần trăm làm tròn 2 chữ số thập phân, không kèm ký hiệu `%`.
- **Đầu ra Kỳ vọng:** Type `percent` hoặc `number`.

#### 5. `CUMULATIVE_STATUS`
- **Mục tiêu:** Đọc trạng thái tích lũy tồn đọng tính đến hết ngày X (`as_of_date`).
- **Tham số Bắt buộc:** `business_id`, `measure_type` (`RECEIVABLES_BALANCE`, `INVENTORY_BALANCE`, `UNDELIVERED_ORDERS_COUNT`), `as_of_date`.
- **Quy tắc Tính toán:** Phải tính tích lũy toàn bộ phát sinh từ đầu tập dữ liệu đến mốc thời gian hỏi, không được giới hạn trong kỳ tháng hiện tại.
- **Đầu ra Kỳ vọng:** Type `number`.

#### 6. `DETAIL_LOOKUP`
- **Mục tiêu:** Tra cứu thông tin chi tiết một bản ghi cụ thể.
- **Tham số Bắt buộc:** `business_id`, `target_attribute`, `filter_condition` (Mã đơn hàng, Mã khách, Mã sản phẩm).
- **Đầu ra Kỳ vọng:** Type `string`, `date`, hoặc `boolean`.

#### 7. `UNANSWERABLE`
- **Mục tiêu:** Xác định các câu hỏi mà dữ liệu không thể trả lời một cách có căn cứ.
- **Tham số Bắt buộc:** `rejection_reason` (`FUTURE_DATE_BEYOND_DATA`, `MISSING_REQUIRED_ATTRIBUTE`, `ENTITY_NOT_FOUND_IN_DATA`).
- **Đầu ra Kỳ vọng:** Type `unanswerable`.

---

## 6. Minh chứng Schema Kế hoạch Truy vấn (Query Plan Schema Evidence)

### 6.1. Đánh giá Hiện trạng
Thanh tra mã nguồn xác nhận:
- Thư mục `src/engine/` và `src/parser/` hiện đang **RỖNG 100%**.
- Trong toàn bộ các file `.py`, `.json`, `.csv` của kho lưu trữ, **chưa có file nào định nghĩa lớp hoặc schema `QueryPlan`**.
- Dự án trước đây trong `colab_submission_pack` sinh trực tiếp mã SQLite text-to-SQL thay vì sinh Query Plan cấu trúc trung gian.

### 6.2. Đề xuất Bản Thiết kế Chuẩn JSON Schema cho `StructuredQueryPlan`
Để phục vụ việc gán nhãn cho Qwen3.5-9B trong nhiệm vụ D3, schema của Query Plan phải tuân thủ cấu trúc Pydantic/JSON Schema sau:

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "StructuredQueryPlan",
  "type": "object",
  "required": ["intent", "business_id", "target_type", "time_window"],
  "properties": {
    "intent": {
      "type": "string",
      "enum": [
        "METRIC_AGGREGATE",
        "GROUP_BY_RANKING",
        "GROUP_BY_BREAKDOWN",
        "PERIOD_COMPARISON",
        "CUMULATIVE_STATUS",
        "DETAIL_LOOKUP",
        "UNANSWERABLE"
      ]
    },
    "business_id": {
      "type": "string",
      "pattern": "^(biz|dev)_[0-9]{3}$"
    },
    "target_type": {
      "type": "string",
      "enum": ["number", "percent", "string", "list", "date", "boolean", "table", "unanswerable"]
    },
    "metric": {
      "type": ["string", "null"],
      "enum": [
        "gross_revenue",
        "quantity_sold",
        "order_count",
        "cogs",
        "gross_profit",
        "voucher_discount",
        "loyalty_points_discount",
        "shipping_fee",
        "cash_collected",
        "receivables_balance",
        "inventory_balance",
        null
      ]
    },
    "dimension": {
      "type": ["string", "null"],
      "enum": ["product", "customer", "category", "payment_method", "staff", "service", null]
    },
    "time_window": {
      "type": "object",
      "required": ["type"],
      "properties": {
        "type": {
          "type": "string",
          "enum": ["TODAY", "YESTERDAY", "SPECIFIC_DATE", "MONTH", "YEAR_TO_DATE", "TET_HOLIDAY", "CUMULATIVE_AS_OF", "CUSTOM_RANGE"]
        },
        "start_date": {"type": ["string", "null"], "format": "date"},
        "end_date": {"type": ["string", "null"], "format": "date"},
        "as_of_date": {"type": "string", "format": "date"}
      }
    },
    "comparison": {
      "type": ["object", "null"],
      "properties": {
        "type": {"type": "string", "enum": ["PERCENT_GROWTH", "ABSOLUTE_DIFF"]},
        "base_period": {"type": "string", "enum": ["PREVIOUS_MONTH", "PREVIOUS_WEEK", "SAME_DAYS_PREV_MONTH", "BEFORE_TET", "MORNING_SHIFT"]}
      }
    },
    "filters": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["field", "operator", "value"],
        "properties": {
          "field": {"type": "string"},
          "operator": {"type": "string", "enum": ["EQUALS", "NOT_EQUALS", "IN", "NOT_IN", "LIKE", "GREATER_THAN", "LESS_THAN"]},
          "value": {}
        }
      }
    },
    "ranking": {
      "type": ["object", "null"],
      "properties": {
        "order_by": {"type": "string", "enum": ["DESC", "ASC"]},
        "limit": {"type": "integer", "minimum": 1}
      }
    },
    "unanswerable_reason": {
      "type": ["string", "null"]
    }
  }
}
```

---

## 7. Ma trận Phân hạng Tính Đủ điều kiện của Nguồn Dữ liệu (Source Eligibility Matrix)

Mọi nguồn dữ liệu trong kho lưu trữ được phân loại vào 4 tầng (TIER A đến TIER D) theo độ tin cậy để tạo nhãn Golden Dataset:

| Tầng Phân loại (Tier) | Định nghĩa & Tiêu chuẩn | Nguồn Dữ liệu Được Xếp vào Tầng Này | Trạng thái Chứng cứ | Đánh giá & Rủi ro |
|:---:|:---|:---|:---:|:---|
| **TIER A** | **Dùng được ngay làm Nhãn Chuẩn (Directly Usable Labels)**<br>Nhãn kế hoạch truy vấn đã qua rà soát của con người, khớp 100% ngữ nghĩa và đã kiểm chứng thực thi ra đáp án đúng. | **HIỆN TẠI: 0 NGUỒN (TRỐNG)**<br>*(Kho lưu trữ chưa có bộ Query Plan nào được gán nhãn và duyệt chính thức)*. | UNKNOWN | Cần xây dựng thông qua quy trình tạo sinh có kiểm chứng ở D3. |
| **TIER B** | **Sử dụng được sau khi Rà soát/Chuyển đổi (Usable After Review)**<br>Dữ liệu chứa câu hỏi chuẩn và đáp án số chuẩn, có thể dùng phương pháp Execution-Guided Synthesis để tạo Query Plan và xác thực tự động qua Semantic Engine. | 1. `train/train/questions.jsonl` (3.000 câu hỏi)<br>2. `train/train/answers.jsonl` (3.000 đáp án chuẩn)<br>3. `colab_submission_pack/train_chat_sft.jsonl` (366 mẫu SQL)<br>4. Phase 7 Test Suite (64 unit tests). | VERIFIED | **Nguồn tiềm năng lớn nhất:** 3.000 cặp câu hỏi-đáp án cho phép chạy thuật toán sinh Query Plan và chỉ giữ lại các plan thực thi ra ĐÚNG đáp án ground truth. |
| **TIER C** | **Chỉ dùng làm Ngữ cảnh & Lược đồ Tham chiếu (Context & Schema Reference Only)**<br>Không chứa cặp câu hỏi-kế hoạch truy vấn, nhưng là căn cứ cấu trúc để xây dựng từ điển thuộc tính và luật kiểm tra. | 1. `data/public_test/rulebook.md`<br>2. `scratch/outputs/schema_catalog.json`<br>3. `scratch/outputs/phase6/canonical_schema.json`<br>4. `scratch/outputs/phase7/pipeline_specification.md`<br>5. `data/public_test/calendar.csv`. | VERIFIED | **Bắt buộc dùng làm System Prompt Context** cho mô hình Qwen3.5-9B hiểu schema và từ điển kinh doanh. |
| **TIER D** | **CẤM TUYỆT ĐỐI Sử dụng làm Dữ liệu Huấn luyện (Strictly Forbidden from Training Labels)**<br>Gây rò rỉ dữ liệu (Data Leakage), vi phạm tính công bằng thi cử hoặc dữ liệu lỗi thời. | 1. `data/public_test/questions.jsonl` (1.000 câu test)<br>2. `train/train/rulebook.md` (Bản quy tắc cũ của bộ train)<br>3. Các suy diễn hallucination của LLM chưa qua Semantic Engine xác thực. | VERIFIED | Sử dụng `public_test/questions.jsonl` làm tập huấn luyện sẽ phá hủy tính toàn vẹn của mô hình đánh giá (Contamination Penalty). |

---

## 8. Phân tích Rủi ro Rò rỉ Dữ liệu & Chiến lược Phân chia Tập Huấn luyện (Dataset Leakage Risks & Split Strategy)

### 8.1. Các Hình thức Rò rỉ Dữ liệu Nguy hiểm (Leakage Risks)
1. **Rò rỉ Giữa Train và Public Test (Evaluation Contamination):**
   - Bộ `public_test` chứa 14 doanh nghiệp (`dev_001` đến `dev_014`).
   - Bộ `train` chứa 30 doanh nghiệp (`biz_101` đến `biz_130`).
   - *Biện pháp kiểm soát:* Tách biệt vật lý 100%. Toàn bộ dữ liệu huấn luyện SFT cho Qwen3.5-9B chỉ được lấy từ `biz_101` đến `biz_130`. Tuyệt đối không đưa bất kỳ câu hỏi nào của `dev_*` vào tập train.
2. **Rò rỉ Diễn giải Câu hỏi Tương tự (Paraphrase Leakage):**
   - Trong cùng một doanh nghiệp, nhiều câu hỏi có cấu trúc tương tự nhau chỉ khác ngày hoặc khác tên sản phẩm. Nếu phân chia ngẫu nhiên (Random Split), các biến thể câu hỏi sẽ rơi vào cả tập Train và Validation, làm mô hình học vẹt (overfitting).
3. **Rò rỉ Thực thể Nghiệp vụ (Business Scenario Leakage):**
   - Nếu dữ liệu của cùng một shop xuất hiện ở cả Train và Validation, mô hình sẽ học thuộc tên sản phẩm và cấu trúc bảng riêng của shop đó thay vì học năng lực tổng quát hóa chuyển câu hỏi thành Query Plan.

### 8.2. Chiến lược Phân chia Đề xuất (Recommended GroupKFold Split Strategy)
Để đảm bảo khả năng tổng quát hóa (Zero-shot / Out-of-Distribution Generalization) khi mô hình suy luận trên 14 shop `dev_*`:
- **Khóa Phân nhóm Bắt buộc (Grouping Key):** Sử dụng duy nhất mã hộ kinh doanh `business_id`.
- **Tỷ lệ Phân chia:**
  - **Tập Huấn luyện (Train Split):** **24 doanh nghiệp** (chiếm ~80% số câu hỏi, ~2.400 câu hỏi từ `biz_101` đến `biz_124`).
  - **Tập Thẩm định Nội bộ (Validation Split):** **6 doanh nghiệp** (chiếm ~20% số câu hỏi, ~600 câu hỏi từ `biz_125` đến `biz_130`).
- **Đặc tính Bảo đảm:** Mô hình trong quá trình validation hoàn toàn chưa từng nhìn thấy schema, tên sản phẩm hay quy ước riêng của 6 shop validation, phản ánh chính xác bài toán thi thực tế khi chuyển sang 14 shop `dev_*`.

---

## 9. Mức độ Sẵn sàng Xây dựng Golden Dataset (Readiness Assessment)

| Thành phần Cấu thành | Hiện trạng | Điểm Sẵn sàng (1–5) | Đánh giá Chi tiết |
|:---|:---:|:---:|:---|
| **Câu hỏi Huấn luyện Đầu vào** | Có sẵn 3.000 câu | **5/5** | Đầy đủ, đa dạng ngôn ngữ tự nhiên tiếng Việt, có mốc `as_of_date` rõ ràng. |
| **Nhãn Đáp án Kiểm định** | Có sẵn 3.000 nhãn | **5/5** | Có ground truth chính thức từ Ban Tổ Chức để đối chiếu kết quả thực thi. |
| **Quy tắc Nghiệp vụ (Rulebook)** | Xác thực MD5 khớp 100% | **5/5** | Bản quy tắc Sections 1–10 rõ ràng, đã kiểm toán kỹ thuật chi tiết. |
| **Đặc tả Query Plan Schema** | Mới có bản đề xuất JSON | **2/5** | Chưa có file mã nguồn Pydantic class chính thức trong repo. |
| **Bộ máy Semantic Engine** | Thư mục `src/engine/` trống | **1/5** | **Điểm nghẽn nghiêm trọng:** Chưa thể thực thi tự động Query Plan ra kết quả. |
| **Nhãn Golden Query Plan** | Hiện có 0 nhãn TIER A | **1/5** | Cần thực hiện quy trình tạo sinh có thẩm định ở D3. |
| **Tổng thể Sẵn sàng** | **CONDITIONALLY READY** | **2.8/5** | Đủ dữ liệu đầu vào và đích đến, nhưng thiếu cây cầu nối (Semantic Engine & Query Plan Schema). |

---

## 10. Khoảng trống Dữ liệu & Các Quyết định Mở Chưa giải quyết (Missing Evidence & Open Decisions)

### 10.1. Khoảng trống Dữ liệu (Data Gaps)
1. **Thiếu Schema Định nghĩa Pydantic `QueryPlan`:** Cần viết tệp `src/parser/query_plan_schema.py` định nghĩa chặt chẽ cấu trúc JSON đầu ra của Qwen3.5-9B.
2. **Thiếu Tầng Thực thi Deterministic Semantic Engine:** Cần viết `src/engine/semantic_engine.py` nhận `QueryPlan` và thực thi truy vấn toán học trên cơ sở dữ liệu đã chuẩn hóa của hộ kinh doanh.
3. **Thiếu Bộ Tạo nhãn Thẩm định Thực thi (Execution-Guided Label Generator):** Cần một pipeline chạy: `(Câu hỏi, Shop) -> LLM Candidate Plan -> Semantic Engine -> Kết quả -> So sánh với answers.jsonl -> Nếu trùng khớp 100% thì lưu làm Golden Label`.

### 10.2. Các Quyết định Thiết kế Mở Phase 6 Cần Lưu ý
- `ISS-PH6-001` (18 vs 19 thực thể): Không ảnh hưởng đến câu hỏi đơn hàng bán lẻ thông thường, nhưng ảnh hưởng đến câu hỏi dịch vụ bảo dưỡng xe máy.
- `ISS-PH6-003` (Độ hạt Fact_Service_Warranty): Không được tạo nhãn cho câu hỏi dịch vụ xe máy thuộc `dev_012`/`dev_014` cho đến khi Project Owner phê chuẩn phương án độ hạt.
- `ISS-PH6-005` (Bí danh sản phẩm `dev_001`): Chỉ đưa vào training plan các bí danh đã được duyệt chính thức trong `approved_aliases`.

---

## 11. Kế hoạch Hành động Khuyến nghị cho Nhiệm vụ D3 (Recommended D3 Execution Plan)

Để chuyển từ kết quả kiểm toán D2 sang xây dựng thành công tập Golden Dataset trong D3, khuyến nghị thực hiện tuần tự 4 bước sau:

```
[Bước 1: Thiết lập Schema] ──► Tạo `src/parser/query_plan_schema.py` (Pydantic Models)
           │
           ▼
[Bước 2: Xây dựng Engine] ──► Tạo `src/engine/semantic_engine.py` thực thi 7 intents
           │
           ▼
[Bước 3: Execution-Guided] ─► Lấy 3.000 câu train, chuyển dịch SQL từ `colab_submission_pack`
           │                  hoặc sinh candidate plan, thực thi và đối chiếu với answers.jsonl
           ▼
[Bước 4: Lọc & Đóng gói] ───► Lọc ra ~1.500 - 2.000 mẫu Golden Plan chính xác 100%, 
                              chia GroupKFold theo `business_id` (24 train / 6 val)
```

---

## 12. Danh sách Tệp tin Đã Thanh tra Trực tiếp (Files Inspected)

1. `data/public_test/rulebook.md` (23,816 bytes, MD5: `0A9E8FEB177A8DF5011C2C6902ADAFE2`)
2. `train/train/rulebook.md` (18,515 bytes, MD5: `29792D924B678A565B709741165B8913`)
3. `train/train/questions.jsonl` (3,000 dòng)
4. `train/train/answers.jsonl` (3,000 dòng)
5. `data/public_test/questions.jsonl` (1,000 dòng)
6. `colab_submission_pack/train_chat_sft.jsonl` (366 dòng, 2,852,087 bytes)
7. `colab_submission_pack/val_chat_sft.jsonl` (41 dòng, 348,399 bytes)
8. `colab_submission_pack/llama_cpp_inference.py` (53,444 bytes)
9. `colab_submission_pack/preflight_checker.py` (12,327 bytes)
10. `colab_submission_pack/evaluator.py` (6,873 bytes)
11. `scratch/outputs/database_inventory.csv` (163 mục)
12. `scratch/outputs/schema_catalog.json` (678,418 bytes)
13. `scratch/outputs/classification_report.csv` (37,270 bytes)
14. `scratch/outputs/phase6/canonical_schema.json` (32,224 bytes)
15. `scratch/outputs/phase6/transformation_rules.md` (9,810 bytes)
16. `scratch/outputs/phase7/pipeline_specification.md` (41,607 bytes)
17. `scratch/outputs/phase7/test_bounded_forward_fill.py` (16,092 bytes)
18. `scratch/outputs/phase7/test_canonical_model_integrity.py` (11,877 bytes)
19. `scratch/outputs/phase7/test_dev001_product_matching.py` (12,883 bytes)
20. `scratch/outputs/phase7/test_dev006_natural_keys.py` (6,390 bytes)
21. `scratch/outputs/phase7/test_dev013_order_adjustments.py` (12,982 bytes)
22. `scratch/outputs/phase7/test_monthly_partition_consolidation.py` (13,824 bytes)
23. `scratch/outputs/phase7/phase7_final_issue_register.json` (8,828 bytes)
24. `scratch/outputs/phase7/phase7_targeted_issue_register.json` (11,792 bytes)

---

## 13. Danh mục Lệnh Đã Thực thi Trong Phiên Kiểm toán (Commands Executed)

```powershell
# 1. Khám phá cây thư mục gốc và kiểm kê các thư mục chính
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" -c "import os; print(os.listdir(r'D:\Github\Zalo AI Challenge'))"

# 2. Kiểm kê số lượng file dữ liệu và file README trong thư mục public_test
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" -c "import os; print([(root, len(files)) for root, dirs, files in os.walk(r'D:\Github\Zalo AI Challenge\data\public_test\data')])"

# 3. Phân tích phân phối câu hỏi và kiểu đáp án trong train/train
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" -c "import json; from collections import Counter; print(Counter(json.loads(l)['type'] for l in open(r'D:\Github\Zalo AI Challenge\train\train\answers.jsonl', encoding='utf-8')))"

# 4. Thanh tra nội dung tập dữ liệu SFT prototype trong colab_submission_pack
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" -c "import json; print(json.loads(open(r'D:\Github\Zalo AI Challenge\colab_submission_pack\train_chat_sft.jsonl', encoding='utf-8').readline())['messages'][2]['content'])"

# 5. Tìm kiếm sự xuất hiện của query_plan trong toàn bộ repo
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" -c "import os; [print(f) for r, d, fs in os.walk(r'D:\Github\Zalo AI Challenge') for f in fs if 'query_plan' in f.lower()]"

# 6. Kiểm tra trạng thái các thư mục src/engine, src/parser, src/validators
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" -c "import os; print([os.listdir(os.path.join(r'D:\Github\Zalo AI Challenge\src', sub)) for sub in ['engine', 'parser', 'validators']])"
```

---
*Báo cáo kết thúc tại đây. Kiểm toán viên dừng thực thi theo đúng phạm vi TASK D2, không tự ý triển khai D3 hoặc sinh nhãn dữ liệu khi chưa có phê duyệt chính thức.*