# Dispatch: challenger_m3_2_rep
Target: Adversarially stress test sequence length scaling, memory leak stability, and clean memory deallocation on RTX 3050.


## 2026-11-12T06:00:49Z

Bạn là Challenger 2 (`challenger_m3_2_rep` thay thế sau sự cố mạng TLS) thực hiện kiểm nghiệm đối kháng áp lực cao (Stress-Testing & Memory Leak Adversarial Verification) cho Milestone 3: Huấn Luyện QLoRA Trên Phần Cứng RTX 3050 Cục Bộ trong dự án Zalo AI Challenge.

1. TÀI LIỆU CẦN ĐỌC:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m3\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m3_1\handoff.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m3_1\handoff.md`
- Adapter directory: `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/`

2. NHIỆM VỤ THỰC NGHIỆM ĐỐI KHÁNG CỦA BẠN:
Viết kịch bản kiểm thử áp lực độc lập `scratch/test_stress_challenger_m3_2.py` và thực thi trên GPU cục bộ bằng Python venv (`D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe`):
- Nạp base 4-bit model và nạp adapter LoRA từ `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/`.
- Thực hiện 4 bài kiểm tra áp lực:
  1. **Kiểm tra độ rò rỉ bộ nhớ (Memory Leak Test - 10 consecutive forward passes)**:
     Chạy 10 lượt forward pass liên tiếp, ghi lại VRAM Allocated và Reserved tại từng lượt. Khẳng định độ chênh lệch delta VRAM giữa lượt 2 và lượt 10 là 0.00 MB (không rò rỉ bộ nhớ).
  2. **Kiểm tra Sequence Length Scaling**:
     Thử nghiệm các mốc độ dài chuỗi: 128, 256, 384 tokens (mốc tối đa chuẩn R2).
     Đo lường Peak Allocated VRAM tại 384 tokens, đảm bảo < 5.80 GB (Headroom >= 0.20 GB), 0 OOM.
  3. **Kiểm tra tính tất định & Biên số học (Edge Cases & Determinism)**:
     - Input seq_len = 1: logits shape `[1, 1, 248320]`, không NaN/Inf.
     - Kiểm tra tính tất định: Chạy 3 lần cùng input, max absolute difference của logits phải bằng 0.000000.
  4. **Kiểm tra Dọn dẹp VRAM sau khi hủy đối tượng (Cache Cleanup)**:
     Gọi `del model`, `gc.collect()`, `torch.cuda.empty_cache()`, kiểm tra Reserved VRAM hạ xuống dưới 200 MB.
- Chạy script kiểm thử, đảm bảo Exit code 0 và in ra báo cáo JSON tại `scratch/stress_test_report_m3_2.json`.
- Đưa ra phán quyết rõ ràng: APPROVE hoặc REQUEST_CHANGES.

3. ĐẦU RA BẮT BUỘC:
- Viết báo cáo thẩm định tại `D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m3_2_rep\handoff.md` theo chuẩn Handoff Protocol (Observation, Logic Chain, Caveats, Conclusion, Verification Method).
- Gửi `send_message` thông báo phán quyết về cho Sub-Orchestrator M3 (Recipient: `30f1cd0b-1760-4814-9b32-add57441f7fb`).
- Sau khi bàn giao xong, chuyển sang trạng thái ngủ để tiết kiệm token.
