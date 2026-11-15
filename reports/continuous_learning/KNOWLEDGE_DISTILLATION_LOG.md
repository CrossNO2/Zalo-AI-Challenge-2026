# KNOWLEDGE DISTILLATION LOG — DATAMATE
*Cumulative Operational Insights & Root Cause Learnings*

---

## Log Entry 001 — dev_009 Settlement vs Item Value
- **Issue:** Why did V1.1 score -0.002 while V1.2 jumped to +0.018 (+0.020 improvement)?
- **Distilled Insight:** In `dev_009`, `danh_sach_hoa_don.csv` contains `TongTien` and `Giá trị hàng`.
  - `TongTien` reflects final cash collected after order-level discounts and adjustments.
  - `Giá trị hàng` reflects raw product line totals before global discounts.
  - Rulebook §1 states: "Doanh thu một đơn = tổng thành tiền các dòng hàng (đã trừ giảm giá trên từng dòng). KHÔNG trừ giảm giá trên cả đơn".
  - Therefore, `Giá trị hàng` is the exact canonical revenue column.
  - Furthermore, `dev_009` has 616 identical export duplicate rows and 540 summary rows with `Đối tác` starting with "Tổng ngày" that must be excluded.
- **Scope:** Store `dev_009` specific.

---

## Log Entry 002 — dev_006 SQLite Accounting Schema
- **Issue:** Why were 5 dev_006 revenue questions wrongly pruned during V3.1 optimization?
- **Distilled Insight:** In `dev_006/pos.sqlite`, table `don_hang` has both `TongTienHang` and `TongThanhToan`.
  - Naive evaluation assumed `TongThanhToan` was official revenue, creating a discrepancy with V3.0 values.
  - Detailed cross-table join analysis revealed: `TongTienHang` equals the sum of line items from `chi_tiet_don` after line discounts.
  - `TongThanhToan` includes VAT and order discounts.
  - Rulebook §1 confirms `TongTienHang` is the correct revenue column. All 5 questions in V3.0 were verified correct to the exact dong.
- **Scope:** Store `dev_006` specific.

---

## Log Entry 003 — dev_007 Mixed Serial Dates & Order Status
- **Issue:** Order counts for dev_007 failed when parsing dates naively.
- **Distilled Insight:**
  - `chi_tiet_hoa_don.csv` in `dev_007` contains a mixture of string dates (`DD/MM/YYYY`) and Excel serial numbers (e.g., `45689`).
  - Serial dates must be parsed with origin `1899-12-30`.
  - Valid transaction rows must be filtered with `Mã bill.str.startswith('ORD')` and `Tiến độ == 'Xong'`.
  - Correct order counts: Q3/2025 = 4,658; 2026-04-10 = 58.
- **Scope:** Store `dev_007` specific.

---

## Log Entry 004 — Router Exhaustive Slot Gate
- **Issue:** High-precision templates (T01, T02) were mistakenly matching complex queries with customer names, employee IDs, product SKUs, or payment methods.
- **Distilled Insight:** Pure store-level templates must implement an Exhaustive Slot Gate rejecting queries with residual entities:
  - Employee keywords: `nv`, `nhan vien`, `tho`, `bac si`
  - Customer keywords: `khach hang`, `doi tac`, `vip`, `no`, `con no`
  - Product keywords: `mat hang`, `san pham`, `thuoc`, `ly`, `chai`, `pvc`
  - Relative comparisons: `hon hay kem`, `ti le`, `tang truong`
- **Scope:** Global routing rule in `src/v4_0/query_engine/router.py`.

---

## Log Entry 005 — Full Public E2E Diagnostic (1,000 Questions) & Item Catalog Discovery
- **Issue:** Evaluating full Public coverage across T06, T13, T14, T12 and identifying root causes of entity matching failures.
- **Distilled Insight:**
  - **T06 Catalog Dependency:** Out of 334 T06 queries, 211 belong to stores without item detail catalogs (`dev_009` has only header CSV; `dev_004`, `dev_008`, `dev_012`, `dev_014` have heterogeneous units or unstructured notes).
  - **Entity Matching Nuances:** In `dev_007/chi_tiet_hoa_don.csv`, item names contain inconsistent internal spacing (e.g. `'Bia  Sài Gòn Special lon'` vs `'Bia Sài Gòn Special lon'`). Safe whitespace normalization collapses consecutive spaces and enables exact token grouping per Rulebook §9 ("không phân biệt khoảng trắng, dấu câu").
  - **Header-Detail Discrepancy Evidence:** `dev_006/pos.sqlite` confirms 1,316 orders (3.5%) exhibit `TongTienHang != SUM(TriGia)` due to order-level promotions and tax rounding adjustments. Detail queries must query `chi_tiet_don.TriGia`, while header queries must query `don_hang.TongTienHang`.
  - **Slot Gate Substring Boundary Pitfall:** Substring checks like `'bao' in u` falsely match `"bao nhiêu"`, and `'ong' in u` falsely match `"thành công"`. Word-boundary token matching (`\b`) is essential to prevent false rejections of natural language queries.
