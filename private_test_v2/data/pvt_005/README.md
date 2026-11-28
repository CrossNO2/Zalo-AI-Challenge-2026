# Dữ liệu pvt_005

Sổ bán hàng ghi tay chuyển sang Excel, mỗi tháng một sheet.

## File
- `PhieuXuat.xlsx` (xlsx)
- `SoCongNo.xlsx` (xlsx)
- `PhieuNhap.xlsx` (xlsx)
- `QuyDoi.xlsx` (xlsx)
- `NhatTrinhXe.xlsx` (xlsx)
- `TonCuoiKy.xlsx` (xlsx)
- `BangGiaBan.xlsx` (xlsx)

## Cột trong `PhieuXuat.xlsx`
- **Đ/v**: đơn vị tính
- **S.lượng**: số lượng
- **Tên SP bán**: tên hàng
- **Tình trạng đơn hàng**: trạng thái đơn
- **Tên người đặt**: tên khách (Khách lẻ nếu không lưu)
- **Ngày hoá đơn**: ngày bán
- **Số đơn hàng**: mã đơn
- **ĐƠN GIÁ**: đơn giá
- **Số tiền (đ)**: thành tiền sau giảm

## Cột trong `SoCongNo.xlsx`
- **Han tra**: hạn trả (dòng ghi nợ)
- **Hàng lấy**: hàng khách lấy, ghi tay
- **Diễn giải**: ghi chú
- **Ngày**: ngày ghi (ngày mua hoặc ngày trả)
- **Người đặt hàng**: tên khách
- **Số tiền**: số tiền của dòng (xem mục Sổ công nợ)

## Cột trong `PhieuNhap.xlsx`
- **Note**: ghi chú
- **Nơi nhập**: nhà cung cấp
- **Ngày nhập hàng**: ngày nhập
- **Mã phiếu NK**: mã phiếu nhập
- **Tên SP bán**: tên hàng
- **SL nhập**: số lượng nhập
- **ĐVT**: đơn vị nhập
- **Thành tiền**: tiền nhập của cả dòng
- **Giá nhập**: giá nhập một đơn vị (theo đơn vị nhập của dòng)

## Cột trong `QuyDoi.xlsx`
- **Bằng**: hệ số: số đơn vị cơ bản trong 1 đơn vị lớn
- **Quy cách**: đơn vị lớn (thùng, hộp, tấn...)
- **Đơn vị lẻ**: đơn vị cơ bản
- **Tên SP bán**: tên hàng (file chỉ có mặt hàng có đơn vị lớn)

## Cột trong `NhatTrinhXe.xlsx`
- **Đơn vị**: đơn vị cơ bản
- **Tài xế**: tài xế
- **Mặt hàng bán**: tên hàng
- **SL thực giao**: số lượng đã đổi ra đơn vị cơ bản
- **Ngày đi hàng**: ngày giao
- **Đợt số**: đợt giao (1, 2, 3)
- **Số hoá đơn**: mã đơn
- **BKS**: biển số xe

## Cột trong `TonCuoiKy.xlsx`
- **Tên hàng bán**: tên hàng
- **Đơn vị tính**: đơn vị cơ bản
- **Còn**: tồn kho (đơn vị cơ bản)

## Cột trong `BangGiaBan.xlsx`
- **Giá cũ**: giá trước lần đổi (trống ở dòng đầu mỗi mặt hàng)
- **Giá mới**: giá bán áp dụng từ ngày đó (đơn vị cơ bản)
- **Tên hàng bán**: tên hàng
- **Ngày áp dụng**: ngày bắt đầu áp dụng giá

## Quy ước
- Dữ liệu có đến hết 30/07/2026.
- **Trả hàng**: hàng trả ghi số lượng âm, cùng mã đơn với đơn đã bán: đơn có dòng số lượng âm là đơn có trả hàng.
- **Tồn kho**: **Còn** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản.
- **Giao hàng**: đơn không huỷ có ít nhất một mặt hàng nhóm cát đá, gạch, sắt thép, xi măng thì được giao tận nơi mọi mặt hàng của đơn, 1–3 đợt (**Đợt số**); đơn khác khách tự chở, không có trong sổ giao; đơn đặt mấy ngày cuối dữ liệu có thể chưa giao. **SL thực giao** tính theo đơn vị cơ bản.
- **Nhập hàng**: **Giá nhập** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Thành tiền** là tiền nhập của cả dòng.
- **Giá bán**: **Giá mới** (theo đơn vị cơ bản) áp dụng từ **Ngày áp dụng** đến trước lần đổi giá sau của cùng mặt hàng; dòng đầu mỗi mặt hàng là giá lúc bắt đầu dữ liệu (**Giá cũ** trống).
- **Định dạng** (**Ngày hoá đơn**, **Ngày nhập hàng**): ngày dạng T<tháng>/<ngày>: "T1/25" là ngày 25 tháng 1 (tháng trước, ngày sau, năm theo tên sheet); ngày không có chữ T như "25/1" vẫn là ngày/tháng.
- **Định dạng** (**ĐƠN GIÁ**, **Số tiền (đ)**, **Số tiền**, **Giá nhập**, **Thành tiền**, **Giá mới**): tiền dạng "1tr2" là 1,2 triệu, tức 1.200.000đ (một chữ số sau "tr" là trăm nghìn), "3tr" là 3.000.000đ.
- **Sổ công nợ** (`SoCongNo.xlsx`): chỉ đơn bán ghi nợ, mỗi tháng một sheet. Mỗi đơn có một dòng ghi nợ: **Ngày** là ngày mua, **Số tiền** là tổng tiền của đơn, **Han tra** là hạn khách phải trả hết đơn đó. Mỗi lần khách trả có một dòng trả: **Ngày** là ngày trả, **Số tiền** là số tiền trả lần đó, **Diễn giải** ghi đó là tiền khách trả; dòng ghi nợ để trống **Diễn giải** hoặc ghi chú khác. Tiền trả ngay lúc mua cũng là một dòng trả cùng ngày. Đơn không có trong sổ là đơn không nợ.
- **Khách**: sổ công nợ chỉ ghi tên khách, tên khách không trùng nhau. **Người đặt hàng** có thể viết khác nhau ở chữ hoa/thường, dấu hoặc khoảng trắng thừa, vẫn là cùng một khách. Khách có tên ở phiếu xuất là khách có lưu, "Khách lẻ" là khách không lưu.
- **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở `QuyDoi.xlsx`.
