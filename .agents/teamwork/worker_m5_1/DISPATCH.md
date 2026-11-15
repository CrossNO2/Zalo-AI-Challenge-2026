## 2026-11-12T07:05:33Z
Bạn là Worker phụ trách triển khai Milestone 5 (Đóng Gói Docker Container, Chạy Thử Offline & Xuất Deliverables Nộp Bài).

Thư mục làm việc: `D:\Github\Zalo AI Challenge`
Thư mục state của bạn: `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m5_1`

MANDATORY READING:
Bạn BẮT BUỘC phải đọc tệp sau trước khi thực hiện bất kỳ hành động nào:
`D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`

Các tài liệu và mã nguồn liên quan:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m5\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m4\handoff.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_3\handoff.md`
- `Dockerfile.v14` (tham khảo cấu trúc đóng gói Docker trước đó)
- `qwen_pipeline/predict_hybrid.py`
- Adapter path: `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/`

MANDATORY INTEGRITY WARNING:
DO NOT CHEAT. All implementations must be genuine. DO NOT hardcode test results, create dummy/facade implementations, or circumvent the intended task. A teamwork_auditor will independently verify your work. Integrity violations WILL be detected and your work WILL be rejected.

NHIỆM VỤ CỤ THỂ CỦA WORKER:
1. Cấu hình Dockerfile & Shell Script khởi động:
   - Tạo `Dockerfile.v15` (hoặc cập nhật `Dockerfile` đồng bộ) đảm bảo cấu hình CẢ:
     ```dockerfile
     ENTRYPOINT ["/code/predict.sh"]
     CMD ["/code/predict.sh"]
     ```
     và `RUN chmod +x /code/predict.sh` (khắc phục triệt để lỗi "predict.sh not found" khi runner BTC gọi).
   - Đảm bảo script khởi động (`predict.sh` / `qwen_pipeline/predict_v15.sh` được copy vào `/code/predict.sh`) thiết lập đúng các biến môi trường:
     * `ALLOW_QWEN_ACCEPT=0` (theo đúng quyết định chốt an toàn đã được Hội đồng Gate 3 & Gate 4 nghiệm thu, bảo đảm 100% Zero-Regression).
     * `TRANSFORMERS_OFFLINE=1`, `HF_HUB_OFFLINE=1`.
   - Kiểm tra `qwen_pipeline/predict_hybrid.py`:
     * Đảm bảo nạp base 4-bit kèm adapter `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/` qua PEFT lúc runtime (không merge LoRA trực tiếp vào base 4-bit).
     * Đảm bảo các câu hỏi do engine trả lời ghi log với trường `code: ""` và `output: ""` rỗng theo đúng quy định FAQ của Ban tổ chức.
2. Build Docker Image:
   - Kiểm tra trạng thái Docker daemon trên máy Windows. Nếu daemon đang tắt hoặc gặp vấn đề, chẩn đoán và hướng dẫn khởi động.
   - Thực thi build image: `docker build -f Dockerfile.v15 -t datamate-gated:v15 .`
3. Chạy Kiểm Thử Container Offline:
   - Chạy thử nghiệm offline với các tham số đúng chuẩn của Ban tổ chức:
     `docker run --rm --gpus all --network none -v "D:\Github\Zalo AI Challenge\data:/data:ro" -v "D:\Github\Zalo AI Challenge\scratch\test_docker_result:/result" datamate-gated:v15`
     (hoặc đường dẫn thư mục public_test tương ứng).
   - Kiểm tra tệp sinh ra tại `/result/submission.jsonl`: Đảm bảo định dạng chuẩn JSONL, có đúng 1,000 dòng, không rò rỉ thẻ think.
   - Kiểm tra tệp `/result/logs/per_question.jsonl`: Đảm bảo các câu do engine trả lời có `code == ""` và `output == ""`.
4. Xuất Tệp Deliverables Nộp Bài:
   - Xuất Docker image ra file tar hoàn chỉnh tại thư mục gốc:
     `docker save datamate-gated:v15 -o D:\Github\Zalo AI Challenge\datamate_gated_v15.tar`
   - Tính toán mã checksum MD5 và SHA256 chính xác của tệp `datamate_gated_v15.tar` (dùng python hoặc powershell Get-FileHash).
   - Sinh file submission nộp portal chính thức: `SUBMIT_v15_full.jsonl` (line-delimited JSON, 1,000 dòng, schema `{"id": ..., "answer": ...}` chuẩn Zalo AI Challenge) sẵn sàng nộp lên portal.
   - Soạn thảo tài liệu bàn giao `SUBMISSION_README.md` tại thư mục gốc `D:\Github\Zalo AI Challenge\SUBMISSION_README.md`:
     * Liệt kê đầy đủ thông tin: Tên file tar, kích thước file, mã MD5, mã SHA256.
     * Thông tin file submission `SUBMIT_v15_full.jsonl`, số dòng, mã MD5/SHA256.
     * Lệnh test docker offline của BTC.
     * Hướng dẫn tải lên Google Drive và gửi link.
5. Viết báo cáo bàn giao chi tiết tại `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m5_1\handoff.md` theo chuẩn Handoff Protocol (Observation, Logic Chain, Caveats, Conclusion, Verification Commands).
Khi hoàn thành, dùng `send_message` thông báo cho Sub-Orchestrator Milestone 5. Sau đó chuyển sang trạng thái ngủ (idle) để tiết kiệm token.