- **Scope:** Global execution & store catalogs (`dev_006`, `dev_007`, `dev_009`).

---

## Log Entry 006 — E2E Delta Audit & True T06 Inventory on dev_007
- **Issue:** Resolving the 46-question T06 inventory discrepancy (334 vs 288) and discovering true item-query cardinality on dev_007.
- **Distilled Insight:**
  - **Keyword-Mining False Positives:** In the initial inventory, 46 questions with words like "tiền" or "bán" were classified as T06. Semantic audit showed 37 are store revenue (T01) and 9 are order counts (T02). Reclassifying them prevents searching for non-existent items.
  - **dev_007 Census Truth:** In `dev_007`, only **exactly 3 questions** query an individual menu item (`q_5e195033ee9d`, `q_6a52cddced60`, `q_6b6025944b9d`). The remaining 21 "tiền bán" queries ask about shifts (ca sáng/ca chiều), whole-store totals, channels, or categories.
  - **Exact Abstention Accounting:** All 964 abstentions are mutually exclusive across 6 categories (243 missing catalog, 241 unsupported template, 172 slot gate, 162 provisional store, 78 unmatched entity, 68 unresolved period).
- **Scope:** Public census inventory, routing, and store `dev_007`.

---

## Log Entry 007 — EXP_006 Cross-Store Train Validation & Substring Shadowing Discovery
- **Issue:** Evaluating whether the exact-match entity resolution matcher developed on `dev_007` generalizes across multiple Train store verticals (`biz_115`, `biz_106`, `biz_104`, `biz_101`) without introducing false entity merges.
- **Distilled Insight:**
  - **100% Generalization on Authentic Train Queries:** On 20 real Train and baseline queries across 5 store types (gas/water/construction, milk tea, cafe, retail grocery, and restaurant), the exact-match engine achieved 20/20 PASS (100.0% precision).
  - **Substring Shadowing Hazard:** In catalogs containing both a base item and compound items sharing the same suffix (e.g. `'Latte (M)'` and `'Matcha latte (M)'`), naive substring search (`raw in query`) causes the shorter base item to greedily shadow the longer compound item. Candidates MUST be sorted by string length descending before matching.
  - **Double-Space POS Artifact is Universal:** Both `dev_007` (`Bia  Sài Gòn`) and `biz_101` (`Coca  Cola 330ml`) contain double spaces in raw transactional logs. Whitespace collapse (`\s+` -> `' '`) is universally necessary.
  - **Format Heterogeneity Across Stores:**
    - `biz_101` uses Vietnamese text dates (`1 thg 6 2025`) requiring dedicated regex parsing.
    - `biz_115` stores numeric currency as formatted strings (`136,000.0000`) requiring sanitization before summation.
    - `biz_106` stores line items across multiple multi-megabyte Excel files with two title rows.
  - **Gate Verdict:** `NOT_PROMOTED`. Discovery of the substring shadowing hazard successfully prevented an unverified promotion that would have incurred a -1 penalty on competitive evaluation.
- **Scope:** Entity resolution engine, multi-store data normalization, and promotion criteria.

---

