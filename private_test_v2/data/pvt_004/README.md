# Dữ liệu pvt_004

Chủ sổ: Mai Xuân Cảnh.

Sổ thu chi của một gia đình, gom từ nhiều nguồn: sổ chi tiền mặt ghi tay chuyển sang Excel (mỗi tháng một sheet), sao kê tài khoản ngân hàng tải về, lịch sử ví điện tử, và file các khoản thu.

## File
- `NganHangA_SaoKe_ky1.csv` (csv)
- `NganHangA_SaoKe_ky2.csv` (csv)
- `NganHangB_GiaoDich (1).xlsx` (xlsx)
- `NganHangB_GiaoDich.xlsx` (xlsx)
- `SoTienMat.xlsx` (xlsx)
- `ViDienTu_LichSu.csv` (csv)
- `thu_nhap.csv` (csv)

## Cột trong `NganHangA_SaoKe_ky1.csv`
- **Ngày giao dịch**: ngày giao dịch
- **Mô tả**: nội dung giao dịch (khoản chi)
- **Danh mục**: danh mục ứng dụng tự gắn cho giao dịch
- **Số tiền**: số tiền giao dịch (số âm là tiền ra)
- **Người thực hiện**: người thực hiện giao dịch
- **Ghi chú**: ghi chú

## Cột trong `NganHangA_SaoKe_ky2.csv`
- **Ngày giao dịch**: ngày giao dịch
- **Mô tả**: nội dung giao dịch (khoản chi)
- **Danh mục**: danh mục ứng dụng tự gắn cho giao dịch
- **Số tiền**: số tiền giao dịch (số âm là tiền ra)
- **Người thực hiện**: người thực hiện giao dịch
- **Ghi chú**: ghi chú

## Cột trong `NganHangB_GiaoDich (1).xlsx`
- **Ngày GD**: ngày giao dịch
- **Nội dung**: nội dung giao dịch (khoản chi)
- **Danh mục**: danh mục ứng dụng tự gắn cho giao dịch
- **Nợ**: số tiền ghi nợ (tiền ra khỏi tài khoản)
- **Có**: cột trống, không có dữ liệu
- **Ghi chú**: ghi chú

## Cột trong `NganHangB_GiaoDich.xlsx`
- **Ngày GD**: ngày giao dịch
- **Nội dung**: nội dung giao dịch (khoản chi)
- **Danh mục**: danh mục ứng dụng tự gắn cho giao dịch
- **Nợ**: số tiền ghi nợ (tiền ra khỏi tài khoản)
- **Có**: cột trống, không có dữ liệu
- **Ghi chú**: ghi chú

## Cột trong `SoTienMat.xlsx`
- **Ngày**: ngày
- **Khoản chi**: khoản chi
- **Nhóm**: nhóm chi
- **Số tiền**: số tiền
- **Người chi**: người chi
- **Ghi chú**: ghi chú

## Cột trong `ViDienTu_LichSu.csv`
- **Thời gian**: ngày giao dịch
- **Dịch vụ**: nội dung giao dịch (khoản chi)
- **Danh mục**: danh mục ứng dụng tự gắn cho giao dịch
- **Số tiền**: số tiền giao dịch (số âm là tiền ra)
- **Trạng thái**: trạng thái giao dịch
- **Người dùng**: người thực hiện giao dịch
- **Ghi chú**: ghi chú

## Cột trong `thu_nhap.csv`
- **Ngày**: ngày
- **Nguồn thu**: nguồn thu
- **Thành viên**: thành viên
- **Số tiền**: số tiền
- **Ghi chú**: ghi chú

## Quy ước
- Dữ liệu có đến hết 31/08/2026.
- **Nhãn ứng dụng** (**Danh mục** ở sao kê, ví): mỗi nhãn ứng với đúng một nhóm chi của sổ, là phần trước dấu phẩy của nhãn.
