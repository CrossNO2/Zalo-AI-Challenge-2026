from collections import OrderedDict
import datetime as _dt

from dm.dataset import Dataset, Line, Order
from dm.engine import answer, is_clean_slot_contract
from dm.item_identity import norm_unit_space
from dm.text import nq, parse_period, parse_two_periods, prev_period_bounds


def _make_ds(orders_list, *, item_categories=None, store="syn_store"):
    orders = OrderedDict()
    lines = []
    for o in orders_list:
        orders[o.id] = o
        lines.extend(o.lines)
    return Dataset(
        store=store,
        orders=orders,
        lines=lines,
        item_categories=item_categories or {},
    )


def _mk_order(
    oid: str,
    d: _dt.date,
    items: list[tuple[str, float, float]],
    *,
    status: str = "completed",
    discount: float = 0.0,
    total_payable: float | None = None,
    paid: float | None = None,
    debt: float | None = None,
    customer: str = "",
):
    rev = sum(m for _, _, m in items)
    o = Order(
        id=oid,
        date=d,
        status=status,
        revenue=rev,
        customer=customer,
        discount=discount,
        total_payable=total_payable,
        paid=paid,
        debt=debt,
    )
    for name, qty, m in items:
        o.lines.append(
            Line(
                order_id=oid,
                date=d,
                money=m,
                status=status,
                item=name,
                qty=qty,
                qty_sold=qty,
                staff="",
                customer=customer,
                unit="cái",
            )
        )
    return o


def test_unit_spacing_and_teencode_normalization():
    assert norm_unit_space("Tinh dầu 30 ml") == "Tinh dầu 30ml"
    assert norm_unit_space("Panadol 500 mg hộp") == "Panadol 500mg hộp"
    assert "nhan vien" in nq("Nhân diên bans nhiều")
    assert "ban" in nq("bans tieenf nhieeuf")


def test_lunar_tet_yoy_and_explicit_range_periods():
    asof = _dt.date(2026, 6, 30)
    s, e, lbl = parse_period("Dịp Tết 2026 tiệm bán được bao nhiêu?", asof)
    ps, pe, plbl = prev_period_bounds(s, e, lbl, nq("Dịp Tết 2026 so với cùng kỳ năm ngoái"))
    assert ps == _dt.date(2025, 1, 22)
    assert pe == _dt.date(2025, 2, 7)

    p2 = parse_two_periods("So với tháng 1/2026 thì tháng 2/2026 doanh thu thay đổi ra sao?", asof)
    assert p2 is not None
    (new_s, new_e, _), (old_s, old_e, _) = p2
    assert (new_s, new_e) == (_dt.date(2026, 2, 1), _dt.date(2026, 2, 28))
    assert (old_s, old_e) == (_dt.date(2026, 1, 1), _dt.date(2026, 1, 31))

    rs, re_, _ = parse_period("Từ tháng 1/2026 đến hết 3/2026 có bao nhiêu đơn?", asof)
    assert (rs, re_) == (_dt.date(2026, 1, 1), _dt.date(2026, 3, 31))


def test_category_before_item_substring_and_cat_order_qty():
    ds = _make_ds(
        [
            _mk_order("O1", _dt.date(2025, 5, 1), [("Trà sữa trân châu", 2, 70000)]),
            _mk_order("O2", _dt.date(2025, 5, 2), [("Trà sữa", 1, 30000), ("Cà phê sữa", 1, 25000)]),
            _mk_order("O3", _dt.date(2025, 5, 3), [("Cà phê đen", 3, 75000)]),
        ],
        item_categories={
            "Trà sữa": "Trà sữa",
            "Trà sữa trân châu": "Trà sữa",
            "Cà phê sữa": "Cà phê",
            "Cà phê đen": "Cà phê",
        },
    )
    asof = _dt.date(2025, 5, 31)
    pct_val, pct_ev = answer(ds, "Nhóm Trà sữa chiếm bao nhiêu % doanh thu tháng 5/2025?", asof)
    assert pct_ev.metric == "CATEGORY_PCT"
    assert abs(float(pct_val) - 50.0) < 0.1

    cnt_val, cnt_ev = answer(ds, "Tháng 5/2025 nhóm Trà sữa có bao nhiêu đơn?", asof)
    assert cnt_ev.metric == "CATEGORY_ORDER_COUNT"
    assert cnt_val == 2

    qty_val, qty_ev = answer(ds, "Tháng 5/2025 nhóm Cà phê bán được bao nhiêu ly?", asof)
    assert qty_ev.metric == "CATEGORY_QTY"
    assert qty_val == 4


