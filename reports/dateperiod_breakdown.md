# date_period breakdown

Train family: 807 questions; 387 answered, 247 correct (63.8%).

| sub-family | status |
|---|---|
| `ngày đắt khách nhất` | public rulebook defines as most orders; engine now abstains for `đắt khách` |
| peak day by revenue | enabled (`PEAK_DAY`), 106 train / 19 Public, 83% train |
| cancellation/return dates | no dedicated route |
| debt due dates, delivery dates | no normalized fields |
| month/quarter/year label questions | partial via PEAK/date only |

No new date sub-family passes the gate with ≥8 stores and worst-fold ≥0.60.
`PEAK_DAY` stays the only enabled date route.
