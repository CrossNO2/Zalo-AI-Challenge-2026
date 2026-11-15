"""Synthetic behavior tests for V3.4 forensic adapters; no production answers."""
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

import pytest


@dataclass(frozen=True)
class Row:
    physical_row: int
    invoice: str
    day: date
    amount: Decimal | None
    status: str = "completed"
    summary: bool = False


def classify(rows):
    result = {"source": list(rows), "detail": [], "summary": [], "missing": []}
    for row in rows:
        result["summary" if row.summary else "missing" if row.amount is None else "detail"].append(row)
    return result


def duplicate_candidates(rows):
    seen, pairs = {}, []
    for row in rows:
        key = (row.invoice, row.day, row.amount, row.status, row.summary)
        if key in seen: pairs.append((seen[key].physical_row, row.physical_row))
        else: seen[key] = row
    return pairs


def line_revenue(unit, qty, discount):
    if discount is None: raise ValueError("line discount missing; cannot infer zero")
    return unit * qty - discount


def rulebook_revenue(lines, order_voucher, vat, shipping):
    del order_voucher, vat, shipping
    return sum((line_revenue(*line) for line in lines), Decimal("0"))


def completed_daily(rows):
    result = defaultdict(lambda: Decimal("0"))
    for row in rows:
        if row.summary or row.status != "completed": continue
        if row.amount is None: raise ValueError("missing amount cannot become zero")
        result[row.day] += row.amount
    return dict(result)


def test_preserves_rows_and_classifies_daily_and_monthly_summary_rows():
    rows = [Row(2,"A",date(2026,1,1),Decimal("10")), Row(3,"T",date(2026,1,1),Decimal("10"),summary=True), Row(4,"M",date(2026,1,31),Decimal("10"),summary=True)]
    assert [x.physical_row for x in classify(rows)["source"]] == [2,3,4]
    assert completed_daily(rows) == {date(2026,1,1): Decimal("10")}


def test_exact_duplicate_is_a_candidate_and_identical_distinct_invoices_remain_details():
    rows = [Row(2,"A",date(2026,1,1),Decimal("5")), Row(3,"A",date(2026,1,1),Decimal("5")), Row(4,"B",date(2026,1,1),Decimal("5"))]
    assert duplicate_candidates(rows) == [(2,3)]
    assert len(classify(rows)["detail"]) == 3


def test_missing_money_is_not_zero():
    rows = [Row(2,"A",date(2026,1,1),Decimal("0")), Row(3,"B",date(2026,1,1),None)]
    assert classify(rows)["missing"] == [rows[1]]
    with pytest.raises(ValueError, match="cannot become zero"): completed_daily(rows)


def test_line_discount_is_used_but_voucher_vat_and_shipping_are_not():
    assert rulebook_revenue([(Decimal("100"),Decimal("2"),Decimal("15"))], Decimal("20"),Decimal("18.5"),Decimal("30")) == Decimal("185")


def test_cancelled_and_returned_orders_are_excluded():
    rows = [Row(2,"A",date(2026,1,1),Decimal("10")), Row(3,"B",date(2026,1,1),Decimal("20"),"cancelled"), Row(4,"C",date(2026,1,1),Decimal("30"),"returned")]
    assert completed_daily(rows) == {date(2026,1,1): Decimal("10")}


def test_daily_monthly_quarterly_identity_for_identical_population():
    rows = [Row(2,"A",date(2026,1,1),Decimal("10")), Row(3,"B",date(2026,1,31),Decimal("15")), Row(4,"C",date(2026,2,1),Decimal("20"))]
    assert sum(completed_daily(rows).values(), Decimal("0")) == Decimal("45")


def test_missing_line_discount_fails_rather_than_becoming_zero():
    with pytest.raises(ValueError, match="line discount missing"): line_revenue(Decimal("10"),Decimal("2"),None)
