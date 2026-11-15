import datetime as _dt
from collections import OrderedDict, defaultdict
from pathlib import Path

from dm.dataset import Dataset, Line, Order, build_dataset
from dm.engine import answer
from dm.infer import infer_contract
from dm.schema import profile_table


def _make_ds(
    orders_list,
    *,
    item_categories=None,
    store="syn_store",
    extra=None,
    schema_flags=None,
    item_meta=None,
):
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
        extra=extra or {},
        store_schema_flags=schema_flags or {},
        item_meta=item_meta or {},
    )


def _mk_order(
    oid: str,
    d: _dt.date,
    items: list[tuple[str, float, float]],
    *,
    status: str = "completed",
    discount: float = 0.0,
    shipping_fee: float = 0.0,
    total_payable: float | None = None,
    paid: float | None = None,
    debt: float | None = None,
    customer: str = "",
    payment_method: str = "",
    channel: str = "",
    hour: int | None = None,
    unit: str = "cai",
):
    rev = sum(m for _, _, m in items)
    o = Order(
        id=oid,
        date=d,
        status=status,
        revenue=rev,
        customer=customer,
        payment_method=payment_method,
        channel=channel,
        discount=discount,
        shipping_fee=shipping_fee,
        total_payable=total_payable,
        paid=paid,
        debt=debt,
        hour=hour,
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
            )
        )
    return o


def test_bug1_pay_chan_list_and_xi_o_di():
    ds = _make_ds(
        [
            _mk_order("1", _dt.date(2026, 9, 5), [("Item A", 1, 200_000)], channel="Zalo OA", payment_method="COD"),
            _mk_order("2", _dt.date(2026, 9, 10), [("Item A", 2, 500_000)], channel="Tại quầy", payment_method="Ví điện tử"),
            _mk_order("3", _dt.date(2026, 9, 12), [("Item A", 1, 150_000)], channel="Điện thoại", payment_method="COD"),
        ]
    )
    asof = _dt.date(2026, 9, 19)

    val1, ev1 = answer(ds, "Th này đơn bán qua Zalo OA dthu bnhiu, còn đơn bán tại quầy bnhiu?", asof)
    assert ev1.metric == "PAY_CHAN_LIST"
    assert val1 == [200_000, 500_000]

    val2, ev2 = answer(ds, "9/2026 dthu don tai quay bao nhieu, don qua dien thoai bao nhieu?", asof)
    assert ev2.metric == "PAY_CHAN_LIST"
    assert val2 == [500_000, 150_000]

    val3, ev3 = answer(ds, "Th9/2026, dthu các đơn trả xi ô đi và các đơn trả ví điện tử lần lượt là bnhiu?", asof)
    assert ev3.metric == "PAY_CHAN_LIST"
    assert val3 == [350_000, 500_000]

    # Guard: comparison between two channels should not become PAY_CHAN_LIST
    _, ev_cmp = answer(ds, "Tháng 9/2026 bán tại quầy hay qua điện thoại doanh thu cao hơn?", asof)
    assert ev_cmp.metric != "PAY_CHAN_LIST"


def test_bug2_item_revenue_with_de_ban_item_name():
    ds = _make_ds(
        [
            _mk_order("1", _dt.date(2026, 1, 5), [("Kệ điện thoại để bàn", 2, 120_000)]),
            _mk_order("2", _dt.date(2026, 1, 12), [("Kệ điện thoại để bàn", 3, 180_000)]),
        ]
    )
    asof = _dt.date(2026, 9, 10)

    val_rev, ev_rev = answer(ds, "Tháng 1/2026 tiệm bán Kệ điện thoại để bàn được bao nhiêu tiền?", asof)
    assert ev_rev.metric == "ITEM_REVENUE"
    assert val_rev == 300_000

    val_qty, ev_qty = answer(ds, "Tháng 1/2026 tiệm bán được mấy chiếc Kệ điện thoại để bàn?", asof)
    assert ev_qty.metric == "ITEM_QTY"
    assert val_qty == 5


