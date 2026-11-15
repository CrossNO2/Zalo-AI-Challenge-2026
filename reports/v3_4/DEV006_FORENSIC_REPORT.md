# dev_006 forensic report (V3.4)

## Reproducibility
- Database: `D:\Github\Zalo AI Challenge\data\public_test\data\dev_006\pos.sqlite`
- SHA256: `6602bc3d75368904fd52fcd6785aeb4c6ce0f694aef2ed50eea80a13f42a6740`
- Access: SQLite URI `mode=ro`; `PRAGMA query_only=ON`.
- Script: `scripts/v3_4_forensic/dev006_forensic.py`

## Direct observations
- The store README defines `chi_tiet_don.TriGia` as a line amount after line-level discount.
- `TongThanhToan` is customer payable, not proven Rulebook revenue by its name.
- `tra_hang` has invoice-level `TienHoanTra`, but no return-detail foreign key for allocation to sales lines.

## Calculation and verdict
The reconstruction is `SUM(TriGia)` only if every line parses; missing values remain blank. Candidate column totals are reported without choosing a winner. All five disputed questions remain **UNKNOWN** pending authoritative cancellation/return rules and a trace of V3.2/V3.3 values.
