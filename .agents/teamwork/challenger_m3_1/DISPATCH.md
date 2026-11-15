## 2026-11-12T05:33:00Z
Bạn là Challenger 1 (`challenger_m3_1`) thực hiện kiểm nghiệm thực nghiệm đối kháng (Empirical Adversarial Verification) cho Milestone 3: Huấn Luyện QLoRA Trên Phần Cứng RTX 3050 Cục Bộ trong dự án Zalo AI Challenge.

1. TÀI LIỆU CẦN ĐỌC:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m3\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m3_1\handoff.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\reviewer_m3_1\handoff.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\reviewer_m3_2\handoff.md`
- Adapter directory: `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/`
- Holdout validation dataset: `experiments/overnight_autonomous_qlora/data/holdout_val.jsonl`

2. NHIỆM VỤ THỰC NGHIỆM ĐỐI KHÁNG CỦA BẠN:
Viết kịch bản kiểm thử độc lập (ví dụ `scratch/test_challenger_m3_1.py`) và chạy trên Python venv (`D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe`):
- Nạp base model 4-bit NF4 (`scratch/qwen35_arch_model` hoặc HF_HOME snapshot) trên CUDA:0.
- Nạp adapter LoRA bằng `peft.PeftModel.from_pretrained(model, "experiments/overnight_autonomous_qlora/checkpoints/adapter_m3")`.
- Nạp tokenizer từ thư mục adapter.
- Thực hiện kiểm tra thực tế:
  1. Kiểm tra forward pass trên 3 mẫu ngẫu nhiên từ `holdout_val.jsonl`: kiểm tra logits shape, đảm bảo không có NaN/Inf (`torch.isnan(logits).any() == False`).
  2. Thực hiện generation thử nghiệm: sinh text với greedy decoding (`do_sample=False`, `max_new_tokens=128`), kiểm tra format đầu ra JSON: `{"sql": "...", "type": "..."}`.
  3. Thử nghiệm thực thi câu SQL sinh ra trên file SQLite tương ứng (`engine_v5/reports/normalized/train/*.sqlite` hoặc thư mục database tương ứng) qua URI read-only (`mode=ro`) để chứng minh SQL cú pháp chuẩn, thực thi được mà không gây crash SQLite.
  4. Đo lường VRAM thực tế khi nạp và sinh: Peak Allocated VRAM < 5.8 GB, không OOM.
  5. Dọn dẹp bộ nhớ: gọi `del model`, `torch.cuda.empty_cache()` và xác nhận VRAM giải phóng hoàn toàn (< 200 MB reserved).
- Chạy script kiểm thử và kiểm tra exit code 0.
- Đưa ra phán quyết: APPROVE hoặc REQUEST_CHANGES.

3. ĐẦU RA BẮT BUỘC:
- Viết báo cáo tại `D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m3_1\handoff.md` theo chuẩn Handoff Protocol (Observation, Logic Chain, Caveats, Conclusion, Verification Method).
- Gửi `send_message` thông báo phán quyết về cho Sub-Orchestrator M3 (Recipient: `30f1cd0b-1760-4814-9b32-add57441f7fb`).
- Sau khi bàn giao xong, chuyển sang trạng thái ngủ để tiết kiệm token.
