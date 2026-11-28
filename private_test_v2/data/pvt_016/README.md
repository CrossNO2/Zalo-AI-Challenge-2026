# Dữ liệu pvt_016

Sổ thu tiền phòng trọ của chủ nhà, một file Excel một sheet cả kỳ: mỗi dòng là hoá đơn của một phòng trong một tháng (phòng trống vẫn có dòng, ô tên để trống). Dòng chữ đầu sổ ghi đơn giá điện, nước và hạn đóng tiền. Hoá đơn tháng M gồm tiền phòng tháng M và điện nước chốt cuối tháng M, thu vào tháng M + 1 (hạn đóng là một ngày của tháng M + 1); khách trả phòng đóng ngay ngày trả phòng. Nợ cũ là phần tổng phải thu tháng trước chưa thu hết, cộng dồn sang tháng sau.

## File
- `SoThuTien.xlsx` (xlsx)

## Cột trong `SoThuTien.xlsx`, sheet `Thu tiền`
- **Tháng**: tháng của hoá đơn
- **Phòng**: mã phòng
- **Tên**: người thuê (trống: phòng trống cả tháng)
- **Điện cũ**: chỉ số điện đầu tháng
- **Điện mới**: chỉ số điện cuối tháng
- **Tiền điện**: tiền điện (đồng)
- **Nước cũ**: chỉ số nước đầu tháng (khối)
- **Nước mới**: chỉ số nước cuối tháng (khối)
- **Tiền nước**: tiền nước (đồng)
- **Tiền phòng**: tiền phòng tháng đó (đồng; trọn tháng cả tháng khách vào, trả phòng)
- **Rác+wifi**: tiền rác và wifi (đồng)
- **Gửi xe**: tiền gửi xe (đồng)
- **Nợ cũ**: nợ cũ chuyển từ tháng trước (đồng)
- **Tổng cộng**: tổng phải thu tháng đó, gồm nợ cũ (đồng)
- **Đã thu**: số tiền đã thu cho hoá đơn tháng đó (đồng)
- **Ngày thu**: ngày thu tiền cho hoá đơn tháng đó
- **Ghi chú**: ghi chú

## Quy ước
- Dữ liệu có đến hết 10/09/2026.
- **Định dạng** (**Tiền phòng**, **Đã thu**): tiền dạng "1tr2" là 1,2 triệu, tức 1.200.000đ (một chữ số sau "tr" là trăm nghìn), "3tr" là 3.000.000đ.
