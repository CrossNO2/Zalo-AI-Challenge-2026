from pathlib import Path
import datetime as _dt

from dm.dataset import (
    _clean_item_name,
    _is_order_adjustment,
    _resolve_note_status,
    _resolve_staff,
    _split_topping_line,
    _split_vehicle_plate,
    build_dataset,
    status_kind,
)
from dm.infer import infer_contract
from dm.schema import profile_table


def test_status_kind_word_boundaries_and_phrases():
    assert status_kind("Huy hiệu") == "other"
    assert status_kind("Đang vận chuyển") == "completed"
    assert status_kind("Đã hủy") == "cancel"
    assert status_kind("Hủy đơn") == "cancel"
    assert status_kind("Đang giao") == "completed"
    assert status_kind("Đang ship") == "completed"
    assert status_kind("Đang hoạt động") == "completed"
    assert status_kind("Đã lấy") == "completed"
    assert status_kind("Giao thành công") == "completed"
    assert status_kind("Không thành công") == "return"
    assert status_kind("Chưa thành công") == "return"
    assert status_kind("Khách trả") == "return"
    assert status_kind("Khách trả đủ") == "other"
    assert status_kind("Khách trả hết") == "other"
    assert status_kind("Khách trả tiền") == "other"
    assert status_kind("Khách trả nợ") == "other"
    assert status_kind("Kiểm tra lại tuần sau") == "other"
    assert status_kind("Check lại") == "other"
    assert status_kind("Trả lại") == "return"
    assert status_kind("Bảo hành") == "warranty"


def test_resolve_note_status():
    assert _resolve_note_status("Khách hủy đơn") == "cancel"
    assert _resolve_note_status("Hẹn kiểm tra lại tuần sau") == "unknown"
    assert _resolve_note_status("Quay lại bảo hành không thu tiền") == "warranty"
    assert _resolve_note_status("ghi sổ, khách trả hết rồi") == "unknown"
    assert _resolve_note_status("Đã giao cho khách") == "completed"


def test_topping_split_and_whitespace_cleanup():
    assert _clean_item_name("Cáp   C-L") == "Cáp C-L"
    split1 = _split_topping_line("Trà đào (L) + Trân châu trắng (5,000đ)", 45000.0)
    assert split1 == ("Trà đào (L)", 40000.0, "Topping Trân châu trắng", 1.0, 5000.0)
    split2 = _split_topping_line("Trà sữa + 2 Kem cheese (14.000đ)", 50000.0)
    assert split2 == ("Trà sữa", 36000.0, "Topping Kem cheese", 2.0, 14000.0)
    assert _split_topping_line("Trà sữa không topping", 30000.0) is None


def test_vehicle_plate_staff_and_adjustments():
    assert _split_vehicle_plate("Wave Alpha 59B6-219.16", "") == ("Wave Alpha", "59B6-219.16")
    staff_map = {"phuc": "Đoàn Bảo Phúc", "an": "Đàm Lan An"}
    assert _resolve_staff("A.Phúc", staff_map) == "Đoàn Bảo Phúc"
    assert _resolve_staff("a An", staff_map) == "Đàm Lan An"
    assert _is_order_adjustment("Voucher") is True
    assert _is_order_adjustment("Phí ship") is True
    assert _is_order_adjustment("Dùng 500 điểm") is True
    assert _is_order_adjustment("Phí phục vụ") is False


