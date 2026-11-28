"""Clean-room unit tests for v18 fixes (RC1-RC8) using synthetic unseen-store fixtures."""
from __future__ import annotations

import datetime as _dt
import sqlite3
import sys
from collections import OrderedDict
from pathlib import Path

from dm.dataset import Dataset, Line, Order, build_dataset, status_kind
from dm.engine import answer, is_clean_slot_contract
from dm.infer import infer_contract
from dm.normalize import extract_catalogs_from_tables, extract_price_changes
from dm.schema import profile_table
from dm.text import fold, parse_period, parse_two_periods


def _make_ds(
    orders_list: list[Order],
    *,
    store: str = "synth_v18_store",
    item_categories: dict | None = None,
    item_meta: dict | None = None,
    unit_conversions: dict | None = None,
    price_changes: list | None = None,
    schema_flags: dict | None = None,
    db_path: str = "",
) -> Dataset:
    orders: OrderedDict[str, Order] = OrderedDict()
    lines: list[Line] = []
    for o in orders_list:
        orders[o.id] = o
        lines.extend(o.lines)
    ds = Dataset(
        store=store,
        orders=orders,
        lines=lines,
        item_categories=item_categories or {},
        item_meta=item_meta or {},
        unit_conversions=unit_conversions or {},
        price_changes=price_changes or [],
        store_schema_flags=schema_flags or {},
    )
    if db_path:
        ds.db_path = db_path
    return ds


def _mk_order(
    oid: str,
    d: _dt.date,
    items: list[tuple[str, float, float]],
    *,
    status: str = "completed",
    customer: str = "",
    customer_id: str = "",
    unit: str = "cai",
    unit_price: float | None = None,
    imei: str = "",
) -> Order:
    rev = sum(m for _, _, m in items)
    o = Order(
        id=oid,
        date=d,
        status=status,
        revenue=rev,
        customer=customer,
        customer_id=customer_id,
    )
    for name, q, m in items:
        o.lines.append(
            Line(
                order_id=oid,
                date=d,
                item=name,
                qty=q,
                qty_sold=q,
                money=m,
                staff="",
                customer=customer,
                unit=unit,
                status=status,
                unit_price=unit_price,
                imei=imei,
            )
        )
    return o


def test_rc1_khong_giao_duoc_always_cancel_across_sheets():
    assert status_kind("Không giao được") == "cancel"
    assert status_kind("Giao thất bại") == "return"
    assert status_kind("Không thành công") == "return"
    assert status_kind("Chưa thành công") == "return"
    assert status_kind("Khách trả hàng") == "return"

    header = ["Mã đơn", "Ngày", "Tên hàng", "Số lượng", "Thành tiền", "Trạng thái"]
    rows = [
        ["D1", "2026-03-01", "Áo thun", "1", "100000", "Hoàn thành"],
        ["D2", "2026-03-02", "Áo thun", "1", "100000", "Huỷ đơn"],
        ["D3", "2026-03-03", "Áo thun", "1", "100000", "Không giao được"],
        ["D4", "2026-03-04", "Áo thun", "1", "100000", "Không giao được"],
        ["D5", "2026-03-05", "Áo thun", "1", "100000", "Trả lại"],
    ]
    tbl = profile_table("SoBanHang.xlsx", "T03-2026", [header] + rows, 0)
    contract, _ = infer_contract("synth_rc1", tables=[tbl])
    ds = build_dataset(Path("."), "synth_rc1", contract=contract, tables=[tbl])

    assert ds.orders["D2"].status == "cancel"
    assert ds.orders["D3"].status == "cancel"
    assert ds.orders["D4"].status == "cancel"
    assert ds.orders["D5"].status == "return"

    asof = _dt.date(2026, 3, 31)
    cnt, ev_cnt = answer(ds, "Tháng 3/2026 bị hủy mấy đơn?", asof)
    assert ev_cnt.metric == "CANCEL_COUNT"
    assert cnt == 3

    pct, ev_pct = answer(ds, "Tháng 3/2026 tỉ lệ đơn bị hủy là bao nhiêu %?", asof)
    assert ev_pct.metric == "PERCENT"
    assert pct == 60.0