def test_unsold_la_e_guard_and_dialect_aliases():
    ds = _make_ds(
        [
            _mk_order("O1", _dt.date(2025, 5, 10), [("Lẩu gà lá é", 4, 1000000)]),
            _mk_order("O2", _dt.date(2025, 5, 11), [("Cháo nghêu", 3, 150000)]),
            _mk_order("O3", _dt.date(2025, 5, 12), [("Đậu hũ chiên giòn", 2, 80000)]),
            _mk_order("O4", _dt.date(2025, 5, 13), [("Canh chua cá lóc", 1, 90000)]),
        ]
    )
    asof = _dt.date(2025, 5, 31)
    val_lae, ev_lae = answer(ds, "Tháng 5/2025 Lẩu gà lá é bán được bao nhiêu phần?", asof)
    assert ev_lae.metric == "ITEM_QTY"
    assert val_lae == 4

    val_ngao, _ = answer(ds, "Tháng 5/2025 Cháo ngao bán được mấy tô?", asof)
    assert val_ngao == 3

    val_dau, _ = answer(ds, "Tháng 5/2025 Đậu phụ rán giòn bán được bao nhiêu phần?", asof)
    assert val_dau == 2

    val_ca, _ = answer(ds, "Tháng 5/2025 Canh chua cá tràu bán được mấy tô?", asof)
    assert val_ca == 1


def test_trend_bool_decrease_polarity():
    ds_down = _make_ds(
        [
            _mk_order("O1", _dt.date(2026, 1, 10), [("A", 1, 300000)]),
            _mk_order("O2", _dt.date(2026, 2, 10), [("A", 1, 200000)]),
            _mk_order("O3", _dt.date(2026, 3, 10), [("A", 1, 100000)]),
        ]
    )
    asof = _dt.date(2026, 4, 15)
    v_down, ev_down = answer(ds_down, "Doanh thu 3 tháng 1, 2, 3/2026 có sụt giảm liên tiếp không?", asof)
    assert ev_down.metric == "TREND_BOOL"
    assert v_down is True

    v_up, ev_up = answer(ds_down, "Doanh thu 3 tháng 1, 2, 3/2026 có tăng dần liên tiếp không?", asof)
    assert ev_up.metric == "TREND_BOOL"
    assert v_up is False


def test_profit_rong_and_top_profit_routing():
    ds = _make_ds(
        [
            _mk_order("O1", _dt.date(2026, 2, 5), [("Cà phê sữa", 2, 60000)]),
            _mk_order("O2", _dt.date(2026, 2, 6), [("Trà đào", 5, 200000)]),
        ]
    )
    ds.lines[0].cost_price = 10000.0
    ds.lines[1].cost_price = 15000.0
    asof = _dt.date(2026, 2, 28)

    v_top, ev_top = answer(ds, "Tháng 2/2026 mặt hàng nào cho lợi cao nhất?", asof)
    assert ev_top.metric == "TOP_PROFIT_ITEM"
    assert v_top == "Trà đào"

    v_gross, ev_gross = answer(ds, "Tháng 2/2026 lợi nhuận gộp được bao nhiêu?", asof)
    assert ev_gross.metric == "GROSS_PROFIT"
    assert v_gross == 165000

    # Without an expense table in SQLite, NET_PROFIT safely abstains instead of misreporting gross profit
    v_net, ev_net = answer(ds, "Tháng 2/2026 lợi nhuận ròng được bao nhiêu?", asof)
    assert v_net is None and ev_net.metric != "GROSS_PROFIT"

    # "trống" must NOT trigger \brong\b net profit when no profit question asked
    _, ev_empty = answer(ds, "Doanh thu có trống ngày nào trong tháng 2/2026 không?", asof)
    assert ev_empty.metric != "NET_PROFIT"


