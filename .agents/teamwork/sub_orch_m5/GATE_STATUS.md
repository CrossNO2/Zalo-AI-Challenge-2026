# GATE STATUS — Milestone 5

## Gate 5: Đóng Gói Docker Container, Chạy Thử Offline & Xuất Deliverables Nộp Bài

### Gate Requirements
1. Dockerfile chứa cả `ENTRYPOINT ["/code/predict.sh"]` và `CMD ["/code/predict.sh"]` trỏ tới `/code/predict.sh`.
2. Pipeline nạp base 4-bit kèm `adapter_m3` qua PEFT lúc runtime (không merge LoRA trực tiếp vào base 4-bit).
3. Thiết lập biến môi trường `ALLOW_QWEN_ACCEPT=0` (đảm bảo 100% Zero-Regression an toàn tuyệt đối).
4. Định dạng log câu do engine trả lời thì trường `code` và `output` để rỗng `""` theo đúng quy định FAQ của Ban tổ chức.
5. Container chạy thử nghiệm offline với `--network none` và mount `/data:ro` thành công, sinh `/result/submission.jsonl` hợp lệ.
6. Xuất file tar hoàn chỉnh: `datamate_gated_v15.tar` tại thư mục gốc và tính toán mã Checksum MD5 chính xác.
7. Sinh file submission chính thức: `SUBMIT_v15_full.jsonl` (chuẩn định dạng 1,000 dòng `{"id": ..., "answer": ...}`).
8. Soạn thảo tài liệu bàn giao `SUBMISSION_README.md` với đầy đủ MD5, lệnh test container, và hướng dẫn link Drive.
9. 100% Reviewers & Challengers APPROVE.
10. Forensic Auditor CLEAN.

| Agent | Role | Verdict | Source |
|---|---|:---:|---|
| `worker_m5_1` | teamwork_worker | PENDING | - |
| `reviewer_m5_1` | teamwork_reviewer | PENDING | - |
| `reviewer_m5_2` | teamwork_reviewer | PENDING | - |
| `challenger_m5_1` | teamwork_challenger | PENDING | - |
| `auditor_m5_1` | teamwork_auditor | PENDING | - |

Gate Result: **IN_PROGRESS**