def test_rc2_shorthand_quarter_period_and_comparison():
    asof = _dt.date(2026, 7, 31)
    assert parse_period("Q1/2026 tiem co tat ca bao nhieu don?", asof) == (
        _dt.date(2026, 1, 1),
        _dt.date(2026, 3, 31),
        "QUARTER",
    )
    assert parse_period("Doanh thu q2-2026", asof) == (
        _dt.date(2026, 4, 1),
        _dt.date(2026, 6, 30),
        "QUARTER",
    )
    assert parse_period("q3 nam 2025", asof) == (
        _dt.date(2025, 7, 1),
        _dt.date(2025, 9, 30),
        "QUARTER",
    )
    # Clipped to asof when quarter is in progress
    assert parse_period("Q3/2026 doanh thu bao nhieu?", asof) == (
        _dt.date(2026, 7, 1),
        _dt.date(2026, 7, 31),
        "QUARTER",
    )
    # Bare code / prefix codes must NOT match quarter shorthand
    spq_per = parse_period("Ma SPQ1/2026 gia bao nhieu", asof)
    assert spq_per is None or spq_per[2] != "QUARTER"
    spq2_per = parse_period("Ma SPQ1-2026 gia bao nhieu", asof)
    assert spq2_per is None or spq2_per[2] != "QUARTER"
    spq3_per = parse_period("Ma SPQ1 nam 2026 gia bao nhieu", asof)
    assert spq3_per is None or spq3_per[2] != "QUARTER"
    assert parse_period("Lo Q1 ban duoc bao nhieu", asof) is None

    tp = parse_two_periods("Doanh thu Q1/2026 so voi Q4/2025 tang hay giam bao nhieu %?", asof)
    assert tp == (
        (_dt.date(2026, 1, 1), _dt.date(2026, 3, 31), "QUARTER"),
        (_dt.date(2025, 10, 1), _dt.date(2025, 12, 31), "QUARTER"),
    )

    ds = _make_ds([
        _mk_order("1", _dt.date(2026, 1, 10), [("Cà phê", 1, 30_000)]),
        _mk_order("2", _dt.date(2026, 2, 15), [("Cà phê", 1, 30_000)]),
        _mk_order("3", _dt.date(2026, 3, 20), [("Cà phê", 1, 30_000)]),
    ])
    val, ev = answer(ds, "Q1/2026 tiem co tat ca bao nhieu don?", asof)
    assert ev.metric == "ORDER_COUNT"
    assert val == 3
    assert is_clean_slot_contract({"question": "Q1/2026 tiem co tat ca bao nhieu don?"}, fold("Q1/2026 tiem co tat ca bao nhieu don?"), ev.metric, ev, ds)


def test_rc3_multi_imei_warranty_split_and_dual_sim_dedup(tmp_path):
    db_p = tmp_path / "synth_rc3.sqlite"
    con = sqlite3.connect(db_p)
    con.execute("CREATE TABLE raw_sono_xlsx_bao_hanh(ngay_nhan TEXT, khach TEXT, sdt TEXT, may TEXT, imei TEXT)")
    con.executemany(
        "INSERT INTO raw_sono_xlsx_bao_hanh VALUES (?,?,?,?,?)",
        [
            ("2026-07-10", "Khach A", "0901", "iPhone 15", "111111"),
            # Dual-SIM phone: BOTH IMEIs returned separately -> must count as 1 sold phone!
            ("2026-07-12", "Khach B", "0902", "Galaxy S25", "222222"),
            ("2026-07-20", "Khach B", "0902", "Galaxy S25", "333333"),
            # Future warranty after asof -> excluded
            ("2026-08-05", "Khach C", "0903", "iPhone 14", "444444"),
            # Comma/semicolon multi-IMEI
            ("2026-07-18", "Khach D", "0904", "Xiaomi 14", "555555"),
        ],
    )
    con.commit()
    con.close()

    ds = _make_ds(
        [
            _mk_order("S1", _dt.date(2026, 7, 1), [("iPhone 15", 1, 20_000_000)], imei="111111"),
            _mk_order("S2", _dt.date(2026, 7, 2), [("Galaxy S25", 1, 25_000_000)], imei="222222 / 333333"),
            _mk_order("S3", _dt.date(2026, 7, 3), [("iPhone 14", 1, 15_000_000)], imei="444444"),
            _mk_order("S4", _dt.date(2026, 7, 4), [("Xiaomi 14", 1, 12_000_000)], imei="555555 ; 666666"),
        ],
        schema_flags={"has_warranty": True},
        db_path=str(db_p),
    )
    val, ev = answer(
        ds,
        "Tính đến hôm nay, bao nhiêu máy bán tháng 7/2026 đã được mang tới bảo hành ít nhất một lần?",
        _dt.date(2026, 7, 31),
    )
    assert ev.metric == "PHONE_WARRANTY_SOLD_RETURNED"
    assert val == 3


