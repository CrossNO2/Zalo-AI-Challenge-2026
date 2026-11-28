# Dữ liệu pvt_011

File Excel của shop bán online: báo cáo đơn hàng xuất từ kênh người bán của sàn thương mại điện tử (mỗi dòng một SKU trong đơn, thông tin đơn lặp lại ở mọi dòng của đơn), sổ đơn ngoài sàn của chủ shop (mạng xã hội, bán tại shop). Đơn trên sàn và đơn ngoài sàn là hai nhóm đơn riêng; các file nối với nhau qua mã hàng (SKU).

## File
- `Order.all.20250501_20260920.xlsx` (xlsx)
- `SoDonNgoaiSan.xlsx` (xlsx)

## Cột trong `Order.all.20250501_20260920.xlsx`
- **Mã đơn hàng**: mã đơn
- **Ngày đặt hàng**: thời điểm đặt đơn (ngày giờ)
- **Trạng Thái Đơn Hàng**: trạng thái đơn
- **Phương thức thanh toán**: hình thức thanh toán của đơn
- **SKU phân loại hàng**: mã hàng
- **Tên sản phẩm**: tên sản phẩm (mẫu, chưa gồm màu, size)
- **Tên phân loại hàng**: phân loại hàng: màu,size
- **Giá gốc**: đơn giá
- **Người bán trợ giá**: tiền giảm của cả dòng
- **Số lượng**: số lượng
- **Tổng giá bán (sản phẩm)**: thành tiền sau giảm
- **Tổng giá trị đơn hàng (VND)**: tổng tiền hàng của cả đơn (lặp lại ở mọi dòng của đơn)
- **Mã giảm giá của Shop**: voucher shop của cả đơn
- **Phí vận chuyển mà người mua trả**: phí giao hàng
- **Tổng số tiền người mua thanh toán**: người mua trả cho cả đơn
- **Người Mua**: tên người mua (sàn che bớt)

## Cột trong `SoDonNgoaiSan.xlsx`
- **Thời gian**: thời điểm đặt đơn (ngày giờ)
- **Mã đơn**: mã đơn
- **Kênh**: kênh bán
- **Mã SP**: mã hàng
- **Tên hàng**: tên hàng
- **SL**: số lượng
- **Đơn giá**: đơn giá
- **Giảm**: tiền giảm của cả dòng
- **Thành tiền**: thành tiền sau giảm
- **Tiền hàng**: tổng tiền hàng của cả đơn
- **Giảm giá đơn**: giảm giá của cả đơn
- **Phí ship**: phí giao hàng
- **Khách trả**: khách trả cho cả đơn
- **Thanh toán**: hình thức thanh toán của đơn
- **Ghi chú**: ghi chú của đơn; đơn huỷ, khách trả hàng hoặc đang giao được ghi ở đây, không có cột trạng thái riêng

## Quy ước
- Dữ liệu có đến hết 20/09/2026.
- **Đơn trên sàn** (`Order.all.20250501_20260920.xlsx`): mỗi dòng một SKU của đơn. Thông tin đơn (**Mã đơn hàng**, **Ngày đặt hàng**, **Trạng Thái Đơn Hàng**, **Tổng giá trị đơn hàng (VND)**, **Mã giảm giá của Shop**, **Phí vận chuyển mà người mua trả**, **Tổng số tiền người mua thanh toán**) lặp lại ở mọi dòng của đơn.
- **Mặt hàng**: mỗi SKU là một mẫu, một màu, một size. Tên mặt hàng đầy đủ ghép **Tên sản phẩm**, màu và size, với **Tên phân loại hàng** ghi "màu,size" (vd "Áo thun basic" với "Đen,L" là mặt hàng "Áo thun basic - Đen - L"), trùng **Tên hàng** ở sổ ngoài sàn.
- **Người mua**: **Người Mua** bị sàn che bớt (vd "Ng***n A"), không dùng để nhận ra hay đếm khách.
- **Đơn ngoài sàn** (`SoDonNgoaiSan.xlsx`): đơn qua mạng xã hội và bán tại shop (**Kênh**), cùng cách ghi: mỗi dòng một mặt hàng, thông tin đơn lặp lại ở mọi dòng.
- **Định dạng** (**Khách trả**): tiền dạng "1tr2" là 1,2 triệu, tức 1.200.000đ (một chữ số sau "tr" là trăm nghìn), "3tr" là 3.000.000đ.
