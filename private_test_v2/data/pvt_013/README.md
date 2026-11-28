# Dữ liệu pvt_013

Bảng lương của công ty nhỏ, một file CSV phẳng: mỗi dòng một nhân viên trong một tháng, các khoản đã tính sẵn.

## File
- `BangLuong_2026.csv` (csv)

## Cột trong `BangLuong_2026.csv`
- **Mã NV**: mã nhân viên
- **Họ tên**: họ tên nhân viên
- **Phòng ban**: bộ phận
- **Tháng**: tháng (ghi ngày 1 của tháng)
- **Lương CB**: lương cơ bản tháng
- **Ngày công chuẩn**: ngày công chuẩn (số ngày có ca)
- **Ngày công thực**: ngày công thực
- **Giờ OT**: giờ tăng ca
- **Tiền OT**: tiền tăng ca
- **Phụ cấp**: phụ cấp
- **Trừ nghỉ không phép**: trừ nghỉ không phép
- **Tổng thu nhập**: tổng thu nhập (lương gộp, trước khấu trừ)
- **Trừ đi trễ**: trừ đi trễ
- **BH NV đóng**: bảo hiểm nhân viên đóng
- **Thuế TNCN**: thuế thu nhập cá nhân
- **Tạm ứng**: tạm ứng
- **Thực lĩnh**: thực lĩnh

## Quy ước
- Dữ liệu có đến hết 31/08/2026.
- **Lương**: các khoản đã tính sẵn (thuế, bảo hiểm đọc theo cột, không tính lại).
- **Định dạng** (**Lương CB**, **Phụ cấp**, **Tạm ứng**): tiền dạng "1tr2" là 1,2 triệu, tức 1.200.000đ (một chữ số sau "tr" là trăm nghìn), "3tr" là 3.000.000đ.