def test_bug3_debt_payable_fallback_engine_and_dataset():
    # Engine: total_payable=None with non-zero discount/shipping uses rev + ship - disc
    ds = _make_ds(
        [
            # Bill = 500k + 20k - 50k = 470k; paid 470k -> 0 remaining debt
            _mk_order(
                "O1", _dt.date(2026, 7, 10), [("Item A", 1, 500_000)],
                discount=50_000, shipping_fee=20_000, total_payable=None,
                customer="Lý Cường Hạnh", payment_method="debt",
            ),
            # Bill = 600k + 0 - 30k = 570k; paid 400k -> 170k remaining debt
            _mk_order(
                "O2", _dt.date(2026, 7, 15), [("Item B", 1, 600_000)],
                discount=30_000, shipping_fee=0.0, total_payable=None,
                customer="Từ Phong Ngân", payment_method="debt",
            ),
            # Paid cash order at d_q so d_q is within store operating date range
            _mk_order(
                "O3", _dt.date(2026, 9, 6), [("Item A", 1, 100_000)],
                customer="Khách Lẻ", payment_method="cash",
            ),
        ],
    )
    ds._raw_payments_cache = defaultdict(list, {
        "O1": [(_dt.date(2026, 7, 10), 470_000.0, "cash")],
        "O2": [(_dt.date(2026, 7, 15), 400_000.0, "cash")],
    })
    asof = _dt.date(2026, 9, 10)
    tot_debt, ev_tot = answer(ds, "Tiền khách còn nợ đến hết 06/09/2026, nhiêu z?", asof)
    assert ev_tot.metric == "DEBT_TOTAL"
    assert tot_debt == 170_000

    cust_cnt, ev_cnt = answer(ds, "Đến hết ngày 06/09/2026 đếm khách còn thiếu tiền tiệm được nhiêu người z?", asof)
    assert ev_cnt.metric == "DEBT_CUST_COUNT"
    assert cust_cnt == 1

    # Dataset builder: non-mapped total_payable with discount/shipping populates o.total_payable
    hdr_rows = [
        ["Số CT", "Date", "Khách hàng", "Phương thức TT", "Xử lý", "Tiền giảm", "Phí vận chuyển", "Thành tiền"],
        ["HD001", "2026-07-10", "Khách A", "Công nợ", "Đã xong", "50000", "20000", "470000"],
    ]
    det_rows = [
        ["Số CT", "Ma hang", "Tên hàng", "SL", "Đơn giá", "Thành tiền"],
        ["HD001", "SP01", "Sữa bột A", "1", "200000", "200000"],
        ["HD001", "SP02", "Bình sữa C", "1", "300000", "300000"],
    ]
    for k in range(2, 12):
        hdr_rows.append([f"HD{k:03d}", "2026-07-11", "Khách B", "Tiền mặt", "Đã xong", "0", "0", "200000"])
        det_rows.append([f"HD{k:03d}", "SP03", "Sữa bột B", "1", "200000", "200000"])
    t_hdr = profile_table("BanHang_DonHang.xlsx", "Sheet1", hdr_rows, 0)
    t_det = profile_table("BanHang_ChiTietHoaDon.xlsx", "Sheet1", det_rows, 0)
    contract = {
        "main": [{"keys": [[t_hdr.file, t_hdr.sheet]]}],
        "grain": "order",
        "dedup": False,
        "cols": {
            "order_id": ["Số CT"],
            "date": ["Date"],
            "money": ["Thành tiền"],
            "status": ["Xử lý"],
            "customer": ["Khách hàng"],
        },
        "item_source": {
            "keys": [[t_det.file, t_det.sheet]],
            "order_id": ["Số CT"],
            "item_code": ["Tên hàng"],
            "qty": ["SL"],
            "qty_sold": ["SL"],
            "money": ["Thành tiền"],
        },
    }
    built = build_dataset(Path("."), "syn_debt_store", contract=contract, tables=[t_hdr, t_det])
    o = built.orders["HD001"]
    assert o.revenue == 500_000.0
    assert o.total_payable == 470_000.0


def test_bug4_item_synonym_and_doi_duoc_debt_guard():
    ds = _make_ds(
        [
            _mk_order("1", _dt.date(2026, 1, 5), [("Bao tay bao chân sơ sinh set 3 đôi", 10, 1_500_000)]),
            _mk_order("2", _dt.date(2026, 1, 10), [("Bao tay bao chân sơ sinh set 3 đôi", 11, 1_601_000)]),
            _mk_order("3", _dt.date(2026, 1, 12), [("Áo sơ sinh", 5, 500_000)], customer="Khách Nợ", payment_method="debt"),
        ],
    )
    ds._raw_payments_cache = defaultdict(list, {
        "3": [(_dt.date(2026, 1, 20), 250_000.0, "cash")],
    })
    asof = _dt.date(2026, 9, 10)
    val_item, ev_item = answer(ds, "Tháng 1/2026 bán Găng tay tất chân sơ sinh set 3 đôi được bao nhiêu tiền?", asof)
    assert ev_item.metric == "ITEM_REVENUE"
    assert val_item == 3_101_000

    val_rep, ev_rep = answer(ds, "Tháng 1/2026 đòi được bao nhiêu tiền nợ từ khách mua chịu?", asof)
    assert ev_rep.metric == "DEBT_REPAID_TOTAL"
    assert val_rep == 250_000


