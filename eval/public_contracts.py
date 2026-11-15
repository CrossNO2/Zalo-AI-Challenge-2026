# -*- coding: utf-8 -*-
"""Public forensic schema contracts (audit only).

These contracts were derived from the 11 public dev stores and are used ONLY by
the public forensic audit / public normalization CLI. The Docker runtime never
imports this module: prepare.py always calls the structural inference path.

Keeping them out of engine_v5/dm removes store-id-specific tables from the
shipped runtime package.
"""
CONTRACTS = {
    "dev_001": {
        "main": [{"file": r"^So_chi_tiet_ban_hang\.xlsx$"}],
        "grain": "line", "dedup": False,
        "cols": {"order_id": ["Mã đơn hàng"], "date": ["Ngày"], "money": ["Thành tiền"],
                 "status": ["Trạng thái"], "item": ["Tên hàng hóa"],
                 "qty": ["Số lượng quy đổi", "Số lượng"], "unit": ["Đơn vị tính"],
                 "customer": ["Khách hàng"]},
        "summary_any": ["Cộng ngày", "Tổng ngày"],
    },
    "dev_002": {
        "main": [{"file": r"^BanHang_T\d+_\d{4}\.xlsx$"}],
        "grain": "line", "dedup": False,
        "cols": {"order_id": ["Mã đơn hàng"], "date": ["Ngày đặt hàng"], "money": ["Tổng tiền"],
                 "status": ["Trạng thái đơn hàng"], "item": ["Tên sản phẩm"],
                 "qty": ["Số lượng sản phẩm"], "unit": ["Đơn vị tính"],
                 "customer": ["Tên khách hàng"]},
        "summary_any": [],
    },
    "dev_004": {
        "main": [{"file": r"^SoBanHang\.xlsx$"}],
        "grain": "line", "dedup": False,
        "cols": {"order_id": ["Ma don"], "date": ["Giờ"], "money": ["Amount"],
                 "status": ["Trạng thái xử lý"], "item": ["Hàng bán"],
                 "qty": ["SL bán"], "unit": ["dvt"], "customer": ["Khách hàng (tên)"],
                 "staff": []},
        "summary_any": ["Tổng ngày", "Cộng ngày"],
    },
    "dev_005": {
        "main": [{"file": r"^BanHang_Thang\d+_\d{4}\.xlsx$"}],
        "grain": "line", "dedup": False,
        "cols": {"order_id": ["Mã đơn hàng"], "date": ["Ngày đặt hàng"], "money": ["Tổng tiền"],
                 "status": ["Trạng thái đơn hàng"], "item": ["Tên sản phẩm"],
                 "qty": ["Số lượng sản phẩm"], "unit": ["Đơn vị tính"],
                 "customer": ["Tên khách hàng"]},
        "summary_any": [],
    },
    "dev_006": {
        "main": [{"file": r"^pos\.sqlite$", "table": "don_hang"}],
        "grain": "order", "dedup": False,
        "cols": {"order_id": ["MaHoaDon"], "date": ["ThoiGianLap"], "money": ["TongTienHang"],
                 "status": ["TinhTrang"], "staff": ["MaNhanVien"], "customer": ["MaKhachHang"]},
        "item_source": {"file": r"^pos\.sqlite$", "table": "chi_tiet_don",
                        "order_id": ["MaHoaDon"], "item_code": ["MaHangHoa"],
                        "qty": ["SLQuyDoi"], "qty_sold": ["SL"], "money": ["TriGia"],
                        "unit": ["DonViTinh"]},
        "catalogs": {
            "products": {"file": r"^pos\.sqlite$", "table": "san_pham",
                         "code": ["MaHangHoa"], "name": ["TenGoi"]},
            "staff": {"file": r"^pos\.sqlite$", "table": "nhan_vien",
                      "code": ["MaNhanVien"], "name": ["TenGoi"]},
        },
    },
    "dev_007": {
        "main": [{"file": r"^chi_tiet_hoa_don\.csv$"}],
        "grain": "line", "dedup": True,
        "cols": {"order_id": ["Mã bill"], "date": ["Giờ bán"], "money": ["Thành tiền"],
                 "status": ["Tiến độ"], "item": ["Mặt hàng"], "qty": ["Sluong"],
                 "unit": ["Đơn vị tính"], "customer": ["Họ tên khách"],
                 "staff": ["Nhân viên bán"]},
        "summary_any": [],
    },
    "dev_008": {
        "main": [{"file": r"^ChiTietHoaDon_\d+\.xlsx$"}],
        "grain": "line", "dedup": False,
        "cols": {"order_id": ["Bill"], "date": ["Giờ bán"], "money": ["Thành tiền"],
                 "status": ["TT đơn", "Trạng thái HĐĐT"], "item": ["Tên hàng"],
                 "qty": ["SLg", "SL lẻ"], "unit": ["Đơn vị (tính)"],
                 "customer": ["Khách"], "staff": ["Nhân viên bán"]},
        "summary_any": [],
    },
    "dev_009": {
        "main": [{"file": r"^danh_sach_hoa_don\.csv$"}],
        "grain": "order", "dedup": True,
        "cols": {"order_id": ["Mã hóa đơn"], "date": ["Ngày tháng"], "money": ["Giá trị hàng"],
                 "status": ["Trạng thái đơn"], "customer": ["Đối tác"]},
        "summary_any": ["Tổng ngày", "Cộng ngày"],
    },
    "dev_010": {
        "main": [{"file": r"^don_hang\.csv$"}],
        "grain": "order", "dedup": False,
        "cols": {"order_id": ["Số CT"], "date": ["Date"], "money": ["Thành tiền"],
                 "status": ["Xử lý"], "customer": ["Mã thẻ"]},
        "summary_any": [],
        "item_source": {"file": r"^chi_tiet_don\.csv$", "order_id": ["Mã bill"],
                        "item_code": ["Mã H.hóa"], "qty": ["SL quy đổi"], "money": ["Cộng"]},
    },
    "dev_012": {
        "main": [{"file": r"^SoSuaXe\.xlsx$"}],
        "grain": "row", "dedup": False,
        "cols": {"date": ["Ngày"], "money": ["Tiền"], "staff": ["Thợ"],
                 "item": ["Làm gì"], "status": ["__none__"], "note": ["Ghi chú"],
                 "customer": ["Xe"]},
        "summary_any": [],
    },
    "dev_014": {
        "main": [{"file": r"^SoBanHang\.xlsx$", "exclude_sheets": [r"^Ghi tắt$"]}],
        "grain": "line", "dedup": False, "order_prefix_sheet": True,
        "cols": {"order_id": ["STT"], "date": ["Ngày"], "money": ["Thành tiền"],
                 "status": ["__none__"], "note": ["Ghi chú"], "item": ["Hàng"], "qty": ["SL"],
                 "unit": [], "customer": ["Khách"], "staff": []},
        "summary_any": [],
        "extras": {
            "tradein": {"file": r"^ThuMayCu\.xlsx$", "date": ["Ngày"], "money": ["Giá thu"]},
            "warranty": {"file": r"^SoNo\.xlsx$", "sheet": "Bảo hành", "date": ["Ngày nhận"]},
        },
    },
}