def test_phone_tier_prefix_and_net_payable_vs_tradein():
    ds = _make_ds(
        [
            _mk_order("O1", _dt.date(2026, 1, 10), [("iPhone 15 128GB", 2, 30000000)], total_payable=25000000, paid=25000000),
            _mk_order("O2", _dt.date(2026, 1, 11), [("iPhone 15 Pro 128GB", 3, 60000000)], total_payable=50000000, paid=50000000),
            _mk_order("O3", _dt.date(2026, 1, 12), [("iPhone 15 Pro Max 256GB", 1, 30000000)], total_payable=28000000, paid=28000000),
        ]
    )
    ds.extra["tradein"] = [{"date": _dt.date(2026, 1, 10), "money": 17000000.0}]
    asof = _dt.date(2026, 1, 31)
    q_ip15, ev_ip15 = answer(ds, "Tháng 1/2026 bán được bao nhiêu chiếc iPhone 15?", asof)
    assert ev_ip15.metric == "ITEM_QTY"
    assert q_ip15 == 2

    val_pay, ev_pay = answer(ds, "Tháng 1/2026 tổng tiền khách phải trả sau khi trừ thu cũ là bao nhiêu?", asof)
    assert ev_pay.metric == "NET_PAYABLE_TOTAL"
    assert val_pay == 103000000


def test_contract_th3_month_not_weekday():
    ds = _make_ds([_mk_order("O1", _dt.date(2026, 3, 5), [("Cà phê", 1, 30000)])])
    asof = _dt.date(2026, 5, 1)
    val, ev = answer(ds, "Th3/2026 tiệm có doanh thu bao nhiêu?", asof)
    assert val == 30000
    assert is_clean_slot_contract({"id": "t1", "question": "Th3/2026 tiệm có doanh thu bao nhiêu?"}, nq("Th3/2026 tiệm có doanh thu bao nhiêu?"), ev.metric, ev, ds)


