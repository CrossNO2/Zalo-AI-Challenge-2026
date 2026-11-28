# Dữ liệu pvt_007

Bảng điểm của trường, một file CSV phẳng: mỗi dòng là điểm của một học sinh, một môn, một học kỳ.

## File
- `bang_diem.csv` (csv)

## Cột trong `bang_diem.csv`
- **Mã HS**: mã học sinh
- **Họ tên**: họ tên học sinh
- **Lớp**: lớp
- **Môn**: môn học
- **Học kỳ**: học kỳ (HK1, HK2)
- **TX1**: điểm thường xuyên lần 1 (trống hoặc "-": chưa có điểm)
- **TX2**: điểm thường xuyên lần 2
- **TX3**: điểm thường xuyên lần 3
- **TX4**: điểm thường xuyên lần 4
- **GK**: điểm giữa kỳ
- **CK**: điểm cuối kỳ

## Quy ước
- Dữ liệu có đến hết 29/05/2026.
- **Ô điểm**: ô trống hoặc ghi "-" là chưa có điểm, không tính (không phải 0).
- **Học sinh**: **Họ tên** không trùng nhau trong trường.
