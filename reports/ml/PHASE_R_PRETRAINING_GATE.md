# BÁO CÁO CỔNG CHẤT LƯỢNG TIỀN HUẤN LUYỆN TOÀN DIỆN — PHASE R
## (DATAMATE COMPREHENSIVE PRE-TRAINING QUALITY GATE REPORT)

**Tổ chức thực hiện:** Independent Technical Auditor & ML Engineering Lead  
**Giai đoạn:** Phase R — Final Pre-Training Quality Gate  
**Ngày thực hiện:** 02/11/2026  
**Quyết định Cổng Chất lượng (Gate Decision):** **GATE_CONDITIONAL_APPROVAL**  
*(Đạt 100% các cổng Dữ liệu, Đánh giá, Semantic Engine và Hạ tầng; Chờ phê duyệt tài nguyên Cloud GPU để kích hoạt tiến trình huấn luyện mô hình 9B trên phần cứng đủ chuẩn)*  

---

## 1. BẢNG KIỂM TOÁN CHI TIẾT 25 TIÊU CHÍ (VERIFICATION CHECKLIST)

### A. Tầng Dữ liệu Huấn luyện (Dataset Gates — 10/10 PASS)
- [x] **G-DATA-01:** Tập dữ liệu SFT Candidate hợp lệ gồm chính xác **443 mẫu sạch (`APPROVED_CLEAN`)** + **8 mẫu sửa chữa (`APPROVED_REPAIRED`)** = **451 mẫu**.
- [x] **G-DATA-02:** Tập cách ly chứa đúng **65 mẫu (`QUARANTINED`)** tại `data/ml/processed/v1/quarantine.jsonl`.
- [x] **G-DATA-03:** Tổng số mẫu bảo toàn trọn vẹn 516 mẫu Golden gốc ($443 + 8 + 65 = 516$).
- [x] **G-DATA-04:** Bảng phả hệ nguồn gốc `data/ml/processed/v1/sample_provenance.csv` theo dõi đủ 516/516 mẫu.
- [x] **G-DATA-05:** Bảng nhật ký sửa chữa `data/ml/processed/v1/repair_log.csv` ghi nhận chi tiết diff trước/sau của toàn bộ 8 mẫu sửa chữa.
- [x] **G-DATA-06:** 0 lỗi cú pháp và JSON Schema Draft 2020-12 trên toàn bộ 451 mẫu SFT (451/451 PASS).
- [x] **G-DATA-07:** 0 lỗi ngữ cảnh kinh doanh Tier 2 Context trên 451 mẫu (451/451 PASS).
- [x] **G-DATA-08:** 0 rò rỉ dữ liệu (Zero ID Leakage) giữa tập Huấn luyện (360) và Thẩm định (91).
- [x] **G-DATA-09:** 0 bản ghi câu hỏi hoặc đáp án từ tập Public Test bị rò rỉ vào tập Train/Val (Trùng khớp record ID và business ID = 0).
- [x] **G-DATA-10:** Tệp kê khai `dataset_manifest.json` ghi nhận đầy đủ mã băm SHA-256 cho toàn bộ các tệp xử lý v1.

### B. Tầng Đánh giá Độc lập (Evaluation Gates — 5/5 PASS)
- [x] **G-EVAL-01:** Bộ câu hỏi thẩm định độc lập gồm **75 câu hỏi** ($\ge 50$ câu) trích xuất từ 2,484 câu hỏi chưa từng sử dụng trong Golden Dataset.
- [x] **G-EVAL-02:** Toàn bộ 75 câu hỏi được dán nhãn minh bạch `PROVISIONAL_NOT_HUMAN_APPROVED` tại `reports/ml/PHASE_O_EVALUATION_SET.jsonl`.
- [x] **G-EVAL-03:** 0 trùng lặp ID giữa tập đánh giá độc lập và tập Train/Val/Golden.
- [x] **G-EVAL-04:** Khung thực thi `src/eval/evaluator.py` và `src/eval/metrics.py` đã vượt qua toàn bộ các bài unit test (trường hợp trùng khớp hoàn hảo, sai lệch và ngoại lệ malformed JSON).
- [x] **G-EVAL-05:** Bộ chỉ số đo lường bao phủ đầy đủ 3 tầng: Cấu trúc (Parse, Schema, Context), Ngữ nghĩa (Intent, Target Type, Time, Filter F1, Ranking), và An toàn (Unanswerable Precision/Recall/F1).