def test_wave2_polish_fixes():
    # 1. Category % with "tỉ trọng" and category name containing "giảm"
    ds_cat = _make_ds(
        [
            _mk_order("O1", _dt.date(2026, 2, 5), [("Paracetamol", 1, 20000)]),
            _mk_order("O2", _dt.date(2026, 2, 6), [("Vitamin C", 1, 80000)]),
        ],
        item_categories={"Paracetamol": "Giảm đau hạ sốt", "Vitamin C": "Vitamin"},
    )
    val_pct, ev_pct = answer(ds_cat, "Tỉ trọng của nhóm giảm đau hạ sốt trong doanh thu tháng 2/2026 là bao nhiêu %?", _dt.date(2026, 2, 28))
    assert ev_pct.metric == "CATEGORY_PCT"
    assert abs(float(val_pct) - 20.0) < 0.05
    assert is_clean_slot_contract({"type": "percent"}, nq("Tỉ trọng của nhóm giảm đau hạ sốt trong doanh thu tháng 2/2026 là bao nhiêu %?"), ev_pct.metric, ev_pct, ds_cat)

    # 2. Item guards: Tôn (\bton\b), nhôm (\bnhom\b), Ajinomoto (\bno\b), Total (brand)
    ds_it = _make_ds(
        [
            _mk_order("O1", _dt.date(2026, 4, 1), [("Tôn lạnh Hoa Sen 0.4mm", 10, 1000000)]),
            _mk_order("O2", _dt.date(2026, 4, 2), [("Bột ngọt Ajinomoto 400g", 5, 250000)]),
            _mk_order("O3", _dt.date(2026, 4, 3), [("Thước thủy nhôm Total 60cm", 4, 380000)]),
        ]
    )
    asof = _dt.date(2026, 4, 30)
    v1, e1 = answer(ds_it, "Doanh thu của Tôn lạnh Hoa Sen 0.4mm trong tháng 4/2026 là bao nhiêu?", asof)
    assert e1.metric == "ITEM_REVENUE" and v1 == 1000000 and is_clean_slot_contract({"type": "number"}, nq("Doanh thu của Tôn lạnh Hoa Sen 0.4mm trong tháng 4/2026 là bao nhiêu?"), e1.metric, e1, ds_it)
    v2, e2 = answer(ds_it, "Tháng 4/2026 bán Bột ngọt Ajinomoto 400g được bao nhiêu tiền?", asof)
    assert e2.metric == "ITEM_REVENUE" and v2 == 250000
    v3, e3 = answer(ds_it, "Trong tháng 4/2026 cửa hàng bán được mấy cái Thước thủy nhôm Total 60cm?", asof)
    assert e3.metric == "ITEM_QTY" and v3 == 4

    # 3. Unsold count phrasing ("bị ế", "ế hẳn", "không bán ra được") + ITEMS_ABOVE ("N đơn khác nhau trở lên")
    ds_u = _make_ds(
        [
            _mk_order("O0", _dt.date(2026, 3, 15), [("Bánh A", 1, 10000), ("Bánh B", 1, 10000)]),
            _mk_order("O1", _dt.date(2026, 4, 1), [("Bánh A", 1, 10000)]),
            _mk_order("O2", _dt.date(2026, 4, 2), [("Bánh A", 1, 10000)]),
        ]
    )
    vu, eu = answer(ds_u, "Từ 01/04/2026 đến hết 05/04/2026, bao nhiêu mặt hàng bị ế?", _dt.date(2026, 4, 10))
    assert eu.metric == "UNSOLD_ITEMS" and vu == 1
    vi, ei = answer(ds_u, "Tháng 4/2026 có mấy mặt hàng được mua ở 2 đơn khác nhau trở lên?", _dt.date(2026, 4, 10))
    assert ei.metric == "ITEMS_ABOVE" and vi == 1

    # 4. UGQ with empty line unit + item_meta unit + "số <unit>" + particle "ta" + "theo cây"
    ds_ugq = _make_ds(
        [
            _mk_order("O1", _dt.date(2026, 4, 9), [("Thuốc gói A", 25, 50000)]),
            _mk_order("O2", _dt.date(2026, 4, 9), [("Bút bi B", 3, 15000)]),
        ]
    )
    ds_ugq.lines[0].unit = ""
    ds_ugq.lines[0].qty_sold = 1.0
    ds_ugq.lines[1].unit = "cây"
    ds_ugq.item_meta = {
        "thuoc goi a": {"item_name": "Thuốc gói A", "unit": "gói"},
        "but bi b": {"item_name": "Bút bi B", "unit": "cây"},
    }
    vg, eg = answer(ds_ugq, "Số gói bán được hôm qua là bao nhiêu, cộng mọi mặt hàng tính theo gói ta?", _dt.date(2026, 4, 10))
    assert eg.metric == "UNIT_GENERAL_QTY" and vg == 25
    vc, ec = answer(ds_ugq, "Cộng mọi mặt hàng tính theo cây, hôm qua bán ra được mấy cây ạ?", _dt.date(2026, 4, 10))
    assert ec.metric == "UNIT_GENERAL_QTY" and vc == 3