## Log Entry 008 — EXP_007 Entity Matching Hardening & Zero-False-Positive Resolution
- **Issue:** Remediation of 5 failure mechanisms from EXP_006: substring shadowing (`Matcha latte` vs `Latte`), modifier syntax gaps (`size M` vs `(M)`), and unclassified sibling ambiguity (`Cadivi`, `Latte`).
- **Distilled Insight:**
  - **Decoupled Core Token vs Modifier Architecture:** A product's lexical core must be decoupled from structured modifiers (`size`, `volume_weight`, `dimension`, `model`). This enables exact token matching regardless of phrasing (`Latte size M` == `Latte (M)`).
  - **Subset Shadowing Elimination Theorem:** If candidate $A$'s core tokens are a strict proper subset of candidate $B$'s core tokens ($\text{core}(A) \subset \text{core}(B)$) and both match the query, candidate $A$ is shadowed and eliminated. This permanently resolves compound product collisions without relying on arbitrary string order.
  - **Sibling Ambiguity Guard:** When a query matches a product family whose catalog contains multiple variants with different modifiers, but the query omits that modifier dimension, the engine must return `AMBIGUOUS`. This guarantees zero-tolerance against unverified guessing.
  - **Vietnamese Regex Boundary Reality:** Naive `\b` fails on expressions containing punctuation like `Latte (M)`. Decoupling modifiers from tokens avoids regex boundary failures on closing parentheses.
  - **Verification Census:** 60/60 PASS (100.0%) across 40 adversarial stress tests and 20 Train/Baseline cases with 0 regressions on `dev_007`. Lookup latency averages 0.054 ms.
- **Scope:** `src/v4_0/query_engine/entity_matcher_hardened.py`.



---

## Log Entry 009 — EXP_008 Store Adapters & T06 E2E Integration
- **Issue:** Validating end-to-end integration of `HardenedEntityResolver` with store-specific data adapters (`VietnameseDateAdapter`, `CurrencyAdapter`) and verifying revenue aggregation on ground truth stores.
- **Distilled Insight:**
  - **POS CSV Excel Serial Date Hazard:** In Vietnamese retail POS CSV dumps (`dev_007`), some cashier records dump raw integer Excel serial numbers (`45689` = 2025-02-01). Standard date libraries fail on these mixed types, silently dropping rows (19 rows missed for *Sụn gà rang muối*). An adapter must detect serial numbers within the plausible retail epoch ($30000 \le \text{serial} \le 60000$) and convert via `datetime(1899, 12, 30) + timedelta(days=serial)`.
  - **Positive Accounting Status Invariant:** In systems like `biz_115`, transitional delivery states (`'Đang giao'`) exist alongside `'Đã hoàn thành'` and `'Đã hủy'`. Summing with `!= 'Đã hủy'` introduces pending deliveries as realized revenue (+3,900 VND error). Revenue queries must enforce strict positive equality: `Trạng thái == 'Đã hoàn thành'`.
  - **Strict Null Guarantee:** Replacing silent `0.0` fallbacks with `None` on corrupted currency or malformed dates guarantees that unverified or corrupted rows trigger an intentional pipeline abstention rather than corrupting revenue aggregates.
  - **E2E Zero Delta Parity:** 10 / 10 target queries across 4 diverse store verticals (`dev_007`, `biz_115`, `biz_104`, `biz_101`) achieved exact ground-truth revenue parity ($\Delta = 0$).
  - **Sub-millisecond Resolution:** Entity resolution executes in 0.101 ms per query, enabling fast offline and online batching without model latency.
- **Scope:** `src/v4_0/data_layer/store_adapters.py`, store contracts, revenue aggregation pipeline.

---

## Log Entry 010 — EXP_009 Public T06 Offline Diagnostic & Inventory Intent Separation
- **Issue:** Evaluating 288 frozen T06 Public questions with the hardened pipeline (`HardenedEntityResolver`, `VietnameseDateAdapter`, `CurrencyAdapter`), measuring verified unlocking capacity, and accounting for all abstentions.
- **Distilled Insight:**
  - **T06 Ingestion Noise Rate (54.5%):** Of the 253 unmatched questions in the T06 inventory, 138 are actually whole-store revenue queries (67), month-over-month growth calculations (22), category rollups (19), debt/trade-in queries (14), or purchase costs (10). They were grouped into T06 due to keyword heuristics ("tiền", "bán"). The hardened entity resolver acts as a robust semantic filter by safely returning `UNMATCHED` rather than hallucinating item matches.
  - **Legacy Error Correction in V3.3:** V3.3 had two erroneous legacy answers in `dev_007` (`q_6a52cddced60` and `q_6b6025944b9d`) caused by unhandled Excel serial dates and missing whitespace collapse, costing 2 penalties (-1 each). EXP_009 provides exact row parity and revenue matching ($\Delta = 0$), turning both into correct answers and unlocking `q_5e195033ee9d`, delivering a net gain of +5 points (+0.005 score).
  - **Contract Gate Protection on 6 Matched Items:** Authentic catalog items were identified in `dev_001` (Bia Heineken, Bia Sài Gòn Special), `dev_005` (Savi Losartan, Prednisolon Boston), and `dev_010` (Bao tay bao chân, Nước giặt D-nee). Enforcing the rule *"Do not calculate metrics from unverified store contracts"* holds these 6 items in `SEMANTICS_UNVERIFIED`, preventing potential -1 penalties until contracts are audited.
  - **Exact Mutually Exclusive Census (288 Total):** 3 Verified, 253 Unmatched, 14 Unsupported Store, 12 Missing Detail Data, 6 Semantics Unverified. Sum = 288.