def test_rc4_import_table_never_overwrites_canonical_unit(tmp_path):
    # Deliberately place chi_tiet_nhap BEFORE san_pham alphabetically with DonViTinh='hộp'
    t_imp = profile_table(
        "pos.sqlite",
        "chi_tiet_nhap",
        [
            ["idcuahang", "maphieunhap", "sothutu", "mahanghoa", "donvitinh", "sl", "dongianhap", "malo", "hansudung"],
            ["s1", "PN01", "1", "SP01", "hộp", "5", "48000", "L1", "2027-01-01"],
            ["s1", "PN01", "2", "SP02", "hộp", "3", "90000", "L2", "2027-01-01"],
        ],
        0,
    )
    t_sp = profile_table(
        "pos.sqlite",
        "san_pham",
        [
            ["MaHangHoa", "TenGoi", "DanhMuc", "DonViCoSo", "GiaVonHang", "GiaBanLe"],
            ["SP01", "Oresol gói", "tiêu hoá", "gói", "1500", "2000"],
            ["SP02", "Panadol viên", "giảm đau", "viên", "800", "1000"],
            ["SP03", "Eugica gói", "ho", "gói", "5000", "6500"],
        ],
        0,
    )
    t_drug = profile_table(
        "pos.sqlite",
        "thong_tin_thuoc",
        [
            ["MaHangHoa", "HoatChat", "KeDon"],
            ["SP01", "Glucose", "0"],
            ["SP02", "Paracetamol", "0"],
        ],
        0,
    )
    t_conv = profile_table(
        "pos.sqlite",
        "don_vi_sp",
        [
            ["MaHangHoa", "TenDonVi", "HeSoQuyDoi"],
            ["SP01", "hộp", "20"],
            ["SP02", "hộp", "100"],
        ],
        0,
    )
    item_rows, _ = extract_catalogs_from_tables([t_imp, t_sp, t_drug, t_conv])
    by_code = {r[2]: r[5] for r in item_rows}
    assert by_code["SP01"] == "gói"
    assert by_code["SP02"] == "viên"
    assert by_code["SP03"] == "gói"

    ds = _make_ds(
        [
            _mk_order("O1", _dt.date(2026, 6, 22), [("Oresol gói", 2, 80_000)], unit="hộp"),
            _mk_order("O2", _dt.date(2026, 6, 23), [("Oresol gói", 5, 10_000)], unit="gói"),
            _mk_order("O3", _dt.date(2026, 6, 24), [("Eugica gói", 3, 19_500)], unit="gói"),
            _mk_order("O4", _dt.date(2026, 6, 24), [("Panadol viên", 1, 100_000)], unit="hộp"),
        ],
        item_meta={
            "oresol goi": {"unit": "gói", "category": "tieu hoa"},
            "eugica goi": {"unit": "gói", "category": "ho"},
            "panadol vien": {"unit": "viên", "category": "giam dau"},
        },
        unit_conversions={
            ("oresol goi", "hop"): (20.0, "goi"),
            ("panadol vien", "hop"): (100.0, "vien"),
        },
    )
    val, ev = answer(ds, "Tuần này bán được tổng cộng bao nhiêu gói rồi ha?", _dt.date(2026, 6, 25))
    assert ev.metric == "UNIT_GENERAL_QTY"
    assert val == 48


