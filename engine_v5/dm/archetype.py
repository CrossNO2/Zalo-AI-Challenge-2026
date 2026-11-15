"""Structural archetype classification for store tables.

This module never looks at business ids, file names as identity, questions or
answers. It classifies a table by its columns/values only:

  order_header | order_detail | catalog | debt_payment | inventory |
  delivery | summary_or_footer | unknown

Multi-sheet families are grouped by semantic role signature and fuzzy header
alignment, not exact header equality.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache

from .text import fold, nq

_nq = lru_cache(maxsize=16384)(nq)

# role -> (aliases, generic_exact_only)
ROLE_ALIASES = {
    "order_id": (["mã hóa đơn", "mã đơn hàng", "mã đơn", "mã bill", "mã phiếu",
                  "số phiếu", "số hđ", "order id", "mã chứng từ", "mã giao dịch", "mã gd",
                  "tổng bill", "bill", "order", "mã hđ", "số ct", "đơn số", "hđ", "stt"], {"stt", "hđ"}),
    "date": (["thời gian tạo", "thời gian lập", "thời gian bán", "thời gian đặt", "ngày giờ",
              "ngày bán", "ngày đặt hàng", "ngày giao dịch", "ngày",
              "ngày lập", "ngày mua", "ngày nhập", "thời gian",
              "ngayban", "ngay_ban", "ngày tháng", "date", "ngày chở",
              "ngày giao", "ngày nhận", "ngày thu", "ngày đặt",
              "ngày tạo", "ngay dat", "ngay mua", "ngay ban", "giờ bán"], set()),
    "money": (["giá trị hàng", "thành tiền (đ)", "thành tiền", "thanh tien", "thanh_tien",
               "t.tiền", "tổng tiền hàng", "tiền hàng trước giảm", "tiền hàng", "tien hang",
               "tổng sau giảm giá", "tổng tiền", "tổng đơn", "tổng bill", "trị giá",
               "amount", "doanh thu", "tiền bán", "giá thu", "tiền",
               "phải thu", "thực thu", "cần thu", "thanh toán",
               "phai thu", "thuc thu", "can thu", "thanh toan",
               "cộng", "tt", "tổng"], {"tiền", "giá thu", "tt", "cộng", "tổng"}),
    "qty": (["số lượng quy đổi", "sl quy đổi", "slquydoi",
             "số lượng cơ bản", "sl cơ bản", "sl (đv cơ bản)", "số lượng cơ sở", "sl cơ sở",
             "số lượng sản phẩm",
             "số lượng bán", "số lượng", "sl bán", "sl lẻ",
             "số lượng lẻ", "quy ra đv lẻ", "sl thực giao",
             "sl nhập", "số lượng nhập", "sluong", "so_luong", "slg", "sl", "số lượng giao"], set()),
    "status": (["tiến độ", "trạng thái đơn hàng", "trạng thái đơn", "trạng thái xử lý",
                "tt đơn", "tình trạng đơn", "trạng thái", "tình trạng", "xử lý", "status",
                "trang_thai", "kết quả", "ghi chú tt"], set()),
    "item": (["tên sản phẩm", "tên hàng hóa", "tên hàng", "ten hang", "mặt hàng",
              "hàng bán", "sản phẩm", "hàng hóa", "nội dung", "product", "tên mặt hàng", "tên sp",
              "mã sản phẩm", "mã sp", "id sp", "mã hàng", "ma hang", "mã hàng hóa", "mã h.hóa", "mã h.hoa", "ma h.hoa", "mã h hóa",
              "hàng"], {"hàng"}),
    "customer": (["tên khách hàng", "khách hàng", "khách", "tên khách", "tên kh",
                  "đối tác", "bên mua", "mã khách", "mã kh", "mã thẻ", "thẻ thành viên", "mã thẻ kh", "thẻ tv", "customer"], set()),
    "staff": (["nhân viên bán", "mã nv bán", "nhân viên", "thợ", "người bán",
               "lái xe", "mã nv"], set()),
    "unit": (["đơn vị tính", "đơn vị (tính)", "đv tính", "dvt", "đvt", "unit", "đơn vị", "đ.vị", "đv"], {"đv", "đ.vị"}),
    "debt": (["còn nợ", "công nợ", "dư nợ", "phải thu", "nợ", "đã trả", "còn lại",
              "khách đã trả", "khách trả", "tiền thu", "số tiền thu"], set()),
    "cost": (["giá vốn", "giá nhập", "gia von", "giá vốn lúc bán", "cost"], set()),
    "price": (["giá bán", "giá lẻ", "giá 1 đv", "đơn giá", "đơn giá (đ)", "giá",
               "price", "giá sản phẩm"], set()),
    "delivery": (["người nhận", "địa chỉ", "lái xe", "biển số xe", "lượt giao",
                  "lần giao", "số đơn", "khu vực", "ship", "phí ship"], set()),
    "inventory": (["tồn kho", "tồn cuối", "tồn thực", "nhập", "xuất", "mã lô",
                   "hạn sử dụng", "hạn dùng", "lô hàng"], set()),
    "note": (["ghi chú", "note", "diễn giải", "nội dung"], set()),
    "time": (["giờ bán", "giờ tạo đơn", "giờ tạo", "giờ vào", "giờ", "time"], {"giờ"}),
    "shift": (["ca bán", "ca làm việc", "ca trực", "ca làm", "ca", "shift"], {"ca"}),
}

DEBT_TEXT = re.compile(r"\b(no|cong no|du no|phai thu|da tra|thanh toan|phieu thu|so quy|thu no|tra no)\b")
INVENTORY_TEXT = re.compile(r"\b(ton|ton kho|nhap|nhaphang|nhap_hang|xuat|kho|lo hang|han su dung|han dung)\b")
DELIVERY_TEXT = re.compile(r"\b(giao hang|nguoi nhan|dia chi|lai xe|bien so|luot giao|lan giao|van chuyen)\b")
CATALOG_TEXT = re.compile(r"\b(danh muc|san pham|hang hoa|gia ban|gia von|ton kho)\b")


@dataclass
class RoleMatch:
    index: int
    header: str
    score: float


@dataclass
class Archetype:
    kind: str
    confidence: float
    roles: dict = field(default_factory=dict)
    score: float = 0.0
    reasons: list = field(default_factory=list)

    def as_dict(self):
        return {
            "kind": self.kind,
            "confidence": round(self.confidence, 3),
            "roles": {k: v.header for k, v in self.roles.items()},
            "reasons": self.reasons,
        }


@lru_cache(maxsize=32768)
def _tokens(s):
    return set(_nq(s).split())


@lru_cache(maxsize=32768)
def _header_match(header, alias, generic_exact=False):
    h = _nq(header)
    a = _nq(alias)
    if not a:
        return 0.0
    if h == a:
        return 1.0
    if generic_exact:
        return 0.0
    # camelCase / no-space exports: ThoiGianLap == thời gian lập
    hc, ac = h.replace(" ", ""), a.replace(" ", "")
    if hc == ac:
        return 1.0
    if len(ac) >= 5 and ac in hc:
        return 0.86
    ht, at = _tokens(h), _tokens(a)
    if at and at <= ht:
        return 0.88
    return 0.0


def find_role(table, role, min_score=0.72):
    aliases, generic = ROLE_ALIASES[role]
    # Alias order is semantic priority: "tiến độ" before generic "trạng thái".
    for a in aliases:
        best = None
        for c in table.columns:
            hn = _nq(c.name)
            if role == "item" and "khach" in hn and hn != "hang":
                continue
            if role == "customer" and any(bad in hn for bad in ("tra", "no", "can tra", "da tra", "tien", "nhom", "loai", "kieu")):
                continue
            if role == "date":
                if hn in ("gio", "gio tao don", "gio ban") or getattr(c, "date_ratio", 1.0) < 0.2:
                    continue
            if role == "status":
                if "hddt" in hn or "hoa don dien tu" in hn or "tt dong" in hn or "trang thai dong" in hn:
                    continue
                if getattr(c, "nonempty", 1) == 0:
                    continue
            if role == "note" and "ghi chu tt" in hn:
                continue
            if role == "unit" and any(bad in hn for bad in ("gia", "tien", "sl", "so luong", "quy doi", "co ban", "co so", "nhap")):
                continue
            s = _header_match(c.name, a, generic_exact=(a in generic))
            if s > (best.score if best else 0):
                best = RoleMatch(c.index, c.name, s)
        if best and best.score >= min_score:
            return best
    if role == "item":
        for c in table.columns:
            if _nq(c.name) == "hang":
                return RoleMatch(c.index, c.name, 1.0)
    return None


def _norm_generic(header, alias, generic):
    return bool(generic) and _nq(header) != _nq(alias)


def _find_roles(table):
    roles = {}
    for role, (aliases, _generic) in ROLE_ALIASES.items():
        m = find_role(table, role)
        if m:
            roles[role] = m
    return roles


def _text(table):
    return fold(" ".join([table.file, table.sheet, " ".join(table.header)]))


def _content_ratio(table, role_match, kind):
    if not role_match:
        return 0.0
    c = table.columns[role_match.index]
    if kind == "date":
        return c.date_ratio
    if kind == "money":
        return c.money_ratio
    if kind == "order_id":
        return c.distinct / table.data_rows if table.data_rows else 0
    if kind == "item":
        return c.nonempty / table.data_rows if table.data_rows else 0
    return 1.0


def classify(table) -> Archetype:
    roles = _find_roles(table)
    txt = _text(table)
    n = max(1, table.data_rows)
    summary_ratio = table.summary_rows / n
    uid = (table.columns[roles["order_id"].index].distinct / n
           if "order_id" in roles and n else 0.0)

    has = lambda r: r in roles
    reason = []
    if summary_ratio > 0.15:
        return Archetype("summary_or_footer", 0.95, roles, summary_ratio,
                         [f"summary_rows={table.summary_rows}/{n}"])
    if n < 20 and not has("date"):
        return Archetype("summary_or_footer", 0.8, roles, 0.0, ["<20 rows, no date"])

    # Static catalog: item/price, no transaction date or order id.
    if has("item") and not has("date") and not has("order_id"):
        return Archetype("catalog", 0.9, roles, 0.0, ["item+price, no date/order"])

    # Inventory / delivery / debt are hard-excluded from sales candidates.
    if INVENTORY_TEXT.search(txt) and not (has("money") and has("order_id") and has("status")):
        return Archetype("inventory", 0.85, roles, 0.0, ["inventory vocabulary"])
    if DELIVERY_TEXT.search(txt) and not has("money"):
        return Archetype("delivery", 0.9, roles, 0.0, ["delivery vocabulary, no money"])
    # Debt/payment ledger: debt vocabulary and no order status/revenue pair.
    if DEBT_TEXT.search(txt) and not has("status") and not has("item") and not (has("order_id") and has("qty")):
        return Archetype("debt_payment", 0.88, roles, 0.0, ["debt/payment vocabulary"])

    if has("order_id") and has("date") and has("money"):
        date_ok = _content_ratio(table, roles["date"], "date")
        money_ok = _content_ratio(table, roles["money"], "money")
        role_score = 1.0 + (0.15 if has("status") else 0) + (0.15 if has("item") else 0)
        role_score = min(1.0, role_score / 1.2)
        if uid >= 0.80 and not has("qty"):
            conf = 0.55 * role_score + 0.25 * date_ok + 0.20 * money_ok
            return Archetype("order_header", min(0.99, conf), roles, uid,
                             [f"unique_id={uid:.2f}", f"date={date_ok:.2f}", f"money={money_ok:.2f}"])
        if has("item") or has("qty") or uid < 0.80:
            conf = 0.45 * role_score + 0.20 * date_ok + 0.20 * money_ok + 0.15 * (1 - min(1, uid))
            if has("item"):
                conf += 0.05
            return Archetype("order_detail", min(0.99, conf), roles, 1 - uid,
                             [f"repeated_id={1-uid:.2f}", f"item={has('item')}", f"date={date_ok:.2f}"])

    # Flat line table: item/qty + date + money, no order id.
    if has("item") and has("date") and has("money"):
        date_ok = _content_ratio(table, roles["date"], "date")
        money_ok = _content_ratio(table, roles["money"], "money")
        conf = 0.45 + 0.20 * date_ok + 0.20 * money_ok + (0.10 if has("qty") else 0)
        return Archetype("order_detail", min(0.95, conf), roles, 0.0,
                         ["flat line table", f"date={date_ok:.2f}", f"money={money_ok:.2f}"])

    # Repair / service ticket log: one row per ticket, no order id.
    if has("date") and has("money") and not has("order_id") and (has("staff") or has("note")):
        return Archetype("ticket_log", 0.80, roles, 0.0, ["date+money+staff/note, no order id"])

    # Detail table without its own date column (linked to an order header).
    if has("order_id") and (has("item") or has("qty")) and (has("money") or has("price")) and not has("date"):
        return Archetype("order_detail", 0.85, roles, 0.0,
                         ["order detail linked to header, no date"])

    # Order header with id/date/money but an ambiguous item column.
    if has("order_id") and has("date") and has("money"):
        return Archetype("unknown", 0.35, roles, 0.0, ["ambiguous order table"])

    return Archetype("unknown", 0.2, roles, 0.0, ["no clear sales pattern"])


def family_key(table, arch: Archetype):
    """Semantic signature used to concat monthly sheets with shifted headers."""
    return (arch.kind, tuple(sorted(arch.roles.keys())), tuple(
        nq(arch.roles[r].header) for r in ("order_id", "date", "money", "status", "item")
        if r in arch.roles))
