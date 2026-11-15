# TÀI LIỆU ĐẶC TẢ KHUNG THẨM ĐỊNH MÔ HÌNH — PHASE O
## (DATAMATE MODEL EVALUATION SPECIFICATION)

**Tác giả:** ML Evaluation & Metrics Specialist  
**Phiên bản:** v1.0  
**Ngày ban hành:** 02/11/2026  

---

## 1. MỤC TIÊU VÀ NGUYÊN TẮC
1. Độc lập hoàn toàn với tập huấn luyện SFT (`train_sft.jsonl`) và tập xác thực phân tầng (`validation_sft.jsonl`).
2. Đo lường chính xác ba tầng chất lượng:
   - **Tầng cấu trúc (Structural):** JSON parse rate, Tier 1 Schema validity, Tier 2 Business context validity.
   - **Tầng ngữ nghĩa (Semantic):** Intent accuracy, Target type accuracy, Time window match rate, Ranking criteria match rate, Filter Precision/Recall/F1.
   - **Tầng an toàn nghiệp vụ (Business Safety):** Unanswerable detection precision, recall, and F1.
3. Không tự nhận các mẫu đánh giá thử nghiệm là chân lý con người (Human Approved). Toàn bộ 75 câu hỏi được dán nhãn minh bạch `PROVISIONAL_NOT_HUMAN_APPROVED`.

---

## 2. DANH MỤC CHỈ SỐ ĐO LƯỜNG (METRIC SUITE)

| Chỉ số | Phân loại | Công thức tính | Ngưỡng chấp nhận (Gate) |
|:---|:---|:---|:---:|
| **JSON Parse Rate** | Cấu trúc | $\frac{N_{parse\_ok}}{N_{total}} \times 100$ | $\ge 98.0\%$ |
| **Tier 1 Schema Valid** | Cấu trúc | $\frac{N_{schema\_valid}}{N_{parse\_ok}} \times 100$ | $\ge 95.0\%$ |
| **Tier 2 Context Valid** | Cấu trúc | $\frac{N_{context\_valid}}{N_{schema\_valid}} \times 100$ | $\ge 90.0\%$ |
| **Intent Accuracy** | Ngữ nghĩa | $\frac{N_{intent\_match}}{N_{valid}} \times 100$ | $\ge 85.0\%$ |
| **Filter F1-Score** | Ngữ nghĩa | $2 \times \frac{P_{filter} \times R_{filter}}{P_{filter} + R_{filter}}$ | $\ge 0.80$ |
| **Unanswerable F1** | An toàn | $2 \times \frac{P_{unans} \times R_{unans}}{P_{unans} + R_{unans}}$ | $\ge 0.80$ |

---

## 3. CƠ CHẾ THỰC THI (EXECUTION HARNESS)
- Module: `src.eval.evaluator.PlanEvaluator`
- Tích hợp kiểm tra 2 tầng cùng `src.validator.PlanValidator`.
- Sinh báo cáo JSON và bảng tổng hợp Markdown sau mỗi chu kỳ kiểm thử.