def test_rc5_lot_nearest_expiry_can_date_nhat(tmp_path):
    db_p = tmp_path / "synth_rc5.sqlite"
    con = sqlite3.connect(db_p)
    con.execute("CREATE TABLE raw_pos_sqlite_lo_hang(malo TEXT, mahanghoa TEXT, hansudung TEXT, slnhapquydoi TEXT, dongianhap TEXT)")
    con.execute("CREATE TABLE raw_pos_sqlite_san_pham(mahanghoa TEXT, tengoi TEXT, donvicoso TEXT)")
    con.execute("INSERT INTO raw_pos_sqlite_san_pham VALUES ('SP01', 'Augmentin 625mg', 'viên')")
    con.executemany(
        "INSERT INTO raw_pos_sqlite_lo_hang VALUES (?,?,?,?,?)",
        [
            ("L_OLD", "SP01", "2026-07-01", "10", "5000"),
            ("L_NEAR", "SP01", "2027-01-17", "30", "5000"),
            ("L_FAR", "SP01", "2028-05-01", "50", "5000"),
        ],
    )
    con.commit()
    con.close()

    ds = _make_ds(
        [_mk_order("O1", _dt.date(2026, 8, 8), [("Augmentin 625mg", 2, 20_000)])],
        schema_flags={"has_expiry": True, "has_inventory": True},
        db_path=str(db_p),
    )
    q = "Tính tại ngày 08/08/2026, lô Augmentin 625mg cận date nhứt hết hạn ngày nào?"
    val, ev = answer(ds, q, _dt.date(2026, 8, 8))
    assert ev.metric == "LOT_NEAREST_EXPIRY"
    assert val == "2027-01-17"
    assert is_clean_slot_contract({"question": q}, fold(q), ev.metric, ev, ds)


def test_rc6_price_change_lowercase_table_and_qprice_selection():
    # Part (a): lowercase SQLite header without old_price column
    t_sp = profile_table(
        "pos.sqlite",
        "san_pham",
        [["mahanghoa", "tengoi", "donvicoso"], ["SP65", "Acyclovir kem 5%", "tuýp"]],
        0,
    )
    t_lsg = profile_table(
        "pos.sqlite",
        "lich_su_gia",
        [
            ["idcuahang", "mahanghoa", "ngayapdung", "giabanle"],
            ["s1", "SP65", "2025-04-01", "17000"],
            ["s1", "SP65", "2025-08-25", "18000"],
            ["s1", "SP65", "2025-12-31", "19000"],
        ],
        0,
    )
    pcs_out = extract_price_changes([t_sp, t_lsg])
    assert pcs_out == [
        ("acyclovir kem 5%", "2025-04-01", None, 17000.0),
        ("acyclovir kem 5%", "2025-08-25", 17000.0, 18000.0),
        ("acyclovir kem 5%", "2025-12-31", 18000.0, 19000.0),
    ]

    # Part (b): Select price change matching q_price (18.000 vs 19.000), ignoring '14 ngay'
    orders = []
    # Before 2025-08-25: 10 days x 4 units = 40
    for off in range(1, 11):
        orders.append(_mk_order(f"B{off}", _dt.date(2025, 8, 25) - _dt.timedelta(days=off), [("Acyclovir kem 5%", 4, 68_000)], unit_price=17000))
    # After 2025-08-25 (30d window): 20 units -> -50.0%
    for off in range(0, 10):
        orders.append(_mk_order(f"A{off}", _dt.date(2025, 8, 25) + _dt.timedelta(days=off), [("Acyclovir kem 5%", 2, 36_000)], unit_price=18000))
    # Before 2025-12-31 (14d window): 200 units at 18000 -> -50.0% after 2025-12-31
    for off in range(1, 11):
        orders.append(_mk_order(f"B19_{off}", _dt.date(2025, 12, 31) - _dt.timedelta(days=off), [("Acyclovir kem 5%", 20, 360_000)], unit_price=18000))
    # After 2025-12-31: 100 units (would give wrong answer for q18 if 19000 picked!)
    for off in range(0, 10):
        orders.append(_mk_order(f"C{off}", _dt.date(2025, 12, 31) + _dt.timedelta(days=off), [("Acyclovir kem 5%", 10, 190_000)], unit_price=19000))

    ds = _make_ds(
        orders,
        price_changes=[
            {"item": "acyclovir kem 5%", "date": _dt.date(2025, 4, 1), "old_price": None, "new_price": 17000.0},
            {"item": "acyclovir kem 5%", "date": _dt.date(2025, 8, 25), "old_price": 17000.0, "new_price": 18000.0},
            {"item": "acyclovir kem 5%", "date": _dt.date(2025, 12, 31), "old_price": 18000.0, "new_price": 19000.0},
        ],
    )
    asof_test = _dt.date(2026, 1, 15)
    q18 = "Kể từ ngày Acyclovir kem 5% tăng giá lên 18.000đ/tuýp, số tuýp bán trong 30 ngày đầu so với 30 ngày ngay trước đó nhiều hơn hay ít hơn bao nhiêu phần trăm?"
    val18, ev18 = answer(ds, q18, asof_test)
    assert ev18.metric == "PRICE_CHANGE_EFFECT"
    assert val18 == -50.0

    q19 = "Từ khi Acyclovir kem 5% lên 19.000 đồng, 14 ngày đầu bán thay đổi bao nhiêu % so với 14 ngày trước?"
    val19, ev19 = answer(ds, q19, asof_test)
    assert ev19.metric == "PRICE_CHANGE_EFFECT"
    assert val19 == -50.0  # picks 2025-12-31 instead of 2025-08-25!


