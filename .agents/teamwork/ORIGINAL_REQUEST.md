# Original User Request

## Initial Request — 2026-11-12T03:45:40Z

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


## Follow-up — 2026-11-12T05:13:23Z

Server restarted while Milestone 3 QLoRA training was active (was at Step 30/54, Loss 4.35, VRAM 4.25GB). Please resume teamwork execution: revive sub_orch_m3 and worker_m3_1 to complete the training script execution (scratch/train_qlora_m3.py), export adapter_m3, and proceed through Gate 2B, Gate 3 (Holdout Eval), Gate 4 (Zero-Regression), and Gate 5 (Docker).


## Follow-up — 2026-11-12T05:20:45Z

User directive: Tiến hành làm xuyên suốt toàn bộ các bước còn lại mà không dừng lại, cho tới khi hoàn tất trọn bộ sản phẩm nộp portal và nộp docker:
1. Hoàn tất huấn luyện QLoRA và xuất adapter_m3 (M3 / Gate 2B).
2. Đánh giá Holdout 6 store (Cổng 3: đạt Wilson LB >= 0.90 trên >= 30 câu).
3. Đánh giá an toàn Zero-Regression trên 93 câu forensic (Cổng 4: 0 regression).
4. Đóng gói Docker image chuẩn (Cổng 5) với cả ENTRYPOINT và CMD trỏ tới /code/predict.sh.
5. Chạy kiểm thử container offline với cờ --network none và /data:ro.
6. Xuất file tar hoàn chỉnh (datamate_gated_v15.tar) và tính mã Checksum MD5.
7. Sinh file kết quả nộp chính thức (SUBMIT_v15_full.jsonl) sẵn sàng nộp lên portal.


## Follow-up — 2026-11-12T05:42:20Z

USER DIRECTIVE MỚI NHẤT TỪ NGƯỜI DÙNG:
"làm hết cho tới bước xuất ra tar và submission mới để nộp portal + nộp docker nhé"

YÊU CẦU ĐIỀU PHỐI ĐỘI NGŨ:
1. Hoàn tất ký duyệt Gate 2B (M3) sau khi Challenger 1 & 2 và Forensic Auditor xác nhận adapter_m3 độc lập, không rò rỉ, tương thích PeftModel.
2. Lập tức kích hoạt Milestone 4 (Sub-Orchestrator M4):
   - Chạy Holdout Evaluation trên 49 câu của 6 store cô lập (`experiments/overnight_autonomous_qlora/data/holdout_val.jsonl`).
   - Kiểm tra Gate 3: Wilson Score Lower Bound (LB) >= 0.90 với số câu trả lời >= 30. (Nếu không đạt, giữ ALLOW_QWEN_ACCEPT=0 cho safety fallback).
   - Kiểm tra Gate 4 (Zero-Regression): Chạy hybrid pipeline trên 93 câu forensic. Đảm bảo đúng 0 regression đối với các câu engine đã trả lời đúng.
3. Lập tức kích hoạt Milestone 5 (Sub-Orchestrator M5):
   - Đóng gói Docker image `datamate-gated:v15` với cả ENTRYPOINT và CMD trỏ tới `/code/predict.sh`.
   - Chạy container test kiểm thử offline với `--network none` và mount `/data:ro`.
   - Xác nhận output tạo ra submission format chuẩn (các câu do engine trả lời để trống `code` và `output` theo FAQ BTC).
   - Xuất Docker image ra file tar: `datamate_gated_v15.tar` tại thư mục gốc và tính toán MD5 checksum.
   - Tạo file submission chính thức `SUBMIT_v15_full.jsonl` sẵn sàng nộp portal.
   - Viết tài liệu bàn giao `SUBMISSION_README.md` với đầy đủ MD5, lệnh nộp, và hướng dẫn link Drive.

Tiếp tục vận hành tự chủ và liên tục cho đến khi hoàn tất 100% deliverables!
