# Dữ liệu pvt_018

Sổ bán hoa của tiệm ghi trên Excel, một file: mỗi tháng một sheet (mỗi dòng một mẫu hoa trong đơn), sheet bảng giá, sheet quy cách (một bó bao nhiêu cành), sheet nhập hoa ở chợ. Sổ không ghi mã đơn, mã hàng: các sheet nối với nhau qua tên hoa.

Mọi sổ nằm chung file `SoBanHoa.xlsx`: sổ bán hàng mỗi tháng một sheet, các danh sách khác mỗi danh sách một sheet (`Bảng giá`, `Quy cách`, `Nhập chợ`).

## File
- `SoBanHoa.xlsx` (xlsx)

## Cột trong `SoBanHoa.xlsx`
- **STT**: số thứ tự đơn trong tháng (các dòng cùng STT trong một sheet là một đơn)
- **Ngày**: ngày khách mua, đặt
- **Khách**: tên khách (không lưu tên: khách vãng lai)
- **SĐT**: số điện thoại khách
- **Kênh**: kênh khách đặt: Tại tiệm, Zalo (nhắn tin Zalo OA của tiệm), Điện thoại
- **Mẫu hoa**: mẫu hoa
- **SL**: số lượng
- **ĐVT**: đơn vị bán của dòng (cành, bó, giỏ...)
- **Giá**: giá một đơn vị của dòng
- **Thành tiền**: thành tiền của dòng
- **Ship**: phí ship của cả đơn, chỉ ghi ở dòng đầu của đơn (trống: không thu ship)
- **Ghi chú**: ghi chú ("khách huỷ": đơn huỷ)

## Cột trong `SoBanHoa.xlsx`, sheet `Bảng giá`
- **Mẫu hoa**: mẫu hoa
- **Loại**: loại (hoa lẻ, bó hoa, giỏ hoa...)
- **Giá**: giá bán hiện tại theo đơn vị tính (hoa lẻ: một cành)

## Cột trong `SoBanHoa.xlsx`, sheet `Quy cách`
- **Hoa**: hoa lẻ
- **Tính theo**: đơn vị tính khi bán lẻ
- **Mua theo**: đơn vị khi mua ở chợ
- **Số cành / bó**: số cành trong một bó (trống: mua theo cành)

## Cột trong `SoBanHoa.xlsx`, sheet `Nhập chợ`
- **Ngày**: ngày mua
- **Mua ở**: nơi mua
- **Hoa**: hoa, mẫu cắm sẵn
- **SL**: số lượng
- **ĐVT**: đơn vị mua
- **Đơn giá**: giá một đơn vị mua (một bó khi mua theo bó)
- **Thành tiền**: tiền của dòng

## Quy ước
- Dữ liệu có đến hết 31/08/2026.
- **Đơn**: các dòng cùng **STT** trong một sheet tháng là một đơn; **Khách**, **Kênh** lặp lại ở mọi dòng của đơn, **Ship** chỉ ghi ở dòng đầu của đơn.
- **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở sheet `Quy cách` của `SoBanHoa.xlsx`.