def test_rc7_tu_mung_1_mtd_period_and_compare():
    asof = _dt.date(2025, 8, 8)
    assert parse_period("doanh thu tu mung 1 toi het hom nay", asof) == (
        _dt.date(2025, 8, 1),
        _dt.date(2025, 8, 8),
        "THIS_MONTH",
    )
    assert parse_period("từ ngày mùng 1 đến hôm nay có mấy đơn?", asof) == (
        _dt.date(2025, 8, 1),
        _dt.date(2025, 8, 8),
        "THIS_MONTH",
    )
    assert parse_period("từ ngày 1 tới nay bán được bao nhiêu?", asof) == (
        _dt.date(2025, 8, 1),
        _dt.date(2025, 8, 8),
        "THIS_MONTH",
    )
    # Must NOT map "tu mung 1 thang 7" to August THIS_MONTH
    per_jul = parse_period("doanh thu tu mung 1 thang 7", asof)
    assert per_jul is not None and per_jul[0].month == 7

    ds = _make_ds([
        # Prev MTD: 2025-07-01 .. 2025-07-08 = 200_000
        _mk_order("P1", _dt.date(2025, 7, 2), [("Cà phê", 2, 200_000)]),
        # Post-cutoff in July (2025-07-15) must NOT enter MTD comparison
        _mk_order("P2", _dt.date(2025, 7, 15), [("Cà phê", 5, 500_000)]),
        # Curr MTD: 2025-08-01 .. 2025-08-08 = 150_000 -> (150 - 200)/200 = -25.0%
        _mk_order("C1", _dt.date(2025, 8, 3), [("Cà phê", 1, 100_000)]),
        _mk_order("C2", _dt.date(2025, 8, 8), [("Cà phê", 1, 50_000)]),
    ])
    val, ev = answer(
        ds,
        "xem jup mik, dthu shop mk tu mung 1 toi het hom nay so vs cung ky thang trc cao hay thap hon bnhiu %",
        asof,
    )
    assert ev.metric == "PERIOD_COMPARE_PCT"
    assert val == -25.0