- **Scope:** Public 288 T06 inventory, store contracts, intent classification, and V3.4 candidate roadmap.

---

## Log Entry 011 — DataMate V3.4 Candidate Creation from EXP_009 Evidence
- **Issue:** Assembling a production-ready V3.4 candidate applying only the three verified dev_007 corrections from EXP_009 while strictly preserving all other 997 records from V3.3.
- **Distilled Insight:**
  - **Surgical Candidate Assembly:** Applying only verified corrections (`q_5e195033ee9d` -> 8,700,000; `q_6a52cddced60` -> 22,161,000; `q_6b6025944b9d` -> 9,225,000) avoids risk of regression across the other 997 questions.
  - **Reversal of Historical Penalties:** In V3.3, `q_6a52cddced60` and `q_6b6025944b9d` incurred -1 penalties each due to legacy date filtering and whitespace bugs. Reversing both into correct answers yields +4 points net, and unlocking `q_5e195033ee9d` yields +1 point, totaling +5 points (+0.005 score).
  - **Enforcement of Non-Promotion of Unverified Items:** The 6 items matched in provisional stores (`dev_001`, `dev_005`, `dev_010`) remain safely abstained until store contract audits are completed.
  - **Verification Census:** Exactly 1,000 lines, 1,000 unique IDs, 3 changes, 997 identical records.
- **Scope:** `reports/candidates/v3_4/`, `submissions/v3_4/`.

---

## Log Entry 012 — Overnight Autonomous Qwen3.5-4B QLoRA SFT & StructuredQueryPlan_v1 Inference
- **Issue:** Fine-tuning and evaluating `Qwen/Qwen3.5-4B` in NF4 4-bit with LoRA on an RTX 3050 Laptop GPU (6GB VRAM) for Vietnamese business question translation to `StructuredQueryPlan_v1` JSON.
- **Distilled Insight:**
  - **Ampere BFloat16 vs FP16 on Windows:** NVIDIA Ampere (Compute Capability 8.6) natively supports BFloat16. Setting `fp16=True` in Hugging Face / TRL triggers `RuntimeError: "_amp_foreach_non_finite_check_and_unscale_cuda" not implemented for 'BFloat16'` because Qwen3.5 weights are natively BFloat16. Setting `bf16=True, fp16=False` disables PyTorch's `GradScaler` entirely, eliminating unscaling exceptions while maintaining rock-solid numerical stability without loss scaling.
  - **VRAM Envelope Management on 6GB GPU:** In NF4 4-bit with double quantization, base weights take 2,974.6 MiB VRAM. With gradient checkpointing and per-device batch size 1 (gradient accumulation 16), peak training VRAM was constrained to 5,046.3 MiB (82.1% capacity), maintaining 1,097.2 MiB safe headroom and zero OOM exceptions.
  - **Qwen3.5 Jinja Chat Template & Reasoning Tag Invariant:** In Qwen3.5, the default Jinja chat template includes thinking mode (`<think>\n`). When training SFT without thinking traces, the model learns `<think>\n\n</think>\n\n{"schema_version": ...}`. During inference, passing `enable_thinking=False` in `tokenizer.apply_chat_template` ensures the prompt ends right after `</think>\n\n`, causing the model to immediately emit pure `StructuredQueryPlan_v1` JSON starting from byte 0.
  - **Benchmark Validation Metric Parity:** Evaluating on 91 independent holdout samples achieved **100.0% valid JSON syntax**, **100.0% template alignment**, **96.7% intent accuracy**, and **96.7% metric accuracy**.
  - **Candidate V3.5 Zero Regression:** Candidate V3.5 strictly preserves 100% of the verified answers from V3.4 with 0 unintentional drift across all 1,000 public questions.
- **Scope:** `experiments/overnight_autonomous_qlora/`, LoRA checkpoints, inference pipeline, and candidate V3.5.
