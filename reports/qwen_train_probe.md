# Qwen train probe (6 abstain questions)

Model: Qwen3.5-4B 4-bit, prompting only, two samples. All were rejected.

## q_001883280e83 — biz_128

Q: tháng này tổng giá trị các phiếu nhập hàng là bao nhiu

Gold: `89526400` (number)


Qwen sample SQL (truncated): `SELECT SUM(line.revenue) as total_value FROM orders o JOIN lines l ON o.order_id = l.order_id WHERE o.status != 'cancel' AND o.status != 'return' AND o.date <= '2026-09-07' AND o.date >= '2026-09-01' ORDER BY total_value DESC LIMIT 1`

Outcome: rejected/abstain.

## q_00195e1e4049 — biz_124

Q: Thuốc có hoạt chất Natri clorid tháng này bán được tổng cộng bao nhiêu tiền?

Gold: `2954200` (number)


Qwen sample SQL (truncated): `SELECT SUM(l.revenue) AS total_revenue FROM orders o JOIN lines l ON o.order_id = l.order_id WHERE o.date <= '2026-05-25' AND o.date >= '2025-06-01' AND o.status != 'cancel' AND o.status != 'return' AND o.business = 'biz_124' AND l.item LIKE '%thuốc%' AND l.revenue > 0`

Outcome: rejected/abstain.

## q_002d03ebbded — biz_120

Q: Tổng doanh thu trong ngày hôm nay là bao nhiêu?

Gold: `10309400` (number)


Qwen sample SQL (truncated): `SELECT SUM(CASE WHEN status = 'completed' THEN line.revenue ELSE 0 END) as revenue FROM lines WHERE order_id IN (SELECT order_id FROM orders WHERE date = '2025-04-30' AND status != 'cancel' AND status != 'return') AND business = 'biz_120' AND range >= '2025-01-01' AND range <= '2026-06-12'`

Outcome: rejected/abstain.

## q_006c26c65d50 — biz_112

Q: thang 7/2026 co bao nhiu don co dthu tu 55.000 dong tro len

Gold: `2345` (number)


Qwen sample SQL (truncated): `SELECT COUNT(*) AS count FROM orders WHERE date >= '2026-07-01' AND date < '2026-08-01' AND status = 'completed' AND revenue >= 55000 AND revenue <= 550000 AND order_id IN (SELECT order_id FROM lines WHERE status != 'cancel' AND status != 'return')`

Outcome: rejected/abstain.

## q_0088f7a0afc5 — biz_119

Q: Tháng 7/2025 mặt hàng Otrivin 0,1% xịt mũi chai 10ml bán được tổng cộng bao nhiêu chai?

Gold: `77` (number)


Qwen sample SQL (truncated): `SELECT SUM(line.qty_sold) AS total_bottles FROM lines JOIN orders ON lines.order_id = orders.order_id WHERE orders.date BETWEEN '2025-07-01' AND '2025-07-31' AND line.item = 'Otrivin 0,1% xịt mũi chai 10ml' AND line.status != 'cancel' AND line.status != 'return' AND orders.business = 'biz_119'`

Outcome: rejected/abstain.

## q_008f69128180 — biz_117

Q: trong thang 10/2025, ti le don huy la bnhiu %

Gold: `1.21` (percent)


Qwen sample SQL (truncated): `SELECT SUM(CASE WHEN status != 'cancel' AND status != 'return' THEN revenue ELSE 0 END) / NULLIF(SUM(CASE WHEN status != 'cancel' AND status != 'return' THEN revenue ELSE 0 END) + SUM(CASE WHEN status = 'cancel' OR status = 'return' THEN revenue ELSE 0 END)) * 100 AS ratio FROM orders WHERE date BETWEEN '2025-10-01' AND '2025-10-31' AND biz_id = 11`

Outcome: rejected/abstain.