def test_rc8_unified_customer_bucketing_across_all_handlers(tmp_path):
    db_p = tmp_path / "synth_rc8.sqlite"
    con = sqlite3.connect(db_p)
    con.execute("CREATE TABLE raw_pos_sqlite_khach_hang(makhachhang TEXT, tengoi TEXT)")
    con.executemany(
        "INSERT INTO raw_pos_sqlite_khach_hang VALUES (?,?)",
        [
            ("KH01", "Diệp Linh Dũng"),
            ("KH02", "Diệp Linh Dũng"),
            ("KH03", "Hứa Bảo Trung"),
            ("KH04", "Ngô Hồng Duy"),
            ("KH05", "Tăng Hùng Hà"),
            ("KH06", "Hồ Cường Hùng"),
            ("KH07", "Lê Lan Anh"),
        ],
    )
    con.commit()
    con.close()

    # Build a synthetic store where:
    # - KH01 & KH02 share exact same name "Diệp Linh Dũng" -> MUST stay separate!
    # - KH03 has 3 orders -> wins TOP_CUSTOMER by order count over KH01 (2) + KH02 (2)!
    # - KH04 has unaccented + phone variants -> merges cleanly and picks "Ngô Hồng Duy"!
    # - KH05 has phone-variant cancellations -> wins CUST_CANCEL with 3 cancels!
    # - KH06 is coded as raw "KH0006" / "KH06" -> resolves via raw_*khach* to "Hồ Cường Hùng" and wins CUST_SOP!
    # - Walk-ins ("Khách lẻ", "kl - 0901234567") are excluded despite highest counts/revenue!
    d0 = _dt.date(2026, 5, 1)
    orders = [
        _mk_order("W1", d0, [("Sp", 1, 9_000_000)], customer="Khách lẻ"),
        _mk_order("W2", d0, [("Sp", 1, 9_000_000)], customer="kl - 0901 234 567"),
        _mk_order("A1", _dt.date(2026, 5, 2), [("Sp", 1, 100_000)], customer="Diệp Linh Dũng", customer_id="KH01"),
        _mk_order("A2", _dt.date(2026, 5, 3), [("Sp", 1, 100_000)], customer="Diệp Linh Dũng", customer_id="KH01"),
        _mk_order("B1", _dt.date(2026, 5, 4), [("Sp", 1, 100_000)], customer="Diệp Linh Dũng", customer_id="KH02"),
        _mk_order("B2", _dt.date(2026, 5, 5), [("Sp", 1, 100_000)], customer="Diệp Linh Dũng", customer_id="KH02"),
        _mk_order("C1", _dt.date(2026, 5, 6), [("Sp", 1, 50_000)], customer="KH03", customer_id="KH03"),
        _mk_order("C2", _dt.date(2026, 5, 6), [("Sp", 1, 50_000)], customer="Hứa Bảo Trung", customer_id="KH03"),
        _mk_order("C3", _dt.date(2026, 5, 6), [("Sp", 1, 50_000)], customer="Hứa Bảo Trung", customer_id="KH03"),
        _mk_order("C4", _dt.date(2026, 5, 6), [("Sp", 1, 50_000)], customer="Hứa Bảo Trung", customer_id="KH03"),
        _mk_order("C5", _dt.date(2026, 5, 6), [("Sp", 1, 50_000)], customer="Hứa Bảo Trung", customer_id="KH03"),
        _mk_order("D1", _dt.date(2026, 5, 7), [("Sp", 1, 300_000)], customer="Ngo Hong Duy", customer_id="KH04"),
        _mk_order("D2", _dt.date(2026, 5, 8), [("Sp", 1, 300_000)], customer="Ngô Hồng Duy - 0915 114 316", customer_id="KH04"),
        _mk_order("D3", _dt.date(2026, 5, 9), [("Sp", 1, 300_000)], customer="Ngô Hồng Duy (0915114316)", customer_id="KH04"),
        _mk_order("D4", _dt.date(2026, 5, 10), [("Sp", 1, 300_000)], customer="Ngô Hồng Duy", customer_id="KH04"),
        _mk_order("E1", _dt.date(2026, 5, 11), [("Sp", 1, 100_000)], status="cancel", customer="Tăng Hùng Hà (0986246709)", customer_id="KH05"),
        _mk_order("E2", _dt.date(2026, 5, 12), [("Sp", 1, 100_000)], status="cancel", customer="Tăng Hùng Hà 0986246709", customer_id="KH05"),
        _mk_order("E3", _dt.date(2026, 5, 13), [("Sp", 1, 100_000)], status="cancel", customer="Tang Hung Ha", customer_id="KH05"),
        _mk_order("F1", _dt.date(2026, 5, 14), [("Sp", 1, 500_000)], customer="KH06", customer_id="KH06"),
        _mk_order("F2", _dt.date(2026, 5, 15), [("Sp", 1, 500_000)], customer="KH06", customer_id="KH06"),
        _mk_order("F3", _dt.date(2026, 5, 16), [("Sp", 1, 500_000)], customer="KH06", customer_id="KH06"),
        _mk_order("G1", _dt.date(2026, 5, 17), [("Sp", 1, 10_000)], customer="Lê Lan Anh", customer_id="KH07"),
    ]
    ds = _make_ds(orders, db_path=str(db_p))
    asof = _dt.date(2026, 5, 31)

    v_ord, ev_ord = answer(ds, "Tháng 5/2026 ai là khách mua nhiều đơn nhất?", asof)
    assert ev_ord.metric == "TOP_CUSTOMER"
    assert v_ord == "Hứa Bảo Trung"

    # Also verify missing-space typo 'nhiềuđơn' routes to by_orders=True
    v_ord_typo, ev_ord_typo = answer(ds, "Tháng 5/2026 ai là khách mua nhiềuđơn nhất quán z?", asof)
    assert ev_ord_typo.metric == "TOP_CUSTOMER"
    assert v_ord_typo == "Hứa Bảo Trung"

    v_rev, ev_rev = answer(ds, "Tháng 5/2026 khách nào chi tiêu nhiều tiền nhất?", asof)
    assert ev_rev.metric == "TOP_CUSTOMER"
    assert v_rev == "Hồ Cường Hùng"

    v_loyal, ev_loyal = answer(ds, "Tháng 5/2026 ai là khách trung thành nhất?", asof)
    assert ev_loyal.metric == "CUST_LOYAL"
    assert v_loyal == "Ngô Hồng Duy"

    v_cancel, ev_cancel = answer(ds, "Tháng 5/2026 ai là khách hay đổi ý nhất?", asof)
    assert ev_cancel.metric == "CUST_CANCEL"
    assert v_cancel == "Tăng Hùng Hà"

    v_sop, ev_sop = answer(ds, "Khách sộp nhất tháng 5/2026 là ai?", asof)
    assert ev_sop.metric == "CUST_SOP"
    assert v_sop == "Hồ Cường Hùng"

    # Also test ID-less store: accent-insensitive + phone stripping merge cleanly
    ds_noid = _make_ds([
        _mk_order("1", _dt.date(2026, 5, 1), [("Sp", 1, 100_000)], customer="Tran Van An 0901234567"),
        _mk_order("2", _dt.date(2026, 5, 2), [("Sp", 1, 150_000)], customer="Trần Văn An"),
        _mk_order("3", _dt.date(2026, 5, 3), [("Sp", 1, 200_000)], customer="Lê Thị Bình"),
        _mk_order("4", _dt.date(2026, 5, 4), [("Sp", 1, 50_000)], customer="Phạm Văn Cường"),
        _mk_order("5", _dt.date(2026, 5, 5), [("Sp", 1, 50_000)], customer="Hoàng Minh Đức"),
        _mk_order("6", _dt.date(2026, 5, 6), [("Sp", 1, 50_000)], customer="Đỗ Thu Hà"),
        _mk_order("7", _dt.date(2026, 5, 7), [("Sp", 1, 50_000)], customer="Vũ Ngọc Khánh"),
    ])
    v_noid, ev_noid = answer(ds_noid, "Tháng 5/2026 khách nào mua nhiều tiền nhất?", asof)
    assert ev_noid.metric == "TOP_CUSTOMER"
    assert v_noid == "Trần Văn An"


def test_rc6_signed_percent_nhieu_hay_it_hon_passes_post_check():
    qwen_dir = str(Path(__file__).resolve().parents[2] / "qwen_pipeline")
    if qwen_dir not in sys.path:
        sys.path.insert(0, qwen_dir)
    from dm.text import nq
    from qwen_verifier import semantic_post_check

    q = "Từ khi Bạc xỉu (M) lên 35.000 đồng/ly, 14 ngày đầu bán nhiều hay ít ly hơn 14 ngày liền trước mấy % z?"
    ok, _, reason = semantic_post_check(
        question=q,
        fq=nq(q),
        pred_type="percent",
        pred_val=-9.24,
        source="engine",
        metric="PRICE_CHANGE_EFFECT",
    )
    assert ok, reason
