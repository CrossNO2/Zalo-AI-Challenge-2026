# Dữ liệu pvt_006

## Quy ước
- Hàng khách trả quay về đúng lô đã bán.
- Giá ở máy bán hàng đã gồm thuế GTGT; doanh thu tính theo giá này. Thuế suất lấy theo từng hoá đơn.
- Hoá đơn đã huỷ không còn giá trị; hoá đơn bị thay thế được thay bằng hoá đơn thay thế cho cùng các đơn. Số hoá đơn đánh lại từ đầu mỗi ký hiệu.
- Hoá đơn xuất cho tiền hàng sau giảm giá, không gồm phí giao. Khách không lấy hoá đơn thì cuối ngày cửa hàng xuất một hoá đơn chung cho các đơn đó.
- Giờ ghi bằng số là số giây Unix theo UTC; cửa hàng dùng giờ Việt Nam (UTC+7). Ngày giờ ghi bằng chữ là giờ Việt Nam.
- Máy bán hàng có lúc mất điện, đồng hồ quay về 01/01/2000 rồi chạy tiếp; mã đơn vẫn đánh theo thứ tự bán.