def test_synthetic_dedup_header_filter_contextual_status_and_adjustments():
    header = ["Mã đơn", "Ngày", "Tên hàng", "Số lượng", "Thành tiền", "Trạng thái", "IMEI"]
    rows = [
        # Month 2026-01 has NO explicit cancel -> "Không giao được" becomes cancel
        ["ORD1", "2026-01-05", "Cáp  C-L", "1", "100000", "Hoàn thành", "IM1"],
        ["ORD1", "2026-01-05", "Cáp  C-L", "1", "100000", "Hoàn thành", "IM1"],  # same-order dup (even with IMEI!)
        ["ORD1", "2026-01-05", "Voucher", "1", "-20000", "Hoàn thành", ""],
        ["ORD1", "2026-01-05", "Phí ship", "1", "15000", "Hoàn thành", ""],
        header,  # repeated page-break header
        ["ORD2", "2026-01-06", "Ốp lưng", "1", "50000", "Không giao được", "IM2"],
        ["ORD3", "2026-01-07", "Ốp lưng", "1", "50000", "Hoàn thành", "IM3"],  # distinct order -> kept
        # Even in a month that HAS explicit cancel ("Đã hủy"), "Không giao được" stays cancel;
        # genuine delivery-failure / customer-return statuses remain return.
        ["ORD4", "2026-02-01", "Ốp lưng", "1", "50000", "Đã hủy", "IM4"],
        ["ORD5", "2026-02-02", "Ốp lưng", "1", "50000", "Không giao được", "IM5"],
        ["ORD6", "2026-02-03", "Ốp lưng", "1", "50000", "Giao thất bại", "IM6"],
    ]
    tbl = profile_table("ban_hang.xlsx", "Sheet1", [header] + rows, 0)
    contract, _ = infer_contract("synth_store", tables=[tbl])
    assert contract is not None
    assert contract["dedup"] is True

    ds = build_dataset(Path("."), "synth_store", contract=contract, tables=[tbl])
    assert len(ds.orders) == 6
    assert len(ds.lines) == 6  # repeated header, same-order dup, Voucher, Phí ship all excluded
    assert ds.orders["ORD1"].revenue == 100000.0
    assert ds.orders["ORD1"].discount == 20000.0
    assert ds.orders["ORD1"].shipping_fee == 15000.0
    assert ds.orders["ORD1"].total_payable == 95000.0
    assert ds.lines[0].item == "Cáp C-L"
    assert ds.orders["ORD2"].status == "cancel"
    assert ds.orders["ORD3"].status == "completed"
    assert ds.orders["ORD4"].status == "cancel"
    assert ds.orders["ORD5"].status == "cancel"
    assert ds.orders["ORD6"].status == "return"


def test_unit_conversion_code_and_price_traps():
    from dm.dataset import extract_unit_conversions_rows

    t_sp = profile_table(
        "pos.sqlite",
        "san_pham",
        [
            ["ma_vach_ean", "Mô tả sản phẩm", "MaHangHoa", "TenGoi", "DonViCoSo"],
            ["8930001", "", "SP0001", "Panadol 500mg", "viên"],
            ["", "", "SP0002", "Bánh croissant", "cái"],
        ],
        0,
    )
    t_uc = profile_table(
        "BanHang_DonViQuyDoi.xlsx",
        "DonVi",
        [
            ["Giá bán theo đơn vị quy đổi", "MaHangHoa", "Bằng", "Quy cách"],
            ["120000", "SP0001", "120", "hộp"],
            ["210000", "SP0002", "6", "hộp"],
        ],
        0,
    )
    rows = extract_unit_conversions_rows([t_sp, t_uc])
    by_key = {(ni, nu): (fac, bu) for ni, nu, fac, bu in rows}
    assert by_key[("panadol 500mg", "hop")] == (120.0, "vien")
    assert by_key[("panadol 500mg", "vien")] == (1.0, "vien")
    assert by_key[("banh croissant", "hop")] == (6.0, "cai")
    assert all(not nu.isdigit() for _, nu, _, _ in rows)
    assert all(not ni.startswith("sp00") for ni, _, _, _ in rows)


