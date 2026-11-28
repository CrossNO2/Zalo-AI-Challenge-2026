# Dữ liệu pvt_006

File máy POS xuất ra.

## File
- `pos.sqlite` (sqlite)

## Bảng
`chi_nhanh`, `nhan_vien`, `khach_hang`, `nha_cung_cap`, `san_pham`, `don_vi_sp`, `phieu_nhap`, `chi_tiet_nhap`, `don_hang`, `chi_tiet_don`, `thanh_toan`, `tra_hang`, `the_kho`, `lich_su_gia`, `chi_phi`, `lo_hang`, `chi_tiet_don_lo`, `thong_tin_thuoc`

Mã đơn nối `don_hang` với `chi_tiet_don`. Ngày giờ dạng text.

## Quy ước
- Dữ liệu có đến hết 06/06/2026.
- **Dòng hàng**: `chi_tiet_don.thanh_tien` là thành tiền của dòng (đã trừ giảm giá dòng); `chi_tiet_don.sl_co_ban` là số lượng đã đổi ra đơn vị cơ bản.
- **Mã tham chiếu**: `don_hang.ma_ca` là mã ca bán hàng; `don_hang.ma_km` là mã khuyến mãi áp cho đơn (trống: không áp); `the_kho.loai_chung_tu`, `the_kho.so_chung_tu` là loại và số của chứng từ gốc của dòng thẻ kho (đơn bán, phiếu nhập hoặc phiếu khách trả).
- **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, `thanh_toan.so_tien` là số tiền trả lần đó; `don_hang.tong_tien` là số khách phải trả cho cả đơn.
- **Giá vốn**: `chi_tiet_don.gia_von_ban` là giá vốn một đơn vị bán.
- **Sổ chi phí**: các khoản chi vận hành theo tháng (tiền `chi_phi.so_tien`).
- **Tồn kho**: mỗi dòng `the_kho.ton_sau` là tồn sau lần nhập/bán/trả đó, theo đơn vị cơ bản; tồn tại một thời điểm là tồn ở dòng cuối của sản phẩm tính đến thời điểm đó.
- **Lô, hạn dùng**: mỗi dòng nhập là một lô, số lô không trùng. Một dòng bán có thể lấy từ nhiều lô. Hàng khách trả về lại lô đã bán.
- **Nhập hàng**: `chi_tiet_nhap.gia_nhap` là giá nhập một đơn vị, theo đơn vị nhập của dòng; `phieu_nhap.tong_tien_nhap` là tổng tiền của cả phiếu nhập.
- **Giá bán**: `lich_su_gia.gia_ban` (theo đơn vị cơ bản) áp dụng từ `lich_su_gia.ap_dung_tu` đến trước lần đổi giá sau của cùng mặt hàng; dòng đầu mỗi mặt hàng là giá lúc bắt đầu dữ liệu.
- **Thuốc**: `thong_tin_thuoc.thuoc_ke_don` đúng (TRUE/1) là thuốc kê đơn. Hoạt chất ghi không kèm hàm lượng (hàm lượng ở tên hàng); nhiều chất nối bằng " + ".
- **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở bảng `don_vi_sp`.
