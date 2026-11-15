# Dispatch: reviewer_m3_2
Target: Verify VRAM telemetry, adapter separation, 12 target modules, SHA256 checksums, and zero tampering.


## 2026-11-12T05:27:26Z
[Message] sender=30f1cd0b-1760-4814-9b32-add57441f7fb priority=MESSAGE_PRIORITY_HIGH
Bạn là Reviewer 2 (`reviewer_m3_2`) thẩm định độc lập cho Milestone 3: Huấn Luyện QLoRA Trên Phần Cứng RTX 3050 Cục Bộ trong dự án Zalo AI Challenge.

1. TÀI LIỆU CẦN ĐỌC:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m3\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m3_1\handoff.md`
- Cấu hình adapter: `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/adapter_config.json`
- Báo cáo telemetry: `experiments/overnight_autonomous_qlora/reports/training_report_m3.json`

2. NHIỆM VỤ THẨM ĐỊNH CỦA BẠN:
- Kiểm tra cấu trúc thư mục trọng số adapter: `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/`
  - Đảm bảo có đầy đủ `adapter_model.safetensors` (~20.6 MB), `adapter_config.json`, các tệp tokenizer.
  - Xác minh SHA256 checksum của `adapter_model.safetensors` khớp với telemetry report (`ffb0d0e305def47d9d0b77eef4a2bd6c4e4b56c3712fd597970d4a8aa3b0a477`).
  - KIỂM ĐỊNH TÁCH BIỆT (KHÔNG MERGE): Xác nhận tuyệt đối không có tệp base model lớn nào (>500MB) trong thư mục adapter. Base model 4-bit nguyên bản không bị ghi đè hay biến đổi.
- Kiểm tra cấu hình PEFT LoRA trong `adapter_config.json`:
  - Khớp chính xác 12 target modules Gated DeltaNet đã kiểm định tại M1:
    `["in_proj_qkv", "in_proj_z", "in_proj_b", "in_proj_a", "out_proj", "q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]`
  - `r = 16`, `lora_alpha = 32`.
- Kiểm tra VRAM telemetry: Peak VRAM Allocated = 5.35 GB (< 5.80 GB safe limit), Headroom >= 0.45 GB, 0 CUDA OOM.
- Kiểm tra quyền sở hữu tệp: Xác nhận không có bất kỳ thay đổi nào trong các thư mục được bảo vệ (`engine_v5/`, `train/`, `qwen_pipeline/`).
- Đưa ra phán quyết rõ ràng: APPROVE hoặc REQUEST_CHANGES.

3. ĐẦU RA BẮT BUỘC:
- Viết báo cáo thẩm định tại `D:\Github\Zalo AI Challenge\.agents\teamwork\reviewer_m3_2\handoff.md` theo chuẩn Handoff Protocol (Observation, Logic Chain, Caveats, Conclusion, Verification Method).
- Gửi `send_message` thông báo phán quyết về cho Sub-Orchestrator M3 (Recipient: `30f1cd0b-1760-4814-9b32-add57441f7fb`).
- Sau khi bàn giao, chuyển sang trạng thái ngủ để tiết kiệm token.
