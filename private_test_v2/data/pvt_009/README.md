# Dữ liệu pvt_009

Sổ đặt bánh của tiệm, một file Excel 2 sheet: sheet đơn đặt (mỗi dòng một bánh trong đơn, thông tin đơn lặp lại ở mọi dòng của đơn) và sheet danh mục bánh (giá lẻ, đóng gói). Hai sheet nối qua tên bánh.

## File
- `SoDatBanh.xlsx` (xlsx)

## Cột trong `SoDatBanh.xlsx`, sheet `Đơn đặt`
- **Phiếu đặt**: số phiếu đặt
- **Ngày đặt**: ngày đặt
- **Ngày giao**: ngày giao hoặc khách lấy bánh (trống: đơn huỷ hoặc chưa giao)
- **Khách đặt**: khách đặt (khách lẻ nếu không lưu tên)
- **Bánh**: tên bánh
- **Cỡ**: đơn vị bán của dòng (cái, hộp...)
- **SL**: số lượng
- **Giá**: đơn giá
- **Thành tiền**: thành tiền của dòng
- **Tổng đơn**: tổng tiền cả đơn, gồm phí giao, sau giảm giá (lặp lại ở mọi dòng của đơn)
- **Tiền cọc**: số khách trả trước ngày giao (lặp lại ở mọi dòng của đơn)
- **Còn lại**: số còn phải trả sau tiền cọc (trống: đơn huỷ)
- **Ghi chú**: ghi chú của đơn; đơn huỷ hoặc đang giao được ghi ở đây, không có cột trạng thái riêng

## Cột trong `SoDatBanh.xlsx`, sheet `Danh mục bánh`
- **Mã bánh**: mã bánh
- **Tên bánh**: tên bánh
- **Loại bánh**: loại bánh
- **Đơn vị lẻ**: đơn vị lẻ
- **Giá lẻ**: giá lẻ hiện tại (theo đơn vị lẻ)
- **Đóng gói**: đóng gói (trống: chỉ bán lẻ)
- **Số lẻ/gói**: số đơn vị lẻ trong một gói
- **Giá gói**: giá một gói

## Quy ước
- Dữ liệu có đến hết 11/05/2026.
- **Đơn**: **Tổng đơn**, **Tiền cọc**, **Còn lại** là số của cả đơn, lặp lại ở mọi dòng.
- **Cọc**: **Tiền cọc** là tiền khách trả trước **Ngày giao** (chuyển khoản trả trước, hoặc cọc một phần); **Còn lại** là số còn phải trả sau tiền cọc. Đơn mua tại tiệm lấy ngay: **Ngày giao** trùng **Ngày đặt**, không cọc.
- **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở `SoDatBanh.xlsx`.
