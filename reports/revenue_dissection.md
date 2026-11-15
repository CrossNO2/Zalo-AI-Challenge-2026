# REVENUE dissection (Track A)

## 30 sampled wrong_value cases (before general fixes)

| # | store | qid | question | pred | gold | class |
|---|---|---|---|---:|---:|---|
| 1 | biz_101 | q_2a3019504577 | doanh thu hqua cua cua hang la bao nhiu | 3636400 | 3530400 | other / small difference |
| 2 | biz_101 | q_445aa67d4d59 | cho toi biet dthu hom qua | 6947700 | 6873700 | other / small difference |
| 3 | biz_102 | q_b4f6cbc04f48 | coi gium thang 8/2025 dthu binh quan moi order la bao nhieu ha | 278031800 | 159057 | AOV misrouted |
| 4 | biz_102 | q_bae69228405f | tháng 1/2026 doanh thu bình quaan mooix đơn là nhiêu | 321145500 | 178911 | other / small difference |
| 5 | biz_103 | q_026fabde15fc | Cho hỏi tổng doanh thu quý 2/2026 là bao nhiêu? | 463591500 | 518445500 | other / small difference |
| 6 | biz_103 | q_1ff9e095834d | thang 1/2026 cua hang ban duoc total bao nhiu tien do | 158601600 | 176720800 | other / small difference |
| 7 | biz_104 | q_2343648504ca | bữa qua có tổng cộng bao nhiu ddown | 5869500 | 93 | other / small difference |
| 8 | biz_104 | q_749c22cb85cd | Trong tháng 1/2026, số ly size M bán được là bao nhiêu, tính mọi loại đồ uống? | 198041000 | 3000 | count/quantity routed to revenue |
| 9 | biz_105 | q_1367a63a409f | tinh tu ngay 1/1 den het hom nay, doanh thu nam nay la bao nhieu do | 12464800 | 2086001100 | other / small difference |
| 10 | biz_105 | q_233ef97a86f4 | xem giup 7 ngay gan nhat cua hang ban dc bnhiu tien | 80929000 | 80857000 | other / small difference |
| 11 | biz_106 | q_20ad1fe3cbcd | từ đầu năm đến hết hnay cửa hàng bán được nhiêu tiền | 7943500 | 429490000 | YTD period misparsed |
| 12 | biz_106 | q_37c963b963ef | dthu các đơn trả bằng chuyển khoản tháng 9/2025 là bao nhiêu? | 271124500 | 92383000 | payment channel unsupported |
| 13 | biz_107 | q_13ff20df10e5 | Trong quý 3 năm 2025, doanh thu của cửa hàng được bao nhiêu tiền ạ? | 860665000 | 417375400 | other / small difference |
| 14 | biz_107 | q_18833548c734 | Cho tôi biết doanh thu tháng 3/2025. | 274902500 | 133482500 | other / small difference |
| 15 | biz_108 | q_449c410d59f9 | tong tien hang nhap vao thang 4/2025 la bn | 234638200 | 214340400 | purchase/inventory, not revenue |
| 16 | biz_108 | q_63ebf4ee8900 | tháng 3/2025 doanh thu các đơn bán tại quầy đươc nhiêu | 246242900 | 217607800 | payment channel unsupported |
| 17 | biz_109 | q_88901492b028 | tính doanh thu các đơn trả bawngf chuyển khoản tháng 5/2025 | 275971900 | 71065800 | payment channel unsupported |
| 18 | biz_111 | q_1a79715010d5 | trong thang nay, so ly size m ban dc la bao nhieu, tinh moi loai do uong | 164217600 | 2435 | count/quantity routed to revenue |
| 19 | biz_111 | q_230029bec0c1 | tháng 8/2025 doanh thu bình quân mỗi bill là bnhiu | 241349000 | 69726 | AOV misrouted |
| 20 | biz_112 | q_2087fd52f66d | Trong tháng này, số ly size L bán được là bao nhiêu, tính mọi loại đồ uống? | 334591000 | 2535 | count/quantity routed to revenue |
| 21 | biz_112 | q_277c700a360c | Từ đầu năm đến hết hôm nay cửa hàng bán được bao nhiêu tiền? | 10271500 | 620091500 | YTD period misparsed |
| 22 | biz_113 | q_04f72e9f3a9e | tong revenue trong ngay hom nay la bao nhiu | 31392900 | 30226400 | other / small difference |
| 23 | biz_113 | q_20c6e10447cf | hnay cửa hàng bán đc bao nhiêu tiền? | 55659400 | 49852400 | other / small difference |
| 24 | biz_115 | q_451992e04c6f | Đếm giúp tôi số mặt hàng bán chậm đến mức trong giai đoạn từ 06/05/2025 đến hết 12/05/2025 không bán được lần nào. | 43453800 | 3 | count/quantity routed to revenue |
| 25 | biz_115 | q_a521ddd46599 | đếm giúp tôi số mawtj hàng ế đến mức trong giai đoạn từ 29/07/2025 đến hết 04/08/2025 không bán dc lần nào | 34391400 | 2 | count/quantity routed to revenue |
| 26 | biz_116 | q_1ab03eb1b95b | ee doanh thu tháng 4/2026 bnhiu | 1559965800 | 1526413100 | other / small difference |
| 27 | biz_116 | q_1b118bb533ea | cho tôi biết doanh thu bữa qua | 37832400 | 37831100 | other / small difference |
| 28 | biz_117 | q_01b914589609 | Cho tôi biết dthu 30 ngày gần nhất | 1649001800 | 730984600 | other / small difference |
| 29 | biz_117 | q_0f7a713a9a4e | Cho hỏi trong tháng 1 năm 2026, số đơn có doanh thu ≥ 580.000 đồng là bao nhiêu? | 2632355600 | 509 | count/quantity routed to revenue |
| 30 | biz_118 | q_087a4081a1a9 | Tháng 4/2026 xe đã giao tổng cộng mấy đợt hàng? | 1464687600 | 946 | count/quantity routed to revenue |

