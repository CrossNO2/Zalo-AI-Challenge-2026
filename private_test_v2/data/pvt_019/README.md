# Dữ liệu pvt_019

Chủ tiệm hoa gửi 3 sổ Excel tự ghi: sổ bán (mỗi tháng một sheet, mỗi dòng một mẫu hoa trong đơn), sổ nhập hoa (kèm số cành bỏ vì héo, và sheet quy cách một bó bao nhiêu cành), sổ đơn đặt trước qua tin nhắn, điện thoại. Sổ không ghi mã hàng: sổ nhập nối với sổ bán qua tên hoa; sổ đơn đặt nối với sổ bán qua STT sổ bán.

## File
- `SoBanHoa.xlsx` (xlsx)
- `SoNhapHoa.xlsx` (xlsx)
- `DonDat.xlsx` (xlsx)

## Quy ước
- Dữ liệu có đến hết 30/08/2026.
- **Định dạng** (**Ngày**): ngày dạng T<tháng>/<ngày>: "T1/25" là ngày 25 tháng 1 (tháng trước, ngày sau, năm theo tên sheet).
- **Định dạng** (**Giá**, **Thành tiền**): tiền dạng "1tr2" là 1,2 triệu, tức 1.200.000đ (một chữ số sau "tr" là trăm nghìn), "3tr" là 3.000.000đ.
- **Đơn**: các dòng cùng **STT** trong một sheet tháng là một đơn; **Khách**, **Kênh** lặp lại ở mọi dòng của đơn, **Ship** chỉ ghi ở dòng đầu của đơn.
- **Hoa héo**: **Bỏ héo (cành)** là số cành của đúng lần mua ở dòng đó phải bỏ vì héo (bỏ sau vài ngày, ghi lại vào dòng mua); chỉ ghi ở dòng hoa lẻ, trống là không bỏ cành nào.
- **Đơn đặt**: sổ đơn đặt ghi đơn khách đặt qua Zalo, điện thoại (không ghi đơn huỷ). Mọi đơn ở đây cũng đã ghi ở sổ bán: **STT sổ bán** là STT của đơn ở sheet tháng của ngày đặt trong sổ bán. **Cọc** là tiền khách trả trước ngày giao, ghi ở dòng đầu của đơn. **Đã giao** ghi tình trạng lúc gửi sổ.
- **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở `SoNhapHoa.xlsx`.
