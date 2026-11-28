# Dữ liệu pvt_010

Sổ bán hàng ghi tay chuyển sang Excel, mỗi tháng một sheet.

Mọi sổ nằm chung file `SoQuanLyTiem.xlsx`: sổ bán hàng mỗi tháng một sheet, các danh sách khác mỗi danh sách một sheet (`Ghi tắt`, `Bảng giá`, `Quy đổi ĐV`, `Nhập nguyên liệu`, `Xuất bánh theo lô`, `Bánh huỷ`, `Tồn cuối kỳ`).

## File
- `SoQuanLyTiem.xlsx` (xlsx)

## Cột trong `SoQuanLyTiem.xlsx`
- **Tên KH mua**: tên khách (Khách lẻ nếu không lưu)
- **Ngày đơn**: ngày bán
- **Số hoá đơn**: mã đơn
- **Giờ**: thời điểm đặt đơn (ngày giờ)
- **Thành tiền (VND)**: thành tiền sau giảm
- **ĐƠN GIÁ**: đơn giá
- **Đ/v**: đơn vị tính
- **SL đặt**: số lượng
- **Tên SP bán**: tên hàng
- **Ghi chú**: ghi chú của đơn; đơn huỷ hoặc đang giao được ghi ở đây, không có cột trạng thái riêng

## Cột trong `SoQuanLyTiem.xlsx`, sheet `Quy đổi ĐV`
- **Quy ra**: hệ số: số đơn vị cơ bản trong 1 đơn vị lớn
- **Tên SP bán**: tên hàng (file chỉ có mặt hàng có đơn vị lớn)
- **ĐV lẻ**: đơn vị cơ bản
- **Đơn vị lớn**: đơn vị lớn (thùng, hộp, tấn...)

## Cột trong `SoQuanLyTiem.xlsx`, sheet `Tồn cuối kỳ`
- **Ton kho**: tồn kho (đơn vị cơ bản)
- **Đvt**: đơn vị cơ bản
- **Tên MH**: tên hàng

## Cột trong `SoQuanLyTiem.xlsx`, sheet `Nhập nguyên liệu`
- **Lưu ý**: ghi chú
- **Ngày PN**: ngày nhập
- **Giá nhập**: giá nhập một đơn vị (theo đơn vị nhập của dòng)
- **Lô hàng**: số lô
- **NCC**: nhà cung cấp
- **Hết hạn**: hạn sử dụng
- **SL nhập**: số lượng nhập
- **Thành tiền**: tiền nhập của cả dòng
- **Mã PN**: mã phiếu nhập
- **ĐVT**: đơn vị nhập
- **Tên hàng hoá**: tên hàng

## Cột trong `SoQuanLyTiem.xlsx`, sheet `Bảng giá`
- **Ngày áp dụng**: ngày bắt đầu áp dụng giá
- **Giá mới**: giá bán áp dụng từ ngày đó (đơn vị cơ bản)
- **Tên hàng bán**: tên hàng
- **Giá cũ**: giá trước lần đổi (trống ở dòng đầu mỗi mặt hàng)

## Cột trong `SoQuanLyTiem.xlsx`, sheet `Xuất bánh theo lô`
- **SL trả**: số lượng khách trả lại (đơn vị cơ bản)
- **MÃ ĐƠN**: mã đơn
- **Ngày hoá đơn**: ngày bán
- **Số lô SX**: số lô
- **Tên hàng hoá**: tên hàng
- **SL quy ra lẻ**: số lượng bán lấy từ lô (đơn vị cơ bản)
- **Đơn vị cơ bản**: đơn vị cơ bản

## Cột trong `SoQuanLyTiem.xlsx`, sheet `Bánh huỷ`
- **SL huỷ**: số lượng huỷ (đơn vị cơ bản)
- **Tên MH**: tên hàng
- **ĐVT**: đơn vị cơ bản
- **Ngày huỷ**: ngày huỷ
- **Lô số**: số lô

## Quy ước
- Dữ liệu có đến hết 02/07/2026.
- **Tồn kho**: **Ton kho** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản.
- **Lô, hạn dùng**: mỗi dòng nhập là một lô, số lô không trùng. Một dòng bán có thể lấy từ nhiều lô. Hạn sử dụng là ngày cuối được bán; bánh huỷ của lô hết hạn ghi ở sheet `Bánh huỷ` của `SoQuanLyTiem.xlsx`.
- **Nhập hàng**: **Giá nhập** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Thành tiền** là tiền nhập của cả dòng.
- **Giá bán**: **Giá mới** (theo đơn vị cơ bản) áp dụng từ **Ngày áp dụng** đến trước lần đổi giá sau của cùng mặt hàng; dòng đầu mỗi mặt hàng là giá lúc bắt đầu dữ liệu (**Giá cũ** trống).
- **Định dạng** (**Ngày đơn**): ngày dạng T<tháng>/<ngày>: "T1/25" là ngày 25 tháng 1 (tháng trước, ngày sau, năm theo tên sheet); ngày không có chữ T như "25/1" vẫn là ngày/tháng.
- **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở sheet `Quy đổi ĐV` của `SoQuanLyTiem.xlsx`.
