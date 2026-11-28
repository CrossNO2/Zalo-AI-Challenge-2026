# Dữ liệu pvt_014

File chấm công, lương của phòng hành chính công ty nhỏ, một workbook Excel, mỗi bảng một sheet: chấm công, bảng lương, nghỉ phép, lịch ca, danh mục ca. Bảng chấm công là bảng ngang: mỗi nhân viên mỗi tháng 2 dòng (Vào, Ra), cột 1–31 là ngày. Bảng lương có header gộp 2 dòng (nhóm cột ở dòng trên).

## File
- `TongHop_NhanSu_2026.xlsx` (xlsx)

## Cột trong `TongHop_NhanSu_2026.xlsx`, sheet `Chấm công`
- **Mã NV**: mã nhân viên
- **Họ và tên**: họ tên nhân viên
- **Bộ phận**: bộ phận
- **Tháng**: tháng (ghi ngày 1 của tháng)
- **Vào/Ra**: Vào: dòng giờ vào, Ra: dòng giờ ra
- **1** … **31**: ngày 1–31 của tháng: HH:MM giờ quẹt, P nghỉ có phép, K nghỉ không phép, trống: không có ca

## Cột trong `TongHop_NhanSu_2026.xlsx`, sheet `Bảng lương`
- **Mã NV**: mã nhân viên
- **Họ và tên**: họ tên nhân viên
- **Bộ phận**: bộ phận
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

## Cột trong `TongHop_NhanSu_2026.xlsx`, sheet `Nghỉ phép`
- **Mã NV**: mã nhân viên
- **Họ tên**: họ tên nhân viên
- **Bộ phận**: bộ phận
- **Từ ngày**: từ ngày
- **Đến ngày**: đến ngày
- **Loại nghỉ**: loại nghỉ
- **Duyệt**: đơn đã duyệt hay không

## Cột trong `TongHop_NhanSu_2026.xlsx`, sheet `Lịch ca`
- **Ngày**: ngày có ca
- **Mã NV**: mã nhân viên
- **Mã ca**: mã ca

## Cột trong `TongHop_NhanSu_2026.xlsx`, sheet `Ca làm việc`
- **Mã ca**: mã ca
- **Tên ca**: tên ca
- **Giờ vào**: giờ bắt đầu ca (HH:MM)
- **Giờ ra**: giờ kết thúc ca (HH:MM)
- **Phút ân hạn**: số phút ân hạn

## Quy ước
- Dữ liệu có đến hết 31/08/2026.
- **Chấm công**: ô HH:MM là giờ quẹt (dòng Vào: giờ vào, dòng Ra: giờ ra); P nghỉ có phép (đơn nghỉ đã duyệt), K nghỉ không phép (không có đơn hoặc đơn không duyệt), ô trống: không có ca (nghỉ theo lịch). P, K ghi ở cả hai dòng.
- **Đi trễ**: ca của từng ngày tra ở lịch ca.
- **Lương**: các khoản đã tính sẵn (thuế, bảo hiểm đọc theo cột, không tính lại).
