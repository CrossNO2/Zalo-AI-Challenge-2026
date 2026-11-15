# BÁO CÁO KIỂM TOÁN TỔNG THỂ KHO LƯU TRỮ TRƯỚC HUẤN LUYỆN
## (PRETRAINING REPOSITORY RE-AUDIT REPORT — PHASE A)

**Mã tài liệu:** `AUDIT-ML-PHASE-A`  
**Thời điểm thực hiện:** 2026-11-02  
**Phạm vi:** Kiểm toán độc lập hiện trạng toàn bộ dữ liệu, quy tắc, kịch bản mẫu và đặc tả kiến trúc trước khi triển khai Golden Dataset và Pre-training Readiness.  
**Nguyên tắc tuân thủ:** READ-ONLY. Tuyệt đối không can thiệp hoặc sửa đổi dữ liệu nguồn (raw sources).

---

## 1. Hiện trạng Không gian Làm việc & Kiểm soát Phiên bản

- **Thư mục gốc:** `D:\Github\Zalo AI Challenge`
- **Trạng thái Git:** Kho lưu trữ hiện tại là thư mục làm việc tiêu chuẩn trên hệ thống tệp tin NTFS cục bộ, không chứa thư mục siêu dữ liệu `.git`.
- **Ranh giới bảo toàn:** Toàn bộ dữ liệu thô trong `data/`, `train/`, `public_test/` được giữ nguyên vẹn 100%, không bị sửa đổi, xóa dòng hoặc thay đổi tên cột.

---

## 2. Kiểm toán Văn bản Quy tắc Nghiệp vụ (Rulebook Consistency)

| Đường dẫn Tệp | Kích thước | MD5 | SHA-256 | Phân loại & Đánh giá |
|:---|:---:|:---:|:---:|:---:|
| `data/public_test/rulebook.md` | 23,816 bytes | `0A9E8FEB177A8DF5011C2C6902ADAFE2` | `959EBB63B709FAD68F7E8A339CDE955C96B6E9AF2E48141DB3AD5A2429510E10` | **VERIFIED (Authoritative Reference)**. Đây là bản quy tắc chính thức đầy đủ 10 chương (§1–§10). |
| `public_test/public_test/rulebook.md` | 23,816 bytes | `0A9E8FEB177A8DF5011C2C6902ADAFE2` | `959EBB63B709FAD68F7E8A339CDE955C96B6E9AF2E48141DB3AD5A2429510E10` | **VERIFIED**. Bản sao lưu đồng nhất tuyệt đối từng byte với bản chính thức. |
| `train/train/rulebook.md` | 18,515 bytes | `29792D924B678A565B709741165B8913` | `740267BCCBA29DF70F745BC39968BBEC5B3E62DADA2C858C45314F3EC723D113` | **DEPRECATED**. Bản quy tắc cũ được phát hành trong gói huấn luyện ban đầu, thiếu các điều khoản chi tiết về ngành mẹ & bé, quy chuẩn số dương của voucher/ship (L108). |

> **Kết luận Kiểm toán Rulebook:** Mọi quy tắc thẩm định, trích xuất intent và thiết kế kế hoạch truy vấn bắt buộc phải lấy `data/public_test/rulebook.md` (MD5: `0A9E8FEB177A8DF5011C2C6902ADAFE2`) làm căn cứ chuẩn mực duy nhất.

---

## 3. Thống kê & Kiểm toán Tập Dữ liệu Hỏi Đáp

