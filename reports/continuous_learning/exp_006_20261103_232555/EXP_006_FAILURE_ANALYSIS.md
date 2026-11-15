# EXP_006: CROSS-STORE TRAIN VALIDATION & ADVERSARIAL FAILURE ANALYSIS
**Target:** Generalization of T06 Exact-Match Entity Resolution across Train Stores  
**Stores Evaluated:** `biz_115`, `biz_106`, `biz_104`, `biz_101`, and `dev_007` (Public Baseline)  
**Execution Timestamp:** `2026-11-03 23:25:55`  
**Evaluation Scope:** 46 Test Executions (20 Real Train/Baseline Questions + 26 Adversarial Stress Cases)  
**Evaluator:** Gemini Local (Local Execution Owner)  

---

## 1. Executive Summary

`EXP_006` evaluated whether the exact-match entity resolution mechanism established in `EXP_005` (developed on `dev_007`) generalizes safely to diverse retail, F&B, and building material stores in the **Train dataset** (`biz_115`, `biz_106`, `biz_104`, `biz_101`).

### High-Level Results:
- **Total Executions:** 46
- **Overall Passed:** 41 / 46 (**89.1%**)
- **Authentic Train/Baseline Questions:** **20 / 20 PASS (100.0%)**
- **Adversarial Stress Cases:** **21 / 26 PASS (80.8%)**
- **Regression on Baseline `dev_007`:** **0 regressions** (3 / 3 verified queries PASS with exact ground-truth revenue)
- **Average Lookup Latency:** **0.033 ms** (Max: 0.092 ms) — strictly sub-millisecond, highly scalable.

While the exact matcher achieved **100% accuracy** on all authentic Train questions across all 4 store verticals, the adversarial stress suite successfully surfaced **1 critical false-merge hazard** and **4 edge-case boundary gaps**. Under our zero-tolerance safety protocol, discovering this hazard before deployment is a major validation success.

---

## 2. Granular Failure Breakdown (5 Adversarial Cases)

| Test ID | Category | Store | Input Query | Target Entity | Actual Result | Verdict | Hazard Class |
| :--- | :--- | :---: | :--- | :--- | :--- | :---: | :--- |
| `ADV_02_SIM_02` | Similar but Distinct Names | `biz_106` | *"Tháng 5/2025 bán được bao nhiêu ly Matcha latte (M)?"* | `Matcha latte (M)` | `Latte (M)` | **FAIL** | **CRITICAL: False Entity Merge (Shadowing)** |
| `ADV_03_SIZE_01` | Different Sizes | `biz_106` | *"Doanh thu Latte size M trong tháng 8/2025 là bao nhiêu?"* | `Latte (M)` | `UNMATCHED` | **FAIL** | False Negative (Syntax Divergence) |
| `ADV_03_SIZE_02` | Different Sizes | `biz_106` | *"Doanh thu Latte size L trong tháng 8/2025 là bao nhiêu?"* | `Latte (L)` | `UNMATCHED` | **FAIL** | False Negative (Syntax Divergence) |
| `ADV_06_ALIAS_01` | Alias Collision | `biz_115` | *"Doanh thu của Dây điện Cadivi trong tháng 4/2026 là bao nhiêu?"* | Under-specified (`CV 2.5` vs `VCmd 2x2.5`) | `UNMATCHED` | **FAIL** (Expected `AMBIGUOUS`) | Diagnostic Status Mismatch (Safe Abstain) |
| `ADV_06_ALIAS_02` | Alias Collision | `biz_106` | *"Doanh thu của Latte trong tháng 5/2025 là bao nhiêu?"* | Under-specified (`(M)` vs `(L)`) | `UNMATCHED` | **FAIL** (Expected `AMBIGUOUS`) | Diagnostic Status Mismatch (Safe Abstain) |

---

## 3. Deep Root-Cause Analysis

### Issue A: Substring Shadowing Vulnerability (`ADV_02_SIM_02`) — CRITICAL
- **Observation:** In `biz_106`, the catalog contains both `'Latte (M)'` and `'Matcha latte (M)'`. When the query asked for `"Matcha latte (M)"`, the resolver matched `'Latte (M)'`.
- **Root Cause:** In the initial exact string loop:
  ```python
  for item in catalog:
      raw = item["raw_name"]
      if raw and raw.lower() in q_clean.lower():
          ...
          return {"status": "MATCHED", "matched_item": item["raw_name"]}
  ```
  Because `'Latte (M)'` appeared earlier in the catalog list than `'Matcha latte (M)'`, and `'latte (m)'` is a character substring of `'matcha latte (m)'`, the condition evaluated to `True` immediately and returned early.
- **Impact:** Shorter product names greedily shadow longer, more specific compound names that contain them as substrings.
- **Required Fix:** Catalog matching must sort candidates by string length descending before testing containment, or require strict word-boundary token matching (`\blatte\b` must not match after `matcha`).