def test_base_qty_unit_abbrev_and_listed_price_variants():
    # Order header + detail with "SL cơ bản", "Đ.vị", "Giá niêm yết", "Khuyến mãi"
    t_hdr = profile_table(
        "BanHang_HoaDon.xlsx",
        "Sheet1",
        [
            ["Mã giao dịch", "Ngày", "Tổng tiền", "Trạng thái", "Khách hàng"],
            ["ORD1", "2025-10-05", "150000", "Hoàn thành", "A"],
            ["ORD2", "2025-10-06", "331000", "Hoàn thành", "B"],
        ],
        0,
    )
    det_rows = [["Mã giao dịch", "Ma hang", "SL cơ bản", "Slg", "Đ.vị", "Giá niêm yết", "Khuyến mãi", "Giá vốn lúc bán", "Thanh tien"]]
    det_rows.extend([
        ["ORD1", "SP01", "20", "2", "hộp", "75000", "0", "57000", "150000"],
        ["ORD2", "SP02", "24", "1", "hộp", "348000", "17000", "264000", "331000"],
    ])
    for k in range(3, 22):
        det_rows.append([f"ORD{k}", "SP01", "10", "1", "hộp", "75000", "0", "57000", "75000"])
    t_det = profile_table("BanHang_ChiTietHoaDon.xlsx", "Sheet1", det_rows, 0)
    t_cat = profile_table(
        "BanHang_HangHoa.xlsx",
        "Sheet1",
        [
            ["Ma hang", "Tên hàng", "ĐVT", "Giá"],
            ["SP01", "Zyrtec 10mg", "viên", "7500"],
            ["SP02", "Salonpas cao dán", "gói", "14500"],
        ] + [["SP99", "Other", "cái", "1000"]] * 19,
        0,
    )
    c, _ = infer_contract("synthetic_124", tables=[t_hdr, t_det, t_cat])
    assert c["item_source"]["qty"] == ["SL cơ bản"]
    assert c["item_source"]["qty_sold"] == ["Slg"]
    assert c["item_source"]["unit"] == ["Đ.vị"]
    ds = build_dataset(Path("."), "synthetic_124", contract=c, tables=[t_hdr, t_det, t_cat])
    assert ds.lines[0].qty == 20.0
    assert ds.lines[0].qty_sold == 2.0
    assert ds.lines[0].unit == "hộp"
    assert ds.lines[0].unit_price == 75000.0
    assert ds.lines[1].discount == 17000.0

    # Line table with "Tên SP", "Ghi chú TT", "SL (ĐV cơ bản)", "S.L", "ĐV" (and "Giá 1 đv" must NOT steal unit)
    t_line = profile_table(
        "SoBanHang.xlsx",
        "Tháng 01-2025",
        [
            ["Mã phiếu", "Ngày lập", "Tên SP", "SL (ĐV cơ bản)", "S.L", "ĐV", "Giá 1 đv", "Tiền", "Ghi chú TT"],
            ["ORD10", "01/01/2025", "Bánh croissant", "6", "1", "hộp", "30000", "180000", "Thành công"],
            ["ORD11", "02/01/2025", "Bánh croissant", "1", "1", "cái", "30000", "30000", "Đã hủy"],
        ],
        0,
    )
    c2, _ = infer_contract("synthetic_line", tables=[t_line])
    assert c2["cols"]["item"] == ["Tên SP"]
    assert c2["cols"]["status"] == ["Ghi chú TT"]
    assert c2["cols"]["unit"] == ["ĐV"]
    assert "note" not in c2["cols"]
    ds2 = build_dataset(Path("."), "synthetic_line", contract=c2, tables=[t_line])
    assert ds2.lines[0].item == "Bánh croissant"
    assert ds2.lines[0].qty == 6.0
    assert ds2.lines[0].qty_sold == 1.0
    assert ds2.lines[0].unit == "hộp"
    assert ds2.orders["ORD10"].status == "completed"
    assert ds2.orders["ORD11"].status == "cancel"

    # CamelCase "DonVi" must still match unit even with "ĐV"/"Đ.vị" guards
    t_camel = profile_table(
        "SoBanHang.xlsx",
        "Tháng 01-2025",
        [
            ["Mã phiếu", "Ngày lập", "Tên SP", "Số lượng hàng", "DonVi", "Tiền", "Ghi chú TT"],
            ["ORD20", "01/01/2025", "Xi măng", "2 tấn", "tấn", "2000000", "Thành công"],
        ],
        0,
    )
    c3, _ = infer_contract("synthetic_camel", tables=[t_camel])
    assert c3["cols"]["unit"] == ["DonVi"]