| Tập Dữ liệu | Đường dẫn Tệp | Số lượng Records | Định dạng & Mã hóa | Trạng thái Kiểm toán |
|:---|:---|:---:|:---:|:---:|
| **Training Questions** | `train/train/questions.jsonl` | 3,000 | JSONL, UTF-8 | **VERIFIED**. 3,000 câu hỏi tiếng Việt, phân bổ trên 30 hộ kinh doanh (`biz_101` đến `biz_130`). Mỗi bản ghi có `id`, `business_id`, `question`, `as_of_date`. |
| **Training Answers** | `train/train/answers.jsonl` | 3,000 | JSONL, UTF-8 | **VERIFIED**. 3,000 đáp án chính thức từ BTC. Mỗi bản ghi có `id`, `type`, `answer`, `alias`. Khớp 1:1 theo `id` với questions. |
| **Public Test Questions** | `data/public_test/questions.jsonl` | 1,000 | JSONL, UTF-8 | **VERIFIED**. 1,000 câu hỏi kiểm tra trên 14 hộ kinh doanh (`dev_001` đến `dev_014`). Không có đáp án. |

---

## 4. Kiểm toán Chống Rò rỉ Dữ liệu (Data Leakage Audit)

Đã thực hiện kiểm toán chéo giữa 3,000 câu hỏi huấn luyện và 1,000 câu hỏi public test:

1. **Rò rỉ Mã định danh (`id` overlap):**
   - Số lượng `id` trùng nhau: **0 / 1,000 (0.00%)**. Hoàn toàn không có sự trùng lặp mã câu hỏi.
2. **Rò rỉ Mã cửa hàng (`business_id` overlap):**
   - Tập huấn luyện gồm 30 cửa hàng: `biz_101` đến `biz_130`.
   - Tập kiểm tra gồm 14 cửa hàng: `dev_001` đến `dev_014`.
   - Không có sự giao thoa về mã cửa hàng (Tách biệt ngữ cảnh tuyệt đối).
3. **Trùng lặp Nội dung Câu hỏi (Question Text Exact Overlap):**
   - Phát hiện đúng **15 câu hỏi** có văn bản giống hệt nhau giữa 2 tập.
   - *Bản chất kỹ thuật:* Đây là các câu hỏi nghiệp vụ mang tính khuôn mẫu chung (ví dụ: *"doanh thu hôm qua của cửa hàng là bao nhiêu?"*, *"năm nay, tính từ đầu năm đến hết hôm nay, doanh thu của cửa hàng là bao nhiêu?"*). Tuy nhiên, ngữ cảnh thực thi (`business_id` và `as_of_date`) hoàn toàn khác nhau.
   - **Cam kết:** Tuyệt đối không sử dụng bất kỳ câu hỏi nào từ `public_test/questions.jsonl` vào tập huấn luyện SFT hay tập thẩm định Validation.

---

## 5. Đánh giá Mẫu Kịch bản Prototype trong `colab_submission_pack`

Khảo sát 2 tệp kịch bản trò chuyện mẫu có sẵn:
- `colab_submission_pack/train_chat_sft.jsonl`: 366 mẫu
- `colab_submission_pack/val_chat_sft.jsonl`: 41 mẫu

### Đánh giá Kiến trúc:
- **Kiến trúc của Prototype cũ:** Sử dụng định dạng Chat hướng dẫn mô hình sinh câu lệnh SQLite thô:
  ```
  User: [Câu hỏi + Ngữ cảnh]
  Assistant: <think> Phân tích... </think> SELECT sum(...) FROM ban_hang ...
  ```
- **Xung đột Kiến trúc Nghiêm trọng:** Mô hình này trực tiếp vi phạm nguyên tắc thiết kế bất biến của DataMate:
  1. *CẤM LLM tự viết SQL trực tiếp trên cơ sở dữ liệu.*
  2. *CẤM LLM sinh chuỗi suy nghĩ dài dòng (<think>) khi mục tiêu là hợp đồng giao tiếp máy.*
  3. Cú pháp SQLite thô không thể xử lý an toàn các quy tắc nghiệp vụ phức tạp như Bounded Forward-Fill, suy diễn lịch âm `calendar.csv`, đối soát công nợ lũy kế hay tách bạch khoản điều chỉnh đơn hàng âm/dương.
- **Quyết định:** Toàn bộ 407 mẫu prototype Text-to-SQL cũ bị **LOẠI BỎ KHỎI PIPELINE HUẤN LUYỆN MỚI**. Pipeline SFT mới sẽ được xây dựng độc lập theo định dạng chuẩn `StructuredQueryPlan_v1`.