### Issue B: Size Token Normalization Divergence (`ADV_03_SIZE_01`, `ADV_03_SIZE_02`)
- **Observation:** Query asked for `"Latte size M"`, but the catalog entry is `'Latte (M)'`. The resolver returned `UNMATCHED`.
- **Root Cause:** 
  1. The raw string check failed because `'Latte (M)'` contains parentheses while the query wrote `'size M'`.
  2. The normalized token check computed `tokens_item = {'latte', '(m)'}` while `tokens_q = {'latte', 'size', 'm'}`. Because `'(m)'` is not equal to `'m'`, token subset matching failed.
- **Impact:** While this failure safely returned `UNMATCHED` (abstaining rather than guessing), it results in missed coverage on standard Vietnamese phrasing where customers type `size M` instead of `(M)`.
- **Required Fix:** Modifiers like `(M)`, `size M`, `- M` must be canonicalized into standard semantic modifier tags (`size: m`) and stripped from core product tokens during lexical matching.

### Issue C: Diagnostic Granularity on Under-Specified Queries (`ADV_06_ALIAS_01`, `ADV_06_ALIAS_02`)
- **Observation:** Queries asked for `"Dây điện Cadivi"` or `"Latte"` without specifying model or size. Expected status was `AMBIGUOUS`, but the resolver returned `UNMATCHED`.
- **Root Cause:** The resolver requires the entire item token set to be a subset of the query tokens (`item["tokens"].issubset(q_tokens)`). Since the query omitted the model (`CV 2.5`) or size (`(M)`), neither item satisfied the subset condition, so 0 candidates were accumulated.
- **Impact:** From a portal submission perspective, both `UNMATCHED` and `AMBIGUOUS` safely result in `abstain` (`answer=None`), avoiding any score penalty (-1). However, from a diagnostic perspective, detecting that multiple items share the stem `"Dây điện Cadivi"` allows explicit logging of user under-specification.

---

## 4. Cross-Store Data Layer Comparison

Our empirical inspection across the 5 stores revealed significant variations in raw data organization:

| Store ID | Business Type | Data Format | Revenue Column | Date Format | Transaction Status Filter |
| :---: | :---: | :---: | :---: | :---: | :---: |
| `dev_007` | F&B / Food Shop | Single CSV (`chi_tiet_hoa_don.csv`) | `Thành tiền` | Mixed ISO / Slash | `Tiến độ == 'Xong'` |
| `biz_115` | Gas, Water, Materials | Multi-sheet Excel by month (`02.2025`..`05.2026`) | `Thành tiền` (string formatted with commas) | `DD/MM/YYYY` | `Trạng thái == 'Đã hoàn thành'` |
| `biz_106` | Milk Tea & Bakery | Multi-file Excel (`DanhSachHoaDonChiTiet_*.xlsx`) | `Thành tiền` (in detail table) | `YYYY-MM-DD` | Linked via `DanhSachHoaDon` status |
| `biz_104` | Coffee Shop | Single Excel (`DonHang_ChiTiet.xlsx`) | `Tổng tiền` | `DD/MM/YYYY` | `Trạng thái đơn hàng == 'Đã hoàn thành'` |
| `biz_101` | Retail / Grocery | Single CSV (`ban_hang.csv`) | `Thanh tien` | Vietnamese text (`1 thg 6 2025`) | `Kết quả == 'Xong'` |

### Critical Cross-Store Data Takeaways:
1. **Double-space inconsistency is universal:** Both `dev_007` (`Bia  Sài Gòn`) and `biz_101` (`Coca  Cola 330ml`) contain double-space typos in their raw POS transaction logs. Safe whitespace collapsing is mandatory across all stores.
2. **Date parsing requires multi-engine support:** `biz_101` stores dates as Vietnamese strings (`1 thg 6 2025`), `biz_115`/`biz_104` use `DD/MM/YYYY`, while `biz_106` uses standard ISO `YYYY-MM-DD`.
3. **Numeric formatting requires sanitization:** `biz_115` stores monetary values as formatted strings (e.g. `'136,000.0000'`), which concatenate rather than sum if loaded directly without currency cleaning.

---

## 5. Architectural Requirements for Safe Generalization

Before any T06 exact-match module is promoted into production:
1. **Longest-Match Priority:** Catalog items MUST be sorted by string length descending before containment checks. Compound names must always be evaluated before their sub-phrases.
2. **Canonical Modifier Extraction:** Modifiers (size, package volume, diameter, model) must be extracted into a structured slot dictionary and stripped from the matching string so `size M` matches `(M)`.
3. **Word-Boundary Token Enclosure:** Substring matching must be bounded by regex word boundaries (`\b`) to prevent partial word merges.
4. **Preserve Conservative Abstention:** Unmatched or ambiguous queries must remain 100% abstained. Zero-filling is permanently prohibited.
