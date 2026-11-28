# Dữ liệu pvt_015

Sổ gọi tên và ghi điểm của giáo viên chủ nhiệm, mỗi lớp một file Excel `SoDiem_<lớp>.xlsx`. Mỗi file có sheet `DS lớp` (danh sách học sinh của lớp), lớp 7A1 mỗi môn mỗi học kỳ một sheet điểm tên `<môn>_HK1` / `<môn>_HK2`; lớp 7A2, 7A3 mỗi môn một sheet điểm tên `<môn>`, các học kỳ nằm ngang: dưới dòng tên sổ và dòng ghi lớp, môn là header 3 dòng: dòng trên ghi học kỳ (HỌC KỲ I / HỌC KỲ II), dòng giữa ghi nhóm điểm, dòng dưới là tên cột (TX1 … CK lặp lại mỗi học kỳ); mỗi tháng một sheet điểm danh `ĐD T<tháng>` (T9–T12 là năm 2025, T1–T5 là năm 2026). Lớp, môn, học kỳ, tháng không có cột riêng: ghi ở tên file, tên sheet và dòng đầu mỗi sheet (sheet môn nhiều học kỳ: học kỳ ở dòng đầu của header 3 dòng). Sheet điểm danh không có mã HS: nối với học sinh theo họ tên. Cột STT là số thứ tự trong sheet; cột Ghi chú (nếu có) là ghi chú tay của giáo viên, thường trống; môn ít đầu điểm thường xuyên chỉ có TX1–TX2 hoặc TX1–TX3. Sổ không có cột điểm trung bình, không có cột tổng buổi vắng.

## File
- `SoDiem_7A1.xlsx` (xlsx)
- `SoDiem_7A2.xlsx` (xlsx)
- `SoDiem_7A3.xlsx` (xlsx)

## Cột trong `SoDiem_7A1.xlsx`, sheet `DS lớp`
- **Mã HS**: mã học sinh
- **Họ và tên**: họ tên học sinh
- **Lớp (tên file)**: lớp
- **Nam/Nữ**: giới tính (Nam, Nữ)
- **Chuyển đến**: ngày chuyển đến, ngày đầu học ở lớp (trống: học từ đầu năm)
- **Chuyển đi**: ngày chuyển đi, từ ngày này không còn học ở lớp (trống: còn học)

## Cột trong `SoDiem_7A1.xlsx`, sheet `<môn>_HK<học kỳ>`
- **Mã HS**: mã học sinh
- **Họ và tên**: họ tên học sinh
- **Lớp (tên file)**: lớp
- **Môn (tên sheet)**: môn học
- **Học kỳ (tên sheet)**: học kỳ (1, 2)
- **TX1**: điểm thường xuyên lần 1 (trống hoặc "-": chưa có điểm)
- **TX2**: điểm thường xuyên lần 2
- **TX3**: điểm thường xuyên lần 3
- **TX4**: điểm thường xuyên lần 4
- **GK**: điểm giữa kỳ
- **CK**: điểm cuối kỳ

## Cột trong `SoDiem_7A1.xlsx`, sheet `ĐD T<tháng>`
- **Họ và tên**: họ tên học sinh
- **Lớp (tên file)**: lớp
- **Tháng (tên sheet)**: tháng (ghi ngày 1 của tháng)
- **1** … **31**: ngày 1–31 của tháng: x có mặt, P vắng có phép, K vắng không phép, trống: không có buổi học (thứ Bảy, Chủ nhật, lễ, Tết, ngoài năm học)

## Cột trong `SoDiem_7A2.xlsx`, sheet `DS lớp`
- **Mã HS**: mã học sinh
- **Họ và tên**: họ tên học sinh
- **Lớp (tên file)**: lớp
- **Nam/Nữ**: giới tính (Nam, Nữ)
- **Chuyển đến**: ngày chuyển đến, ngày đầu học ở lớp (trống: học từ đầu năm)
- **Chuyển đi**: ngày chuyển đi, từ ngày này không còn học ở lớp (trống: còn học)

## Cột trong `SoDiem_7A2.xlsx`, sheet `<môn>`
- **Mã HS**: mã học sinh
- **Họ và tên**: họ tên học sinh
- **Lớp (tên file)**: lớp
- **Môn (tên sheet)**: môn học
- **HỌC KỲ I** / **HỌC KỲ II** (dòng đầu của header 3 dòng): học kỳ (1, 2); các cột điểm dưới nhãn thuộc học kỳ đó
- **TX1**: điểm thường xuyên lần 1 (trống hoặc "-": chưa có điểm)
- **TX2**: điểm thường xuyên lần 2
- **TX3**: điểm thường xuyên lần 3
- **TX4**: điểm thường xuyên lần 4
- **GK**: điểm giữa kỳ
- **CK**: điểm cuối kỳ

## Cột trong `SoDiem_7A2.xlsx`, sheet `ĐD T<tháng>`
- **Họ và tên**: họ tên học sinh
- **Lớp (tên file)**: lớp
- **Tháng (tên sheet)**: tháng (ghi ngày 1 của tháng)
- **1** … **31**: ngày 1–31 của tháng: x có mặt, P vắng có phép, K vắng không phép, trống: không có buổi học (thứ Bảy, Chủ nhật, lễ, Tết, ngoài năm học)

## Cột trong `SoDiem_7A3.xlsx`, sheet `DS lớp`
- **Mã HS**: mã học sinh
- **Họ và tên**: họ tên học sinh
- **Lớp (tên file)**: lớp
- **Nam/Nữ**: giới tính (Nam, Nữ)
- **Chuyển đến**: ngày chuyển đến, ngày đầu học ở lớp (trống: học từ đầu năm)
- **Chuyển đi**: ngày chuyển đi, từ ngày này không còn học ở lớp (trống: còn học)

## Cột trong `SoDiem_7A3.xlsx`, sheet `<môn>`
- **Mã HS**: mã học sinh
- **Họ và tên**: họ tên học sinh
- **Lớp (tên file)**: lớp
- **Môn (tên sheet)**: môn học
- **HỌC KỲ I** / **HỌC KỲ II** (dòng đầu của header 3 dòng): học kỳ (1, 2); các cột điểm dưới nhãn thuộc học kỳ đó
- **TX1**: điểm thường xuyên lần 1 (trống hoặc "-": chưa có điểm)
- **TX2**: điểm thường xuyên lần 2
- **TX3**: điểm thường xuyên lần 3
- **TX4**: điểm thường xuyên lần 4
- **GK**: điểm giữa kỳ
- **CK**: điểm cuối kỳ

## Cột trong `SoDiem_7A3.xlsx`, sheet `ĐD T<tháng>`
- **Họ và tên**: họ tên học sinh
- **Lớp (tên file)**: lớp
- **Tháng (tên sheet)**: tháng (ghi ngày 1 của tháng)
- **1** … **31**: ngày 1–31 của tháng: x có mặt, P vắng có phép, K vắng không phép, trống: không có buổi học (thứ Bảy, Chủ nhật, lễ, Tết, ngoài năm học)

## Quy ước
- Dữ liệu có đến hết 29/05/2026.
- **Ô điểm**: ô trống hoặc ghi "-" là chưa có điểm, không tính (không phải 0).
- **Học sinh**: **Họ và tên** không trùng nhau trong trường.
- **Học sinh chuyển**: em chuyển đi không còn điểm của học kỳ đang học; điểm danh trước ngày chuyển đến và từ ngày chuyển đi để trống.
