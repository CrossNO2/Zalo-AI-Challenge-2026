# BÁO CÁO TIẾN ĐỘ DATAMATE: BASELINE 0.071

**Trạng thái:** baseline 0.071. Hôm nay không nộp thêm (còn 2 lượt, giữ lại).
**Dành cho:** thảo luận với Gemini 4 Argon và Claude.

## 1. Tóm tắt

- Điểm Portal hiện tại: **0.071** (BASELINE_PORTAL_071, từ cand_dev007_NAME2_on067).
- Chuỗi tăng trong ngày, đã xác nhận trên Portal: 0.061 → 0.067 (+0.006, đổi 3 câu dev_007) → 0.071 (+0.004, đổi 2 câu dev_007). Mỗi câu đổi sai→đúng cho +2, khớp toàn bộ số liệu.
- **Breakout** (định nghĩa của team): delta ≥ +0.100, tức điểm ≥ 0.171. Các nhóm đã xác minh hiện chỉ có 2 đến 5 câu, nên chưa nhóm nào đủ lớn.
- Ước lượng (suy từ điểm, không phải số Portal công bố): khoảng 83 đúng, 12 sai, 905 abstain.

## 2. Lịch sử điểm Portal

| Bản | Điểm | Hash / nguồn | Ghi chú |
|---|---|---|---|
| V3.0 (sub #5) | 0.045 | c8bf674c... | 115 câu |
| V3.0 (sub #4) | 0.026 | ảnh chụp Portal | "4th try" |
| V3.1 | 0.052 | 9f872af5... | Prune 27 câu, sửa dev_009 |
| 0.061 | 0.061 | 59DE94DC... | 95 câu. File v3_2_ultimate, cùng nội dung với "V3.3" trong báo cáo cũ |
| 0.067 | 0.067 | BE020FED... | +3 câu dev_007 |
| 0.071 | 0.071 | chưa ghi hash | +2 câu dev_007 |
| V2.0 đến V2.6 | 0.020 đến 0.116 | báo cáo ban đầu | Chưa đối chiếu. V2.6 có thể là điểm nội bộ |

**Lưu ý đặt tên:** `submissions\v3_2\` (88 câu) KHÔNG phải bản đã nộp. Bản 0.061 là `v3_2_ultimate`. Cần chốt lại tên chính thức.

## 3. Đã xác minh bằng raw data và rulebook

| Khẳng định | Bằng chứng | Trạng thái |
|---|---|---|
| Ngày dạng serial dev_007 (ví dụ 46122 = 10/04/2026) khớp Giờ bán | 39.898 dòng serial. 120.451 dòng có cả hai cột, lệch 0 | Đã xác minh |
| Ngày serial dev_006 (don_hang.NgayLap) khớp ThoiGianLap | 18.852 / 37.833 dòng, khớp 100% | Đã xác minh |
| Mỗi mặt hàng dev_007 có đúng một mã | Sụn gà rang muối = SP0015, Trứng chiên thịt bằm = SP0035. Không thiếu mã vạch | Đã xác minh |
| Dòng trùng dev_007 là lỗi xuất file (rulebook mục 8) | 1.381 dòng thừa thuộc 1.360 bill. Tổng Thành tiền khớp header Tổng tiền hàng 1.360/1.360 khi bỏ trùng, 0/1.360 khi giữ | Đã xác minh |
| dev_006 có trạng thái khớp rulebook, không trùng hoá đơn | completed, cancelled, returned, shipping. Không trùng MaHoaDon | Đã xác minh |
| 5 câu doanh thu dev_006 và 4 câu đếm dev_006 tái tạo được baseline | completed + ThoiGianLap; đếm đơn huỷ, 7 ngày, ngưỡng | Đã xác minh nội bộ |
| 5 câu đã thay đổi trong 0.067 và 0.071 | Đã xác nhận bằng tăng điểm Portal | Portal (tổng) |

## 4. Đã làm nhưng chưa xác minh hoặc bị bác bỏ

- **Qwen3.5-4B QLoRA:** adapter đã train (eval loss 0.1865). Holdout 91 câu cho JSON 100%, intent 96.7%, metric 96.7%, nhưng chỉ đo parser so với plan vàng. Không có đáp án end-to-end. Chưa đưa vào đường trả lời. Chưa có điểm dương nào.
- **Holdout không sạch hoàn toàn:** cả 91 câu có id nằm trong 3.000 câu train. 18/91 câu có chuỗi trùng với train. 28 business (biz_1xx) không có store contract, và engine v2 không chạy được trên chúng.
- **V3.4 và V3.5:** V3.5 là bản byte-identical với V3.4 (hash c091382b...), vì hàm generate_safe_candidate chỉ copy. "Δ=0" và "zero regression" không có ý nghĩa. Không nộp.
- **Dry-run engine v4 (1.000 câu):** trả lời 36 câu (dev_006: 14, dev_007: 15, dev_009: 7). So với baseline: 6 giống, 8 xung đột (giữ baseline), 22 câu mới (đã chặn hoặc chờ đọc tay), 81 câu baseline mà engine bỏ. Sau guard v2, không câu mới nào được thêm.
- **Lỗi router đã xác định:** đếm đơn huỷ vào T02; ngày đỉnh vào T01; câu đếm số lượng (lon, viên) vào T01; bỏ qua ngưỡng ("từ X đồng trở lên"); AOV dev_007 chưa xác minh.

## 5. Rủi ro nằm sẵn trong baseline 0.071 (95 câu)

- **5 câu dev_006 theo sản phẩm** đang trả lời nhưng chưa kiểm tra bằng chi_tiet_don: q_4807f35b3b8c, q_6cb40ee1f329, q_6dc8a5070da6, q_f20f4f3ec923, q_f264ab49a2c8.
- **2 câu lọc theo nhân viên** chưa xác minh: q_f9912ee059c9, q_3b70619cf8cc.
- **Nhóm dev_009 (3 câu dedup GiaTriHang)** từ giai đoạn trước nằm trong 0.061 nhưng chưa xác minh độc lập từng câu.
- **Ước lượng 12 câu sai trong 95:** chưa biết câu nào. Nếu tìm được, đổi sang abstain là +1 mỗi câu, không cần đáp án mới.
- **dev_007 có 616 dòng có tiền nhưng không có Mã bill:** chưa giải thích.

## 6. Phạm vi chưa kiểm tra

- **Các store xlsx** (dev_001, 002, 003, 004, 005, 008, 011, 012, 013, 014): chưa đọc được. Thiếu openpyxl ở cả Python hệ thống và .venv, và chưa được duyệt cài. Chưa biết có cột serial hay mã hàng không.
- **dev_009, dev_010 (csv):** không có serial trong cột ngày. Trùng dòng và mã hàng chưa kiểm.
- **dev_006:** đã kiểm ngày, trạng thái, trùng hoá đơn. Chưa kiểm tên và mã hàng trong chi_tiet_don.

## 7. Bộ kiểm tra bắt buộc trước khi đổi bất kỳ câu nào của một store

1. **Ngày:** có cột serial không? Có cột giờ để đối chiếu không? Khớp 100%?
2. **Tên/mã:** mỗi mặt hàng có đúng một mã?
3. **Trùng dòng:** áp dụng rulebook mục 8, kiểm tra bằng header Tổng tiền hàng nếu có.
4. **Trạng thái:** ánh xạ về bốn trạng thái của rulebook.
5. **Tái tạo baseline:** nếu câu đã nằm trong 0.071, tái tạo bằng cách mới và phải khớp trước khi đổi.

## 8. Đề xuất để thảo luận (chưa chốt)

- **A. Audit 95 câu hiện tại bằng bộ kiểm tra trên.** Câu nào không pass → abstain. Mỗi câu sai chuyển thành abstain là +1. Rủi ro: abstain nhầm câu đúng (−1). Cần ngưỡng quyết định.
- **B. Đếm abstain theo store × template** trong inventory 1.000 câu, để tìm nhóm lớn. Breakout cần một nhóm có khoảng 20 câu đã xác minh trở lên.
- **C. Đọc xlsx bằng thư viện chuẩn** (zipfile + xml) thay vì cài openpyxl. Nếu được duyệt cài thì dùng openpyxl.
- **D. Qwen:** bỏ khỏi đường trả lời cho đến khi có engine end-to-end, hay giữ làm parser gợi ý?
- **E. Chốt tên file và ghi hash cho mọi bản nộp.**

**Câu hỏi cụ thể:**
- **Argon:** nhóm nào có khả năng đạt 20 câu đã xác minh? Ngưỡng breakout +0.100 có hợp lý không, hay nên chia mục tiêu khác?
- **Gemini:** có thể chạy đếm B và đọc xlsx (C) không?
- **Claude:** rủi ro của đề xuất A, và cách đặt ngưỡng abstain.

## 9. File liên quan

- `submissions\BASELINE_PORTAL_071.jsonl`: cần xác nhận đã khóa chỉ đọc. Nếu chưa, chạy lại lệnh khóa trước đó.
- `submissions\BASELINE_PORTAL_067.jsonl`, `submissions\BASELINE_PORTAL_061.jsonl`: chỉ đọc.
- `reports\candidates_review\cand_dev007_DATE_final.jsonl`: đã nộp, 0.067.
- `reports\candidates_review\cand_dev007_NAME2_on067.jsonl`: đã nộp, 0.071.
- `reports\candidates_review\cand_dev007_NAME_dedup.jsonl`: không nộp, nền 0.061, đã thay.
- `reports\recon_dev007\`, `reports\dry_run_1000\`: kết quả kiểm tra.
- `scripts\`: các script kiểm tra, không ghi vào submissions.
- `experiments\overnight_autonomous_qlora\`: Qwen. Không dùng cho candidate.