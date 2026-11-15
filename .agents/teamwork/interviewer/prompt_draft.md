Chạy cả các subagents để chia nhỏ từng công việc ra rồi chia nhau làm từng cái, ai xong thì báo cáo lại với người giao việc, các con subagents khác nếu không có việc thì ngủ để không tốn token, tạo 1 kênh chat chung cho những con subagents làm những việc đó và báo cáo lại trong chat, cấm không được chat riêng, nhớ các quy tắc cũ trước đến giờ. Triển khai pipeline Text-to-SQL hybrid mới (Deterministic Engine kết hợp Qwen 9B fallback) cho Zalo AI Challenge theo 5 bước cải tiến và 3 cổng kiểm tra mới trên môi trường máy cục bộ RTX 3050.

Working directory: D:\Github\Zalo AI Challenge
Integrity mode: development

## Requirements

### R1. Sinh Dữ Liệu SFT Lọc Engine Abstain & Tách Holdout Theo Store
- Chỉ trích xuất các câu hỏi mà Deterministic Engine abstain trong tập train để huấn luyện model fallback, không lấy toàn bộ 3000 câu.
- Giữ bộ lọc execution-verified (SQL thực thi ra đúng kết quả gold trên SQLite); gold SQL chỉ dùng để lọc, tuyệt đối không đưa vào prompt.
- Tách holdout theo store ngay từ bước sinh dữ liệu (khoảng 6 store), không để holdout lẫn trong tập train để tránh rò rỉ (leakage).
- Định dạng prompt khớp với cấu trúc đã debug trên 4B: không có thẻ think, DDL chuẩn schema orders/lines, không để model tự đoán tên bảng.

### R2. Huấn Luyện QLoRA Trên Phần Cứng RTX 3050 Cục Bộ
- Thực hiện kiểm tra forward test trước khi train để liệt kê tên module thực tế của kiến trúc Gated DeltaNet trên Qwen 9B nhằm chọn `target_modules` chính xác (không copy từ tutorial Llama/Qwen2).
- Huấn luyện QLoRA trực tiếp trên GPU máy cục bộ (NVIDIA GeForce RTX 3050 Laptop GPU 6GB VRAM) với cấu hình: sequence length ≤ 384, batch size = 1, gradient accumulation = 8, gradient checkpointing bật; cho phép sử dụng Unsloth nếu tương thích.

### R3. Quản Lý Trọng Số Adapter & Cổng Đánh Giá Holdout
- Giữ adapter tách riêng với base 4-bit, không merge LoRA trực tiếp vào base 4-bit; container nạp base 4-bit kèm adapter lúc chạy để đảm bảo chất lượng và dễ kiểm tra hash.
- Đánh giá chất lượng trên tập holdout đã tách theo store: đạt cổng chất lượng Wilson LB ≥ 0.9 trên mẫu tối thiểu ≥ 30 câu model trả lời; không đạt thì không đi tiếp.

### R4. Đóng Gói Docker Container & Khắc Phục Lỗi Khởi Động
- File Dockerfile phải cấu hình cả `ENTRYPOINT` và `CMD` đều trỏ tới `/code/predict.sh` (khắc phục triệt để lỗi "predict.sh not found" khi Test Solution).
- Tối ưu kích thước image và quản lý tài nguyên ổ đĩa phù hợp khi đóng gói weights base và adapter.

### R5. Logic Chạy Container Hybrid Engine-First & Bảo Vệ Zero-Regression
- Pipeline vận hành theo cơ chế Engine-First: Engine trả lời trước; chỉ các câu engine abstain mới chuyển tiếp sang Qwen fallback; tuyệt đối không cho Qwen veto câu engine đã trả lời.
- Qwen chỉ được kích hoạt khi biến môi trường `ALLOW_QWEN_ACCEPT=1` và chỉ áp dụng cho phạm vi đã được verify.
- Log câu do engine trả lời thì trường `code` và `output` để rỗng theo FAQ của Ban tổ chức.
- Container thực thi với cờ `--network none` và mount dữ liệu đọc `/data:ro`, ghi kết quả ra `/result/submission.jsonl` và logs.
- Cổng an toàn Zero-Regression: Kiểm tra trên bộ 93 câu forensic trước khi kích hoạt Qwen; nếu có bất kỳ câu nào đang đúng chuyển thành sai thì lập tức hủy bỏ.

## Verification Resources
- Script forward test: `scratch/forward_test.py`
- Bộ câu hỏi kiểm tra độ thoái lui: 93 câu forensic
- Mã nguồn deterministic engine: `engine_v5/dm/engine.py`
- Mã nguồn pipeline hybrid: `qwen_pipeline/predict_hybrid.py`
- Cấu hình container: `Dockerfile.v14`
- Cơ sở dữ liệu SQLite các cửa hàng trong repository `D:\Github\Zalo AI Challenge`

## Acceptance Criteria

### Cổng Kiểm Tra 1: Hạ Tầng (Forward Test Trước Train)
- [ ] Script forward test chạy qua thành công trên GPU RTX 3050 cục bộ, in ra danh sách tên module Gated DeltaNet thực tế để gán cho target_modules mà không phát sinh lỗi OOM.

### Cổng Kiểm Tra 2: Dữ Liệu & Huấn Luyện QLoRA
- [ ] Tập SFT data được tạo ra chỉ chứa các câu engine abstain, được xác thực execution-verified với SQLite, và prompt không chứa gold SQL.
- [ ] Tập holdout gồm ~6 store được tách biệt hoàn toàn trước khi sinh dữ liệu train.
- [ ] Quá trình train QLoRA hoàn tất trên RTX 3050 với cấu hình seq ≤ 384, batch 1, grad accum 8, checkpointing bật.
- [ ] Trọng số adapter được lưu tách biệt, không merge vào base 4-bit.

### Cổng Kiểm Tra 3: Đánh Giá Holdout (Sau Train)
- [ ] Đánh giá trên tập holdout đạt chỉ số Wilson score Lower Bound (LB) ≥ 0.9 trên ít nhất 30 câu model trả lời.

### Cổng Kiểm Tra 4: An Toàn & Zero-Regression (Trước Khi Bật Qwen)
- [ ] Chạy kiểm thử trên bộ 93 câu forensic đạt 0 regression (không có câu nào trước đó engine trả lời đúng bị chuyển thành sai).
- [ ] Qwen không ghi đè hoặc phủ quyết bất kỳ câu nào engine đã xử lý thành công.

### Cổng Kiểm Tra 5: Đóng Gói & Chạy Container Offline
- [ ] Dockerfile chứa cả `ENTRYPOINT` và `CMD` trỏ tới `/code/predict.sh`.
- [ ] Container chạy thành công ở chế độ cấm mạng (`--network none`) và `/data:ro`, tạo ra `/result/submission.jsonl` hợp lệ.
- [ ] Các câu trả lời từ engine ghi log với trường `code` và `output` rỗng theo quy định FAQ BTC.