def test_wave2_public_regression_fixes():
    asof = _dt.date(2026, 5, 1)

    # 1. PEAK_DAY "bữa nào ... nhứt" + PERIOD_COMPARE_PCT "xo với" + ITEM_SYNONYMS "hoa quả" <-> "trái cây"
    ds = _make_ds([
        _mk_order("O1", _dt.date(2026, 3, 10), [("Trái cây nghiền HiPPiS 100g", 2, 100000)]),
        _mk_order("O2", _dt.date(2026, 4, 15), [("Trái cây nghiền HiPPiS 100g", 3, 150000)]),
    ])
    vp, ep = answer(ds, "Tháng 4/2026 bữa nào tiệm bán được nhiều tiền nhứt?", asof)
    assert ep.metric == "PEAK_DAY" and vp == "2026-04-15"

    vg, eg = answer(ds, "Doanh thu tháng 4/2026 tăng dảm bao nhiêu % xo với tháng liền trước?", asof)
    assert eg.metric in ("PERCENT", "PERIOD_COMPARE_PCT") and abs(float(vg) - 50.0) < 0.05

    vi, ei = answer(ds, "Tháng 4/2026 bán Hoa quả nghiền HiPPiS 100g được bao nhiêu tiền?", asof)
    assert ei.metric == "ITEM_REVENUE" and vi == 150000

    # 2. UGQ "bán tổng cộng mấy gói"
    ds_g = _make_ds([_mk_order("G1", _dt.date(2026, 4, 20), [("Mì A", 5, 25000)])])
    ds_g.lines[0].unit = "gói"
    vugq, eugq = answer(ds_g, "30 ngày gần nhất tiệm bán tổng cộng mấy gói z?", asof)
    assert eugq.metric == "UNIT_GENERAL_QTY" and vugq == 5

    # 3. Commission table/scalar/top with staff_codes mapping full names + "huê hồng"
    o1 = _mk_order("M1", _dt.date(2026, 4, 5), [("Thay nhớt", 1, 1000000)])
    o1.staff = "Hà Loan Đạt"
    o2 = _mk_order("M2", _dt.date(2026, 4, 6), [("Vá xe", 1, 500000)])
    o2.staff = "Đoàn Bảo Phúc"
    ds_m = _make_ds([o1, o2])
    ds_m.staff_codes = {"ha loan dat": "Hà Loan Đạt", "doan bao phuc": "Đoàn Bảo Phúc"}
    ds_m._raw_table_names_cache = ["raw_danhsachtho_xlsx_sheet1"]
    ds_m._raw_rows_cache = {
        "raw_danhsachtho_xlsx_sheet1": (
            [
                {"ho_ten": "Hà Loan Đạt", "hoa_hong": "30"},
                {"ho_ten": "Đoàn Bảo Phúc", "hoa_hong": "20"},
            ],
            ["ho_ten", "hoa_hong"],
        )
    }
    vtbl, etbl = answer(ds_m, "Bảng hoa hồng thợ tháng 4/2026, xếp cao xuống thấp", asof)
    assert etbl.metric == "STAFF_COMMISSION_TABLE"
    assert vtbl["rows"] == [["Hà Loan Đạt", 300000], ["Đoàn Bảo Phúc", 100000]]
    vsc, esc = answer(ds_m, "Tháng 4/2026 thợ Đoàn Bảo Phúc lãnh bao nhiêu tiền huê hồng?", asof)
    assert esc.metric == "STAFF_COMMISSION" and vsc == 100000
    vtop, etop = answer(ds_m, "Tháng 4/2026 thợ mô hoa hồng cao nhất?", asof)
    assert etop.metric == "TOP_COMMISSION_STAFF" and vtop == "Hà Loan Đạt"

    # 4. Phone: 3 dòng máy, cả máy mới lẫn máy cũ, trung bình mỗi máy, % thu máy cũ
    ds_ph = _make_ds(
        [
            _mk_order("P1", _dt.date(2026, 4, 2), [("iPhone 15 128GB", 2, 30000000)]),
            _mk_order("P2", _dt.date(2026, 4, 3), [("iPhone 14 cũ", 1, 10000000)]),
            _mk_order("P3", _dt.date(2026, 4, 4), [("Xiaomi Redmi Note 14", 3, 18000000)]),
            _mk_order("P4", _dt.date(2026, 4, 5), [("Samsung A55", 1, 8000000)]),
        ]
    )
    ds_ph.extra = {"tradein": [{"date": _dt.date(2026, 4, 3), "money": 3000000}]}
    vm, em = answer(ds_ph, "Tháng 4/2026, 3 dòng máy nào bán được nhiều máy nhất?", asof)
    assert em.metric == "PHONE_TOP_MODELS" and isinstance(vm, list) and len(vm) == 3
    vq, eq = answer(ds_ph, "Tháng 4/2026 bán ra tất cả bao nhiêu chiếc điện thoại, cả máy mới lẫn máy cũ?", asof)
    assert eq.metric == "PHONE_QTY" and vq == 7
    va, ea = answer(ds_ph, "Tháng 4/2026 tiệm bán điện thoại, tính cả máy mới lẫn máy cũ, trung bình mỗi máy giá bao nhiêu?", asof)
    assert ea.metric == "PHONE_AVG_PRICE" and va == round(66000000 / 7)
    vpct, epct = answer(ds_ph, "Tháng 4/2026 bao nhiêu % đơn hàng có thu máy cũ?", asof)
    assert epct.metric == "PHONE_TRADEIN_PCT" and abs(float(vpct) - 25.0) < 0.05