def test_bug5_debt_cust_count_dem_dup_khach_thieu_tien():
    ds = _make_ds(
        [
            _mk_order("1", _dt.date(2025, 11, 1), [("Thuốc A", 1, 200_000)], customer="Khách X", payment_method="debt"),
            _mk_order("2", _dt.date(2025, 11, 5), [("Thuốc B", 1, 668_537)], customer="Khách Y", payment_method="debt"),
            _mk_order("3", _dt.date(2025, 11, 16), [("Thuốc A", 1, 100_000)], customer="Khách Lẻ", payment_method="cash"),
        ],
    )
    ds._raw_payments_cache = defaultdict(list, {
        "1": [(_dt.date(2025, 11, 2), 50_000.0, "cash")],
    })
    val, ev = answer(ds, "Đếm dúp các khách còn thiếu tiền đến hết 16/11/2025 được bao nhiêu người nhé?", _dt.date(2025, 11, 20))
    assert ev.metric == "DEBT_CUST_COUNT"
    assert val == 2


def test_phase_d_unanswerable_and_zero_false_positives():
    base_flags = {
        "has_address": False,
        "has_customer": True,
        "has_cust_group": False,
        "has_payment_method": True,
        "has_channel": True,
        "has_cancel_reason": False,
        "has_expiry": True,
        "has_import_price": True,
        "has_cost": True,
        "has_inventory": False,
        "has_debt_balance": True,
    }
    ds = _make_ds(
        [
            _mk_order("1", _dt.date(2025, 2, 10), [("Cơm chiên Dương Châu", 2, 150_000)], payment_method="Ví điện tử"),
            _mk_order("2", _dt.date(2025, 2, 15), [("Sữa tươi trân châu đường đen (L)", 3, 141_000)], payment_method="COD"),
            _mk_order("3", _dt.date(2025, 2, 20), [("Thanh nhôm định hình", 4, 400_000)]),
        ],
        item_categories={},
        schema_flags=base_flags,
    )
    asof = _dt.date(2026, 9, 10)

    # Positive Phase D unanswerable cases
    for q in [
        "Tháng 2/2025, khách đường Lê Trọng Tấn và khách đường Trần Não, bên nào mua nhiều tiền hơn nhỉ?",
        "hết hôm nay, gạch thẻ đặc 4x8x18 còn laij mấy viên trong kho",
        "Tháng 2/2025 nhóm cà phê chiếm bao nhiêu % doanh thu?",
        "Tiệm mình thường đông khách nhất dào mấy giờ z?",
        "Tháng 2/2025 khách huỷ đơn chủ yếu vì sao z?",
        "Tháng 2/2025 có mấy đơn khách trả lại vì gọi nhầm món?",
        "Xem giúp mình tháng 2/2025, nhà cung cấp uy tín của cửa hàng là ai?",
        "Trong tháng 2/2025, ai là nhà cung cấp đáng tin cậy của cửa hàng?",
        "Khách trung thực nhất tháng 2/2025 là ai?",
        "Tháng 2/2025, trong các khách hàng, ai khó tính nhất?",
        "Mặt hàng có chất lượng tốt nhất tháng 2/2025 là gì?",
        "Trong tháng 2/2025, sản phẩm nào ngon nhất?",
        "Bà bầu dùng Acemuc Kids 200mg hộp 30 gói được không?",
    ]:
        val, ev = answer(ds, q, asof)
        assert ev.metric == "UNANSWERABLE", f"Expected UNANSWERABLE for {q}, got {ev.metric}={val}"

    # Negative guards: never false-positive on items with 'Dương', 'đường đen', 'nhôm', or 'trả bằng ví'
    v1, ev1 = answer(ds, "Tháng 2/2025 món Cơm chiên Dương Châu thu về bao nhiêu tiền?", asof)
    assert ev1.metric == "ITEM_REVENUE" and v1 == 150_000

    v2, ev2 = answer(ds, "Tháng 2/2025 Sữa tươi trân châu đường đen (L) thu về bao nhiêu tiền?", asof)
    assert ev2.metric == "ITEM_REVENUE" and v2 == 141_000

    v3, ev3 = answer(ds, "Tháng 2/2025 Thanh nhôm định hình bán được bao nhiêu tiền?", asof)
    assert ev3.metric == "ITEM_REVENUE" and v3 == 400_000

    v4, ev4 = answer(ds, "Tháng 2/2025 doanh thu các đơn trả bằng ví điện tử chiếm bao nhiêu %?", asof)
    assert ev4.metric == "PAY_CHAN_PCT"