---

## 6. Hiện trạng Hợp đồng Đặc tả `StructuredQueryPlan` v1.0 (Refined D3-R1)

- **Tệp Schema:** `docs/ml/structured_query_plan_v1.schema.json` (SHA-256: `3D34943BDECC5C8ECE3D6769B2903FA19893066E7EE8731C39E4129DFFAD50BF`)
- **Tệp Markdown Đặc tả:** `docs/ml/structured_query_plan_v1.md` (SHA-256: `B34EC064D1C5E313CFE0C8DF6A8EF158B88F58760EA662ECFB291F93DB128386`)
- **Đánh giá Hợp đồng:**
  - Meta-schema: Draft 2020-12 đã được kiểm chứng bằng `Draft202012Validator.check_schema()`.
  - Đã tích hợp đầy đủ:
    - 7 intents với khối ràng buộc cấu trúc `allOf / if-then`.
    - 20 controlled field identifiers cho bộ lọc và tra cứu chi tiết.
    - Xếp hạng đa tiêu chí có thứ tự (`ranking.criteria` tie-breaking).
    - Ràng buộc cấu trúc cửa sổ thời gian (`time_window`).
    - Phân định rõ ràng giữa `NEEDS_CLARIFICATION`, `UNRESOLVED_AMBIGUITY` và `UNANSWERABLE`.

---

## 7. Phân loại Mức độ Bằng chứng Thành phần Dự án

| Thành phần Kiểm toán | Trạng thái | Nguồn Minh chứng Thực tế |
|:---|:---:|:---|
| Official Rulebook §1–§10 | **VERIFIED** | `data/public_test/rulebook.md` (MD5: `0A9E8FEB177A8DF5011C2C6902ADAFE2`) |
| 3,000 Câu hỏi Huấn luyện | **VERIFIED** | `train/train/questions.jsonl` |
| 3,000 Đáp án Huấn luyện | **VERIFIED** | `train/train/answers.jsonl` |
| 1,000 Câu hỏi Kiểm tra | **VERIFIED** | `data/public_test/questions.jsonl` (Không rò rỉ ID) |
| StructuredQueryPlan v1.0 Schema | **VERIFIED** | `docs/ml/structured_query_plan_v1.schema.json` |
| 20 Controlled Field Identifiers | **VERIFIED** | Đối chiếu Rulebook và cấu trúc bảng vật lý |
| Bounded Forward-Fill Logic | **VERIFIED** | `scratch/outputs/phase7/test_bounded_forward_fill.py` |
| dev_013 Order Adjustments Logic | **VERIFIED** | `scratch/outputs/phase7/test_dev013_order_adjustments.py` |
| Giá vốn hàng bán (`cogs`, `gross_profit`)| **SUPPORTED** | Rulebook L75, L80 (một số shop không có cột giá vốn) |
| Quan hệ Thợ sửa xe (`Bridge_Service`) | **OPEN** | Quyết định mở `ISS-PH6-001` (18 vs 19 thực thể) |
| Độ hạt Bảo hành Dịch vụ | **OPEN** | Quyết định mở `ISS-PH6-003` |
| Bí danh sản phẩm mập mờ tại `dev_001` | **OPEN** | Quyết định mở `ISS-PH6-005` |
| Thuộc tính vật lý chưa chuẩn hóa | **OPEN** | Quyết định mở `ISS-PH6-006` |
| Text-to-SQL Prototype | **DEPRECATED**| `colab_submission_pack/train_chat_sft.jsonl` (Sai kiến trúc SQP) |
| Tier 2 Deterministic Context Validator | **CHƯA CÓ** | Cần triển khai trong Phase C |
| Golden Dataset StructuredQueryPlan | **CHƯA CÓ** | Cần thiết kế và xây dựng trong Phase D & E |

---
*Báo cáo Phase A hoàn tất. Không có bất kỳ dữ liệu nguồn nào bị biến đổi.*
