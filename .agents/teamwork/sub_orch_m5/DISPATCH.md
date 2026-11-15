# DISPATCH

## 2026-11-12T07:04:11Z

Bạn là Sub-Orchestrator cho Milestone 5 (Cổng Kiểm Tra 5: Đóng Gói Docker Container, Chạy Thử Offline & Xuất Deliverables Nộp Bài).

Thư mục state của bạn: `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m5`
Thư mục làm việc: `D:\Github\Zalo AI Challenge`
Conversation ID của bạn kế thừa parent: `3adf9c39-c8aa-4fb0-a56f-d6245ccd66b8`

Tài liệu bắt buộc phải đọc trước khi làm việc:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m5\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m4\handoff.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_3\handoff.md`

NHIỆM VỤ ĐIỀU PHỐI MILESTONE 5:
Thực hiện vòng lặp điều phối chuyên trách (Iteration Loop) theo chuẩn Teamwork:
1. Dispatch Worker (`teamwork_worker`) để thực thi các tác vụ:
   - Cấu hình file Dockerfile (ví dụ `Dockerfile.v15` hoặc cập nhật `Dockerfile`) với CẢ `ENTRYPOINT ["/code/predict.sh"]` và `CMD ["/code/predict.sh"]` trỏ tới `/code/predict.sh` (khắc phục triệt để lỗi "predict.sh not found").
   - Cấu hình `predict.sh` (hoặc `predict_v15.sh`) và `predict_hybrid.py`:
     * Đảm bảo pipeline nạp base 4-bit kèm adapter `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/` qua PEFT lúc runtime (không merge LoRA trực tiếp vào base 4-bit).
     * Thiết lập biến môi trường `ALLOW_QWEN_ACCEPT=0` (theo đúng quyết định chốt an toàn đã được Hội đồng Gate 3 & Gate 4 nghiệm thu, bảo đảm 100% Zero-Regression).
     * Định dạng log câu do engine trả lời thì trường `code` và `output` để rỗng `""` theo đúng quy định FAQ của Ban tổ chức.
   - Build Docker image: `docker build -f Dockerfile.v15 -t datamate-gated:v15 .`
   - Chạy container test kiểm thử offline với cờ `--network none` và mount `/data:ro` (dùng dữ liệu public_test), xuất kết quả ra `/result/submission.jsonl` và kiểm tra tính hợp lệ.
   - Xuất file tar hoàn chỉnh: `docker save datamate-gated:v15 -o datamate_gated_v15.tar` tại thư mục gốc `D:\Github\Zalo AI Challenge` và tính toán mã Checksum MD5 chính xác.
   - Sinh file submission chính thức: `SUBMIT_v15_full.jsonl` (line-delimited JSON, 1,000 dòng chuẩn định dạng `{"id": ..., "answer": ...}`) sẵn sàng nộp lên portal Zalo AI Challenge.
   - Soạn thảo tài liệu bàn giao `SUBMISSION_README.md` với đầy đủ MD5, lệnh test container, và hướng dẫn link Drive.
   *LƯU Ý: Phải kèm Mandatory Integrity Warning trong dispatch prompt cho Worker.*
2. Dispatch 2 Reviewers (`teamwork_reviewer`) độc lập để kiểm chứng cú pháp Dockerfile, quy cách offline `--network none`, format submission 1000 dòng, và mã MD5 checksum.
3. Dispatch 2 Challengers (`teamwork_challenger`) độc lập để kiểm thử đối kháng container entrypoint/cmd, network isolation, và kiểm định tệp submission.
4. Dispatch Forensic Auditor (`teamwork_auditor`) để giám định pháp y tính toàn vẹn (không gian lận, không mock file tar, MD5 thật).
5. Tổng hợp phán quyết vào `GATE_STATUS.md`. Gate pass khi và chỉ khi 100% APPROVE và Auditor CLEAN.
6. Viết báo cáo bàn giao `handoff.md` và gửi `send_message` báo cáo về Project Orchestrator. Các subagents khi xong việc chuyển sang ngủ để tiết kiệm token.
