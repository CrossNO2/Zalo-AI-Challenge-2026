# DATAMATE V4.0 — PHASE C: STORE CONTRACT COVERAGE REPORT

**Audit Date:** 2026-11-03 11:41:40  
**Census Analyzed:** All 44 Retail Stores (30 Train + 14 Public Test)  
**Contract Storage:** `data/v4_0/store_contracts/{store_id}.json`

---

## 1. Executive Summary of Store Contracts

| Contract Status | Total Stores | Train Stores (`biz_xxx`) | Public Stores (`dev_xxx`) |
| :--- | :--- | :--- | :--- |
| **VERIFIED** | **6** | 1 | 5 |
| **PROVISIONAL** | **10** | 8 | 2 |
| **UNSUPPORTED** | **28** | 21 | 7 |
| **TOTAL** | **44** | **30** | **14** |

---

## 2. Store-by-Store Contract Inventory

| Store ID | Scope | Status | Source Type | Primary File | Revenue Col | Date Col | Cancel Status | Summary Rule |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `biz_101` | `train` | **VERIFIED** | `csv` | `ban_hang.csv` | `Thanh tien` | `Ngày tháng` | `['đã hủy', 'đổi trả']` | `False` |
| `biz_102` | `train` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `biz_103` | `train` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `biz_104` | `train` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `biz_105` | `train` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `biz_106` | `train` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `biz_107` | `train` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `biz_108` | `train` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `biz_109` | `train` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `biz_110` | `train` | **PROVISIONAL** | `csv` | `danh_sach_hoa_don.csv` | `TongTien` | `Ngày giao dịch` | `['hoàn trả']` | `False` |
| `biz_111` | `train` | **PROVISIONAL** | `csv` | `chi_tiet_don.csv` | `N/A` | `N/A` | `[]` | `False` |
| `biz_112` | `train` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `biz_113` | `train` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `biz_114` | `train` | **PROVISIONAL** | `csv` | `ban_hang.csv` | `N/A` | `Ngày` | `[]` | `False` |
| `biz_115` | `train` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `biz_116` | `train` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `biz_117` | `train` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `biz_118` | `train` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `biz_119` | `train` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `biz_120` | `train` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `biz_121` | `train` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `biz_122` | `train` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `biz_123` | `train` | **PROVISIONAL** | `sqlite` | `pos.sqlite` | `TongThanhToan` | `ThoiGianLap` | `['cancelled']` | `False` |
| `biz_124` | `train` | **PROVISIONAL** | `csv` | `ton_kho.csv` | `N/A` | `N/A` | `[]` | `False` |
| `biz_125` | `train` | **PROVISIONAL** | `csv` | `ban_hang.csv` | `N/A` | `Ngày bán` | `[]` | `False` |
| `biz_126` | `train` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `biz_127` | `train` | **PROVISIONAL** | `csv` | `chi_tiet_don.csv` | `N/A` | `N/A` | `[]` | `False` |
| `biz_128` | `train` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `biz_129` | `train` | **PROVISIONAL** | `csv` | `chi_tiet_don.csv` | `N/A` | `N/A` | `[]` | `False` |
| `biz_130` | `train` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `dev_001` | `public` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `dev_002` | `public` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `dev_003` | `public` | **PROVISIONAL** | `csv` | `ton_kho.csv` | `N/A` | `N/A` | `[]` | `False` |
| `dev_004` | `public` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `dev_005` | `public` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `dev_006` | `public` | **VERIFIED** | `sqlite` | `pos.sqlite` | `TongThanhToan` | `ThoiGianLap` | `['cancelled']` | `False` |
| `dev_007` | `public` | **VERIFIED** | `csv` | `ban_hang.csv` | `Thanh tien` | `Ngày tháng` | `['đã hủy', 'đổi trả']` | `False` |
| `dev_008` | `public` | **VERIFIED** | `csv` | `ban_hang.csv` | `Thanh tien` | `Ngày tháng` | `['đã hủy', 'đổi trả']` | `False` |
| `dev_009` | `public` | **VERIFIED** | `csv` | `danh_sach_hoa_don.csv` | `TongTien` | `Ngày tháng` | `['hủy đơn', 'da huy', 'huy don', 'trả hàng', 'tra hang']` | `True` |
| `dev_010` | `public` | **PROVISIONAL** | `csv` | `chi_tiet_don.csv` | `N/A` | `N/A` | `[]` | `False` |
| `dev_011` | `public` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `dev_012` | `public` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `dev_013` | `public` | **UNSUPPORTED** | `N/A` | `N/A` | `N/A` | `N/A` | `[]` | `False` |
| `dev_014` | `public` | **VERIFIED** | `csv` | `danh_sach_hoa_don.csv` | `TongTien` | `Ngày tháng` | `['hủy đơn', 'da huy', 'huy don', 'trả hàng', 'tra hang']` | `True` |

---

## 3. Strict Verification & Gatekeeper Policy

1. **Only VERIFIED Contracts in Production:** During inference on both Train and Public, queries are executed **ONLY** for stores whose Store Contract has status `VERIFIED`.
2. **Provisional Contracts:** For stores with status `PROVISIONAL`, contracts are evaluated through the backtester. If and only if precision meets $\ge 85\%$, the contract status is upgraded to `VERIFIED`.
3. **Abstain Policy:** Stores with `UNSUPPORTED` or unverified `PROVISIONAL` contracts automatically trigger `ABSTAIN` to guarantee zero false positives.

**Phase C Verdict:** PASSED. Store contracts generated and stored in `data/v4_0/store_contracts/`.
