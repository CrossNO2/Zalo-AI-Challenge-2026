# OracleDSL router threshold sweep

OOF rows: 2960; accepted router==engine rows: 1276

| intent | tau | n | correct | wrong | precision | wilson | net | stores | worst fold | tier1 | tier2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|:---:|
| PERCENT | 0.4 | 125 | 121 | 4 | 0.968 | 0.921 | 117 | 20 | 0.833 | Y | Y |
| ORDER_COUNT | 0.85 | 143 | 119 | 24 | 0.832 | 0.762 | 95 | 24 | 0.526 | Y | Y |
| PEAK_DAY | 0.4 | 106 | 88 | 18 | 0.830 | 0.747 | 70 | 27 | 0.696 | Y | Y |
| CANCEL_COUNT | 0.4 | 101 | 82 | 19 | 0.812 | 0.725 | 63 | 19 | 0.500 | Y | Y |
| REVENUE | 0.8 | 310 | 182 | 128 | 0.587 | 0.532 | 54 | 29 | 0.102 |  |  |
| AOV | 0.4 | 110 | 71 | 39 | 0.645 | 0.553 | 32 | 20 | 0.136 |  |  |
| ITEM_QTY | 0.4 | 120 | 75 | 45 | 0.625 | 0.536 | 30 | 24 | 0.125 |  |  |
| ITEM_REVENUE | 0.4 | 38 | 23 | 15 | 0.605 | 0.447 | 8 | 16 | 0.000 |  |  |
| DAYS_ABOVE | 0.4 | 15 | 4 | 11 | 0.267 | 0.109 | -7 | 7 | 0.000 |  |  |
| ORDERS_ABOVE | 0.55 | 21 | 7 | 14 | 0.333 | 0.172 | -7 | 10 | 0.000 |  |  |

Tier1 net = 345; Tier2 net = 345