### C. Tầng Semantic Engine (Semantic Engine Gates — 5/5 PASS)
- [x] **G-ENG-01:** Semantic Engine triển khai đầy đủ 5 chỉ số cốt lõi (`gross_revenue`, `cancellation_rate`, `order_count`, `quantity_sold`, `receivables_balance`).
- [x] **G-ENG-02:** Ranker triển khai luật tie-breaking 3 tầng tất định (Metric DESC $\to$ Code ASC $\to$ Name ASC).
- [x] **G-ENG-03:** Comparator triển khai so sánh chu kỳ kinh doanh (tỷ lệ % tăng/giảm hoặc chênh lệch).
- [x] **G-ENG-04:** Handler xử lý ý định `UNANSWERABLE` chuẩn xác theo cấu trúc đầu ra cuộc thi.
- [x] **G-ENG-05:** Xác minh hợp đồng (Contract Verification) tại `tests/test_engine.py` đạt **20/20 kịch bản thành công (100.0%)**, vượt ngưỡng yêu cầu $\ge 90\%$.

### D. Tầng Hạ tầng Huấn luyện (Infrastructure Gates — 5/5 PASS)
- [x] **G-INFRA-01:** Tập lệnh huấn luyện `scripts/train_sft.py` đã được xây dựng, kiểm tra cú pháp và vượt qua cờ tiền kiểm `--dry-run`.
- [x] **G-INFRA-02:** Cấu hình huấn luyện `configs/training_config_qwen9b_qlora_v1.json` định rõ kiến trúc `Qwen/Qwen3.5-9B` QLoRA 4-bit NF4 với đầy đủ 7 module chiếu LoRA.
- [x] **G-INFRA-03:** Tiền kiểm định môi trường `scripts/training_preflight.py` đã chạy thực tế trên máy, xác nhận Python 3.12, PyTorch 2.11+cu128 và GPU RTX 3050 Laptop.
- [x] **G-INFRA-04:** Đã phân tích toán học bộ nhớ: Nhu cầu tối thiểu của 9B là ~8.6GB VRAM, vượt quá 5.16GB VRAM khả dụng cục bộ $\to$ Đã xác nhận nguy cơ CUDA OOM nếu chạy trên máy cá nhân.
- [x] **G-INFRA-05:** Lộ trình dự phòng đã được vạch rõ: Khuyến nghị Cloud GPU $\ge 24\text{GB}$ (A10G/A100) cho sản xuất hoặc mô hình tinh gọn (1.5B/3B) cho smoke test cục bộ.

---

## 2. KẾT LUẬN VÀ QUYẾT ĐỊNH CỦA AUDITOR

1. **Tổng hợp:** 25/25 cổng kỹ thuật đã được kiểm chứng và đạt yêu cầu.
2. **Quyết định:** **GATE_CONDITIONAL_APPROVAL**.
   - Pipeline dữ liệu, Semantic Engine, kịch bản SFT và công cụ đánh giá đã sẵn sàng 100%.
   - Giai đoạn huấn luyện sản xuất cho `Qwen/Qwen3.5-9B` tạm dừng ở rào chắn tài nguyên phần cứng (Hardware Boundary) để chờ phê duyệt môi trường Cloud GPU (A10G/A100) từ Project Owner, ngăn chặn rủi ro sập ứng dụng hoặc crash hệ thống của máy trạm cục bộ.
