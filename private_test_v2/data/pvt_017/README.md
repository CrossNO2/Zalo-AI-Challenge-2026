# Dữ liệu pvt_017

Sổ thu tiền phòng trọ của chủ nhà: file danh sách người thuê phòng (mọi lượt thuê, cả khách đã trả phòng) và file sổ thu tiền mỗi tháng một sheet: mỗi sheet là hoá đơn của một tháng (sheet `T9.2025` là hoá đơn tháng 9/2025, thu trong tháng 10/2025), mỗi dòng một phòng (phòng trống vẫn có dòng, ô tên để trống). Dòng chữ đầu mỗi sheet tháng ghi đơn giá điện, nước của tháng đó và hạn đóng tiền. Tiền của tháng nào thu vào tháng sau (hạn đóng là một ngày của tháng sau); khách trả phòng đóng ngay ngày trả phòng. Sổ không ghi tiền điện, tiền nước, tổng phải thu. Nợ cũ là phần chênh của tháng trước chuyển sang tháng sau.

## File
- `SoThuTien_2025-2026.xlsx` (xlsx)
- `DS_phong.xlsx` (xlsx)

## Cột trong `SoThuTien_2025-2026.xlsx`
- **Phòng**: mã phòng
- **Tên**: người thuê (trống: phòng trống cả tháng)
- **Điện cũ**: chỉ số điện đầu tháng
- **Điện mới**: chỉ số điện cuối tháng
- **Nước cũ**: chỉ số nước đầu tháng (khối)
- **Nước mới**: chỉ số nước cuối tháng (khối)
- **Tiền phòng**: tiền phòng tháng đó (đồng; trọn tháng cả tháng khách vào, trả phòng)
- **Rác+wifi**: tiền rác và wifi (đồng)
- **Gửi xe**: tiền gửi xe (đồng)
- **Nợ cũ**: nợ cũ chuyển từ tháng trước (đồng)
- **Đã thu**: số tiền đã thu cho hoá đơn tháng đó (đồng)
- **Ngày thu**: ngày thu tiền cho hoá đơn tháng đó
- **Ghi chú**: ghi chú

## Cột trong `DS_phong.xlsx`, sheet `DS phòng`
- **Phòng**: mã phòng
- **Người thuê**: họ tên người thuê
- **SĐT**: số điện thoại người thuê
- **Ngày vào ở**: ngày vào ở
- **Giá thuê**: giá thuê một tháng (đồng)
- **Tiền cọc**: tiền cọc đã nhận (đồng)
- **Ghi chú**: ghi chú; khách đã trả phòng ghi "Đã trả phòng" kèm ngày trả

## Quy ước
- Dữ liệu có đến hết 10/09/2026.
- **Định dạng** (**Ngày thu**): ngày dạng T<tháng>/<ngày>: "T1/25" là ngày 25 tháng 1 (tháng trước, ngày sau); ngày không có chữ T như "25/1" vẫn là ngày/tháng.
- **Định dạng** (**Tiền phòng**, **Đã thu**, **Giá thuê**, **Tiền cọc**): tiền dạng "1tr2" là 1,2 triệu, tức 1.200.000đ (một chữ số sau "tr" là trăm nghìn), "3tr" là 3.000.000đ.
- **Năm của Ngày thu**: ngày ghi không có năm là ngày trong tháng ngay sau tháng của sheet, năm lấy theo tháng đó (sheet T12.2025 ghi "5/1" là 05/01/2026).
