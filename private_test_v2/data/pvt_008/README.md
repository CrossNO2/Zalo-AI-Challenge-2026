# Dữ liệu pvt_008

Sổ của văn phòng trường chuyển sang Excel: bảng điểm, sổ điểm danh, theo dõi học phí. Sổ điểm danh là bảng ngang: mỗi dòng một học sinh trong một tháng, cột 1–31 là ngày.

## File
- `BangDiem_2025-2026.xlsx` (xlsx)
- `DiemDanh_2025-2026.xlsx` (xlsx)
- `HocPhi_2025-2026.xlsx` (xlsx)
- `DanhSach_2025-2026.xlsx` (xlsx)

## Cột trong `BangDiem_2025-2026.xlsx`
- **Mã HS**: mã học sinh
- **Họ tên**: họ tên học sinh
- **Lớp**: lớp
- **Môn**: môn học
- **Học kỳ**: học kỳ (1, 2)
- **TX1**: điểm thường xuyên lần 1 (trống: chưa có điểm)
- **TX2**: điểm thường xuyên lần 2
- **TX3**: điểm thường xuyên lần 3
- **TX4**: điểm thường xuyên lần 4
- **GK**: điểm giữa kỳ
- **CK**: điểm cuối kỳ

## Cột trong `DiemDanh_2025-2026.xlsx`
- **Mã HS**: mã học sinh
- **Họ tên**: họ tên học sinh
- **Lớp**: lớp
- **Tháng**: tháng (ghi ngày 1 của tháng)
- **1** … **31**: ngày 1–31 của tháng: x có mặt, P vắng có phép, K vắng không phép, trống: không có buổi học (thứ Bảy, Chủ nhật, lễ, Tết, ngoài năm học)

## Cột trong `HocPhi_2025-2026.xlsx`
- **Mã HS**: mã học sinh
- **Họ tên**: họ tên học sinh
- **Lớp**: lớp
- **Học kỳ**: học kỳ (1, 2)
- **Học phí**: học phí học kỳ (sau miễn giảm)
- **Đợt 1**: số đã đóng đợt 1 (0: chưa đóng)
- **Ngày đóng 1**: ngày đóng đợt 1 (trống: chưa đóng)
- **Đợt 2**: số đã đóng đợt 2 (0: chưa đóng)
- **Ngày đóng 2**: ngày đóng đợt 2 (trống: chưa đóng)
- **Còn lại**: học phí còn phải đóng của học kỳ

## Cột trong `DanhSach_2025-2026.xlsx`
- **Mã HS**: mã học sinh
- **Họ tên**: họ tên học sinh
- **Lớp**: lớp
- **Phái**: giới tính (Nam, Nữ)
- **Ngày chuyển đến**: ngày chuyển đến, ngày đầu học ở lớp (trống: học từ đầu năm)
- **Ngày chuyển đi**: ngày chuyển đi, từ ngày này không còn học ở lớp (trống: còn học)

## Quy ước
- Dữ liệu có đến hết 29/05/2026.
- **Học sinh**: **Họ tên** không trùng nhau trong trường.
- **Học phí**: mỗi học kỳ đóng 2 đợt (**Đợt 1**, **Đợt 2**). **Còn lại** là phần **Học phí** chưa đóng, tính tới ngày cuối dữ liệu; đợt ghi "x" là đã đóng đủ phần học phí còn thiếu sau đợt kia.
- **Học sinh chuyển**: em chuyển đi không còn điểm của học kỳ đang học; điểm danh trước ngày chuyển đến và từ ngày chuyển đi để trống. Học phí chỉ ghi học kỳ em học ở lớp từ đầu đến cuối học kỳ.
