# Dữ liệu pvt_012

File Excel của shop bán online: báo cáo đơn hàng xuất từ kênh người bán của sàn thương mại điện tử (mỗi dòng một SKU trong đơn, thông tin đơn lặp lại ở mọi dòng của đơn), sổ đơn ngoài sàn của chủ shop (mạng xã hội, bán tại shop), và báo cáo thu nhập của sàn (nối với đơn trên sàn qua mã đơn hàng). Đơn trên sàn và đơn ngoài sàn là hai nhóm đơn riêng; các file nối với nhau qua mã hàng (SKU).

Dữ liệu bán hàng xuất theo tháng, mỗi tháng một file (tách theo tháng, không theo năm): từ `Order.all.20250601_20250630.xlsx` đến `Order.all.20260801_20260825.xlsx` (15 file), các tháng cùng cột; tên file ghi kỳ của file (ngày đầu_ngày cuối tháng, dạng năm tháng ngày; tháng đầu, tháng cuối tính từ / đến ngày có dữ liệu); mỗi file có sheet `Order.all`.

## File
- `Order.all.<ngày đầu>_<ngày cuối>.xlsx` (xlsx)
- `SoDonNgoaiSan.xlsx` (xlsx)
- `SaoKeThanhToan.20250601_20260825.xlsx` (xlsx)
- `VoucherSan.20250601_20260825.xlsx` (xlsx)
- `TonKho.xlsx` (xlsx)

## Quy ước
- Dữ liệu có đến hết 25/08/2026.
- **Tồn kho**: **Tồn cuối** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản.
- **Đơn trên sàn** (`Order.all.<ngày đầu>_<ngày cuối>.xlsx`): mỗi dòng một SKU của đơn. Thông tin đơn (**Mã đơn hàng**, **Ngày đặt hàng**, **Trạng Thái Đơn Hàng**, **Tổng giá trị đơn hàng (VND)**, **Mã giảm giá của Shop**, **Phí vận chuyển mà người mua trả**, **Tổng số tiền người mua thanh toán**) lặp lại ở mọi dòng của đơn.
- **Mặt hàng**: mỗi SKU là một mẫu, một màu, một size. Tên mặt hàng đầy đủ ghép **Tên sản phẩm**, màu và size, với **Tên phân loại hàng** ghi "màu,size" (vd "Áo thun basic" với "Đen,L" là mặt hàng "Áo thun basic - Đen - L"), trùng **Tên hàng** ở sổ ngoài sàn.
- **Người mua**: **Người Mua** bị sàn che bớt (vd "Ng***n A"), không dùng để nhận ra hay đếm khách.
- **Đơn ngoài sàn** (`SoDonNgoaiSan.xlsx`): đơn qua mạng xã hội và bán tại shop (**Kênh**), cùng cách ghi: mỗi dòng một mặt hàng, thông tin đơn lặp lại ở mọi dòng.
- **Sao kê thanh toán** (`SaoKeThanhToan.20250601_20260825.xlsx`): các đơn trên sàn đã được sàn trả tiền; mỗi đơn nhiều dòng, mỗi dòng một **Khoản mục**: doanh thu sản phẩm của đơn (số dương), mã ưu đãi do shop chịu và các loại phí sàn (số âm, khoản sàn trừ). **Ngày thanh toán** là ngày tiền về; đơn chưa được trả (đang giao, giao gần ngày cuối dữ liệu) chưa có trong file. File chia theo kỳ thanh toán trong tháng (ngày 1–7, 8–14, 15–21, 22–cuối tháng).
- **Voucher sàn tài trợ** (`VoucherSan.20250601_20260825.xlsx`): voucher do sàn tài trợ của các đơn trong sao kê, nối qua **Mã đơn hàng**; sàn chịu, không trừ vào tiền shop.
