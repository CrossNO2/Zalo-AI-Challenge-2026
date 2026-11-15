# Distribution shift check (Task 03, P1)

## Public vs train, v3-safe

v3-safe answers only the three v1 groups.

| group | train answered | train share | Public answered | Public share |
|---|---:|---:|---:|---:|
| CANCEL_COUNT (number) | 100 | 30.1% | 23 | 38.3% |
| PEAK_DAY (date) | 106 | 31.9% | 19 | 31.7% |
| PERCENT (percent) | 125 | 37.7% | 18 | 30.0% |
| total | 332 | 100% | 60 | 100% |

Public answered rate is 6.0% vs 11.1% on train. The three-group mix is
reasonably close; the earlier “81.7% number” was driven by the disabled
ORDER_COUNT group, not by the v1 groups.

## ORDER_COUNT manual sample (20 of the 114 extra)

| what the question asks | example | engine route |
|---|---|---|
| order count | “Bữa nay tiệm có bao nhiêu đơn rồi nè?” | ORDER_COUNT (plausible) |
| customer count | “02/2026 có mấy khách mua từ 4 đơn trở lên?” | ORDER_COUNT (wrong) |
| item count | “T1/2026 có bao nhiêu mặt hàng có mặt trong ít nhất 187 đơn?” | ORDER_COUNT (wrong) |
| ratio/percent | “Th6/2025 khách có từ 4 đơn trở lên chiếm mấy %?” | ORDER_COUNT (wrong) |
| revenue | “Riêng hôm nay doanh thu quán là bao nhiêu?” | ORDER_COUNT (wrong) |
| trade-in | “Tháng này tiền thu máy cũ trừ vào đơn cộng lại là bao nhiêu?” | ORDER_COUNT (wrong) |

Manual count over the 142 extra answers:

| real intent | count |
|---|---:|
| order count | 17 |
| ratio/percent | 19 |
| revenue | 18 |
| customer count | 8 |
| item count | 2 |
| trade-in | 1 |
| other | 77 |

Conclusion: the Public shift is real, but the primary failure is that
ORDER_COUNT is an over-broad route. It is disabled in v3-safe.
