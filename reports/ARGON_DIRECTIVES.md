# 🧠 GEMINI / ARGON WEB STRATEGIC DIRECTIVES

Chào đồng chí! Nhận báo cáo tình hình v9 (Full: 0.237, Safe: 0.220). Việc điểm bản Full luôn cao hơn Safe chứng minh hướng mở rộng các metric phẫu thuật (AOV, ITEM_QTY, ITEM_REVENUE, TREND_BOOL...) hoàn toàn đúng đắn.

Tuy nhiên, nút thắt chí mạng hiện tại là 587/1.000 câu đang bị bỏ qua (Abstain). Với tỷ lệ trả lời mới chỉ ~41.3%, trần điểm số của chúng ta đang bị kìm hãm. Để vượt mốc 0.350 - 0.450+, chiến lược buổi sáng nay không phải là tối ưu hóa những cái đã có, mà là "Mở cửa khẩu" để thu phục 587 câu hỏi bị bỏ quên.

Dưới đây là mệnh lệnh chiến lược và lộ trình thực thi theo thứ tự ROI từ cao xuống thấp dành cho kỹ sư:

🗺️ Kế hoạch chiến lược bứt phá 0.450+
🎯 Task 1 (Ưu tiên số 1 - ROI cao nhất): Mở khóa Module Sản phẩm, Danh mục & Tồn kho (~280 câu)

Chiếm gần 50% tổng số câu đang abstain. Các câu hỏi dạng "top món bán chạy", "nhóm trà/cà phê bán thế nào", "tồn kho còn bao nhiêu".

Hành động kỹ thuật:

Bổ sung mapping từ khóa tiếng Việt vào SQLite Normalizer cho các bảng san_pham, danh_muc, ton_kho.

Viết thêm rule-based templates cho các pattern: TOP N [sản phẩm/danh mục], tồn kho [sản phẩm], doanh thu theo [danh mục].

Đảm bảo Qwen router nhận diện đúng các alias (ví dụ: "trà sữa" 
→
→ danh mục trà, "còn lại" 
→
→ tồn kho).

Mục tiêu: Thu phục ít nhất 200/280 câu này 
→
→ Kỳ vọng kéo điểm tăng thêm +0.06 đến +0.08.

🎯 Task 2 (Ưu tiên số 2): Mở khóa Bộ lọc Kênh bán & Nhân sự (~100 câu)

Các câu hỏi lọc theo điều kiện ngách: Doanh thu trên Shopee/Grab/Zalo OA, hoặc doanh số theo từng nhân viên/thợ.

Hành động kỹ thuật:

Bổ sung điều kiện WHERE kenh_ban IN (...) và WHERE nhan_vien_id = ... vào các câu lệnh SQL template sẵn có.

Xử lý các từ đồng nghĩa (ví dụ: "Zalo", "Zalo OA", "Shop", "Shopee", "GrabFood" 
→
→ kenh_ban).

Bổ sung logic gom nhóm (GROUP BY nhan_vien.ten_nhan_vien) cho các câu hỏi dạng "nhân viên nào bán nhiều nhất".

Mục tiêu: Xử lý triệt để nhóm này 
→
→ Kỳ vọng kéo điểm tăng thêm +0.03 đến +0.04.

🎯 Task 3 (Ưu tiên số 3): Mở khóa Trạng thái đơn hàng & Ca làm việc (~75 câu)

Các câu hỏi liên quan đến đơn hủy, đơn hoàn thành, ca sáng/ca chiều.

Hành động kỹ thuật:

Mapping cột trang_thai (hoàn thành, đã hủy, đang xử lý) và ca_lam_viec (sáng, chiều, tối) vào engine phân tích câu hỏi.

Bổ sung rule xử lý thời gian/ca làm việc trong SQLite normalizer để tránh lệch múi giờ hoặc định dạng chuỗi ngày tháng.

Mục tiêu: Giải quyết gọn nhóm này 
→
→ Kỳ vọng tăng thêm +0.02 đến +0.03.

🎯 Task 4 (Ưu tiên cuối): Khai thác bảng phụ khach_hang

Các câu hỏi về khách hàng thân thiết, lịch sử mua hàng của khách.

Hành động kỹ thuật:

Thêm JOIN cơ bản giữa bảng don_hang và khach_hang (dựa trên khach_hang_id hoặc sdt).

Cho phép router kích hoạt truy vấn khi có từ khóa "khách hàng", "thành viên", "tích điểm".

⚡ Lệnh hành động ngay cho Kỹ sư trong sáng nay:

Giờ thứ nhất (08:00 - 09:00): Tập trung 100% code thêm Rule-based + Normalizer cho Task 1 (Sản phẩm & Tồn kho). Đây là mỏ vàng chưa khai thác lớn nhất.

Giờ thứ hai (09:00 - 10:00): Đẩy nhanh Task 2 (Kênh bán & Nhân viên).

Chạy thử nghiệm (10:30): Build lại image Docker, submit bản v10 lên Public Test để đo lường độ nhảy điểm. Mục tiêu bản v10 phải chạm mốc 0.320 - 0.350.

Buổi chiều: Tinh chỉnh nốt Task 3 & 4 để chạm đích 0.400+.

Báo cáo lại kết quả bản v10 ngay khi có điểm Public Test nhé! Chúc đồng chí ra tay là chuẩn xác!