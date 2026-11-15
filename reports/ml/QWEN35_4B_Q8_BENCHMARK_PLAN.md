# KẾ HOẠCH ĐO LƯỜNG VÀ KIỂM CHỨNG SUY LUẬN — QWEN3.5-4B Q8
## (DATAMATE QWEN3.5-4B Q8 INFERENCE BENCHMARK PLAN)

**Tổ chức thực hiện:** ML Infrastructure & Evaluation Specialist  
**Mục tiêu:** Thiết lập quy trình đo lường chuẩn mực đánh giá toàn diện hiệu năng, tốc độ, mức chiếm dụng bộ nhớ và độ chính xác sinh Kế hoạch Truy vấn (StructuredQueryPlan_v1) của mô hình **Qwen3.5-4B Q8** trên máy RTX 3050 Laptop 6GB.  
**Ngày ban hành:** 02/11/2026  
**Trạng thái kế hoạch:** **SẴN SÀNG KÍCH HOẠT KHI ĐƯỢC DUYỆT (READY TO EXECUTE)**  

---

## 1. NGUYÊN TẮC VÀ PHẠM VI KIỂM THỬ

1. **Tận dụng tối đa hạ tầng sẵn có:** Sử dụng trực tiếp `src/validator/plan_validator.py` và `src/eval/evaluator.py` đã được kiểm chứng tại Phase N, O, P.
2. **Bảo toàn dữ liệu nguồn:** Tuyệt đối không chỉnh sửa nhãn Golden, không thay đổi schema hợp đồng.
3. **Mẫu đo lường đại diện (Representative Benchmark Sample):** Lựa chọn 10 mẫu thử nghiệm từ `data/ml/processed/v1/validation_sft.jsonl` bao phủ đầy đủ các nhóm ý định:
   - 2 mẫu Doanh thu gộp (`gross_revenue` - số thực/nguyên)
   - 2 mẫu Tỷ lệ hủy (`cancellation_rate` - phần trăm)
   - 2 mẫu Số lượng đơn hàng (`order_count` - số nguyên)
   - 2 mẫu Xếp hạng nhóm (`GROUP_BY_RANKING` - danh sách top N)
   - 2 mẫu Câu hỏi từ chối (`UNANSWERABLE` - cấu trúc từ chối chuẩn)

---

## 2. BẢNG TIÊU CHÍ ĐO LƯỜNG VÀ NGƯỠNG CHẤP NHẬN (BENCHMARK METRICS)

| STT | Tiêu chí đo lường | Phương pháp đo lường | Ngưỡng mục tiêu chấp nhận (Target SLA) |
|:---:|:---|:---|:---:|
| **1** | **Khởi tạo và nạp mô hình** | Nạp tệp `Q8_0.gguf` vào bộ nhớ thành công, không gặp lỗi ngoại lệ | **Thành công 100% (Không crash/exit)** |
| **2** | **Đỉnh chiếm dụng VRAM (Peak VRAM)** | Đo qua `torch.cuda.max_memory_allocated()` hoặc `nvmlDeviceGetMemoryInfo` | **$< 5,000 \text{ MB}$ (Dư $\ge 150\text{ MB}$ an toàn)** |
| **3** | **Chiếm dụng RAM hệ thống** | Đo qua `psutil.virtual_memory().used` | **$< 4,000 \text{ MB}$ cho process LLM** |
| **4** | **Thời gian sinh token đầu tiên (TTFT)** | $t_{first\_token} - t_{prompt\_submitted}$ (Latency) | **$< 800 \text{ ms}$ trên RTX 3050** |
| **5** | **Tốc độ tạo văn bản (Generation Speed)** | Số lượng completion tokens / thời gian giải mã | **$\ge 20.0 \text{ tokens/giây}$** |
| **6** | **Tỷ lệ hợp lệ cú pháp JSON** | `json.loads(output)` thành công 100% | **$= 100.0\%$ (10/10 mẫu)** |
| **7** | **Độ chính xác Kế hoạch (Plan Validity)** | `PlanValidator.validate()` đạt Tier 1 & Tier 2 | **$\ge 90.0\%$ trên tập mẫu đại diện** |

---

## 3. CÁC CẤU HÌNH THỰC NGHIỆM ĐƯỢC SO SÁNH (TEST MATRICES)

Benchmark sẽ thực thi đo lường trên 2 kịch bản phân bổ phần cứng:

### Kịch bản 1: Phân bổ lai tối ưu an toàn (Hybrid GPU/CPU Offload — Baseline đề xuất)
- **Số lớp đẩy lên GPU (`n_gpu_layers`):** 28 / 32 layers.
- **Số lớp chạy trên CPU:** 4 layers.
- **Context window:** 2,048 tokens.
- **Mục tiêu:** Đảm bảo VRAM ổn định ở mức ~3.9 GB, triệt tiêu 100% nguy cơ crash hệ thống do OOM.

### Kịch bản 2: Offload toàn phần GPU (100% GPU Offload — Peak Performance)
- **Số lớp đẩy lên GPU (`n_gpu_layers`):** 32 / 32 layers.
- **Context window:** 1,024 tokens (giới hạn để tiết kiệm KV cache).
- **Mục tiêu:** Đo lường tốc độ suy luận tối đa và ghi nhận dung lượng VRAM chạm trần thực tế.

---

## 4. QUY TRÌNH THỰC HIỆN KHI ĐƯỢC PHÊ DUYỆT (STEP-BY-STEP EXECUTION)

```mermaid
flowchart TD
    A["1. Phê duyệt của Project Owner"] --> B["2. Cài đặt wheel llama-cpp-python CUDA"]
    B --> C["3. Tải checkpoint Qwen3.5-4B-Q8_0.gguf"]
    C --> D["4. Kích hoạt scripts/benchmark_qwen35_4b.py"]
    D --> E["5. Trích xuất chỉ số: VRAM, TTFT, Tokens/s, PlanValidator"]
    E --> F["6. Công bố kết quả tại reports/ml/BENCHMARK_RESULTS.json"]
```

### Bước 1: Chuẩn bị môi trường (Khi được duyệt)
```bash
# Cài đặt llama-cpp-python với tăng tốc CUDA (sử dụng prebuilt wheel cu12.x trên Windows)
pip install llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cu124
pip install psutil
```

### Bước 2: Tải trọng số GGUF Q8_0 (~4.4 GB)
```bash
# Tải tệp Q8_0 từ repository unsloth hoặc bartowski
huggingface-cli download unsloth/Qwen3.5-4B-GGUF Qwen3.5-4B-Q8_0.gguf --local-dir models/qwen35_4b_q8/
```

### Bước 3: Chạy script đo lường tự động
```bash
python scripts/benchmark_qwen35_4b.py --config configs/inference_qwen35_4b_q8.json
```

---

## 5. RÀNG BUỘC VÀ ĐIỀU KIỆN TIẾP NHẬN

1. Không được tự ý kích hoạt tải mô hình hoặc cài đặt thư viện trước khi có xác nhận chính thức từ Project Owner.
2. Nếu kết quả đo lường thực tế Kịch bản 1 cho thấy tốc độ $\ge 25\text{ tok/s}$ và VRAM $\le 4.2\text{ GB}$, cấu hình này sẽ lập tức được chọn làm **Runtime Chuẩn** cho DataMate trong cuộc thi.
