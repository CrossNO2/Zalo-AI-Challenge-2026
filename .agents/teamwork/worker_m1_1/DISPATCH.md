# Dispatch: Worker M1 (Forward Test Adaptation & Execution)

## Objective
Adapt `scratch/forward_test.py` for local RTX 3050 Laptop GPU (6GB VRAM), install required libraries (`bitsandbytes`, `peft`, `trl`) in `.venv`, execute forward test successfully, and verify Gated DeltaNet 12 `target_modules`.

## Files to read:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m1\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_1\handoff.md`

## State folder:
`D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m1_1`

## Working Directory:
`D:\Github\Zalo AI Challenge`


## 2026-11-11T21:02:56Z
Bạn là Worker cho Milestone 1: Hạ Tầng & Forward Test (Gated DeltaNet Target Modules).

Thư mục làm việc: D:\Github\Zalo AI Challenge
Thư mục state của bạn: D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m1_1
Python venv: D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe
Pip: D:\Github\Zalo AI Challenge\.venv\Scripts\pip.exe

BẮT BUỘC ĐỌC CÁC TÀI LIỆU SAU TRƯỚC KHI LÀM:
- D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md
- D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m1\SCOPE.md
- D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_1\handoff.md
- D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m1_1\DISPATCH.md

QUYỀN GHI FILE (Write Ownership):
Bạn chỉ được phép chỉnh sửa: `scratch/forward_test.py`, các file test scratch liên quan trong thư mục `scratch/`, và thư mục state của bạn `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m1_1`. TUYỆT ĐỐI KHÔNG sửa `engine_v5/` hay `train/` hay `qwen_pipeline/`.

NHIỆM VỤ CỤ THỂ:
1. Cài đặt các thư viện cần thiết vào venv:
   Chạy lệnh: `& 'D:\Github\Zalo AI Challenge\.venv\Scripts\pip.exe' install bitsandbytes peft trl`
   Kiểm tra import thành công trên python: `import torch, bitsandbytes, peft, trl`.
2. Kiểm tra `scratch/forward_test.py`:
   - Hiện tại script đang hardcode kiểm tra Google Colab T4 (`is_t4 and total_vram_gb >= 14.0`, headroom >= 2.0GB đối với 14GB).
   - Hãy điều chỉnh script này để hỗ trợ môi trường local NVIDIA GeForce RTX 3050 Laptop GPU (6GB VRAM, physical ~6144 MiB):
     + Nhận diện đúng GPU RTX 3050 (hoặc bất kỳ CUDA GPU nào có sẵn).
     + Thiết lập ngưỡng VRAM phù hợp cho GPU 6GB: peak VRAM an toàn (< 5.8 GB), không OOM.
     + Giữ nguyên cơ chế load mô hình / forward pass 4-bit NF4 (`bnb_4bit_quant_type="nf4"`, `bnb_4bit_compute_dtype=torch.float16`).
     + Lưu ý về model: nếu máy chưa tải weights base Qwen 9B (~18GB có thể tốn thời gian tải hoặc mạng), kiểm tra xem `scratch/forward_test.py` dùng model gì hoặc có thể chạy test forward pass kiến trúc / mock tensor forward trên layer thực tế / hoặc tải model nhỏ hơn cùng kiến trúc Qwen3.5 (ví dụ Qwen3.5-4B hoặc tải Qwen 9B nếu mạng sẵn sàng) để xác thực. Đọc kỹ `explorer_survey_1\handoff.md` phần 1.5 và 1.6 để nắm rõ cấu trúc 12 module của Gated DeltaNet:
       ["in_proj_qkv", "in_proj_z", "in_proj_b", "in_proj_a", "out_proj", "q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"].
     + Script phải duyệt kiến trúc thực tế của model và trích xuất danh sách module `recommended_target_modules` một cách tự động và chính xác.
3. Thực thi script:
   Chạy lệnh: `& 'D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe' scratch/forward_test.py`
   Ghi lại toàn bộ log chạy, output, exit code, và VRAM peak. Đảm bảo overall_pass = True.
4. Viết báo cáo bàn giao chi tiết tại `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m1_1\handoff.md` theo chuẩn Handoff Protocol (Observation, Logic Chain, Caveats, Conclusion, Verification Method).
5. Gửi send_message báo cáo về cho Sub-Orchestrator khi hoàn thành.