## Sample class counts

- other / small difference: 15
- count/quantity routed to revenue: 7
- payment channel unsupported: 3
- AOV misrouted: 2
- YTD period misparsed: 2
- purchase/inventory, not revenue: 1

## Feature precision (REVENUE|number, post-guard ungated)

| feature | n | correct | precision |
|---|---:|---:|---:|
| store_multi_status | 446 | 263 | 0.590 |
| store_has_cancel | 426 | 258 | 0.606 |
| store_has_return | 423 | 262 | 0.619 |
| store_detail_heavy | 366 | 212 | 0.579 |
| period_month | 226 | 110 | 0.487 |
| has_item | 207 | 106 | 0.512 |
| doanh_thu | 205 | 108 | 0.527 |
| period_day | 152 | 84 | 0.553 |
| ban_duoc | 139 | 75 | 0.540 |
| period_relative | 118 | 77 | 0.653 |
| period_year | 112 | 50 | 0.446 |
| period_quarter | 44 | 27 | 0.614 |
| period_range | 35 | 7 | 0.200 |

## General fixes applied

- AOV phrases with order/bill -> no longer answered as revenue.
- Count/quantity, purchase/inventory, payment-channel questions -> abstain.
- Year-to-date now takes precedence over a bare 'hom nay'.

## A1 feature tags (inference-time only)

| requested tag | implemented proxy | note |
|---|---|---|
| period_kind | `period_day/week/month/quarter/year/range/relative/lunar` | regex on question |
| metric_variant | `doanh_thu`, `ban_duoc`, `has_item`, `has_staff`, `has_channel` | question wording |
| has_filter | item, category, channel, customer, staff flags | regex |
| source_archetype | store status set, detail-heavy, small-store flags | schema card proxy; full archetype label not persisted |
| cancel_status_detected | `store_has_cancel`, `store_has_return` | schema card status set |
| amount_column_confidence | not available | normalized card does not store inferred contract confidence; reported as unknown, no gate uses it |
| parse_ambiguity | `multi_period` (>=2 month/quarter mentions) | proxy for competing period parses |

The gate only uses features that exist at inference time and can be recomputed from
the question + schema card.
