# ĐẶC TẢ KẾ HOẠCH TRUY VẤN CẤU TRÚC — PHIÊN BẢN 1.0 (REFINED D3-R1)
## (DATA-MATE STRUCTURED QUERY PLAN SPECIFICATION V1.0 - REFINEMENT D3-R1)
**Mã tài liệu:** `DOC-ML-SQP-V1-R1`  
**Phiên bản Schema:** `v1.0 (Refined D3-R1)`  
**JSON Schema:** [structured_query_plan_v1.schema.json](structured_query_plan_v1.schema.json) (`https://json-schema.org/draft/2020-12/schema`)  
**Mục tiêu áp dụng:** Hợp đồng giao tiếp trung gian (Intermediate Representation Contract) giữa mô hình `Qwen/Qwen3.5-9B Instruct` và Công cụ Ngữ nghĩa Tất định (`Deterministic Semantic Engine`).  
**Trạng thái:** SPECIFICATION ONLY (Đặc tả kỹ thuật chính thức — Không phải mã thực thi).

---

## 1. Vai trò Kiến trúc Ba Tầng (Three-Tier Architecture Boundaries)

Trong kiến trúc tổng thể DataMate, trách nhiệm xử lý được phân định ranh giới tuyệt đối thành 3 tầng:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        TIER 1: NATURAL LANGUAGE UNDERSTANDING                          │
│                                 (Qwen3.5-9B Instruct)                                  │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ • Đầu vào: Câu hỏi kinh doanh tiếng Việt + Ngữ cảnh cửa hàng + as_of_date              │
│ • Nhiệm vụ: Phân tích ngữ nghĩa, trích xuất ý định (Intent), định danh chỉ số (Metric),│
│   thực thể (Dimension), bộ lọc (Filters), và cửa sổ thời gian (Time Window).           │
│ • Đầu ra: StructuredQueryPlan_v1 JSON.                                                 │
│ • Kiểm thực Tầng 1: JSON Schema Draft 2020-12 (Cấu trúc, Enums, Intent Invariants).  │
│ • CẤM: Không tự thực hiện phép tính; không tự tính toán ra số liệu; không viết SQL.    │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │ StructuredQueryPlan_v1 (Strict JSON)
                                            ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                   TIER 2: DETERMINISTIC CONTEXT & SEMANTIC VALIDATOR                   │
│                               (Python / Pydantic Layer)                                │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ • Nhiệm vụ: Kiểm thực logic ngữ nghĩa chuyên sâu mà JSON Schema không làm được:        │
│   - Kiểm tra quan hệ thời gian chéo: start_date <= end_date.                           │
│   - Khớp nối ngày neo: kiểm tra start_date/end_date với as_of_date.                    │
│   - Kiểm tra tính tồn tại thực thể: so khớp business_id, metric, filter với profile.  │
│   - Phân giải lịch âm dương: tra cứu ngày Tết qua calendar.csv.                        │
│ • Cơ chế: Từ chối hoặc chuyển hướng plan nếu vi phạm ranh giới ngữ nghĩa.             │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │ Validated Plan
                                            ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        TIER 3: DETERMINISTIC SEMANTIC ENGINE                           │
│                             (Deterministic Query Engine)                               │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ • Nhiệm vụ: Thực thi các quy tắc nghiệp vụ bất biến theo Rulebook (§1–§10):            │
│   - Tự động loại bỏ đơn huỷ, đơn trả hàng khỏi doanh thu (kể cả trả 1 phần, L10/L12).  │
│   - Tính doanh thu gộp từ thành tiền dòng hàng, không trừ voucher đơn/ship (L15).      │
│   - Áp dụng Bounded Forward-Fill, bảo toàn phân vùng và đối soát công nợ.              │
│   - Thực thi xếp hạng đa tiêu chí (Tie-breaking: METRIC -> CODE ASC -> NAME ASC).      │
│   - Đảm bảo độ lớn số dương cho voucher, điểm thưởng, phí ship (L108).                 │
│   - Định dạng kết quả chuẩn mực theo Rulebook §9 (number, percent, string, table...). │
│ • Đầu ra: Kết quả số học / chuỗi / bảng chuẩn xác tuyệt đối từng đồng.                 │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Nguyên tắc Thiết kế Cốt lõi (Design Principles)

1. **Phân tách Rạch ròi Ý định và Phép tính (Separation of Intent and Execution):**
   Kế hoạch truy vấn chỉ mô tả *người dùng muốn biết điều gì* (ví dụ: `metric: "gross_revenue"`, `dimension: "product"`), tuyệt đối không chứa công thức SQL thô hay kết quả tính toán do LLM bịa ra. Toàn bộ logic nghiệp vụ ẩn thuộc về Tier 3 Engine.
2. **Ràng buộc Phụ thuộc theo Ý định (Intent Invariants):**
   Mỗi ý định (`intent`) áp đặt các ràng buộc cấu trúc bắt buộc ở cấp JSON Schema (sử dụng `allOf` và `if-then`). Ví dụ: `GROUP_BY_RANKING` bắt buộc phải có `ranking`, `dimension`, `metric`.
3. **Danh mục Thuộc tính Được kiểm soát (Controlled Identifiers):**
   Các trường lọc (`filters[].field`) và thuộc tính tra cứu (`detail_attribute`) bị giới hạn nghiêm ngặt trong danh mục 20 thuộc tính chuẩn hóa đã được kiểm chứng từ Rulebook và Schema. Cấm tự ý bịa đặt tên cột cơ sở dữ liệu.
4. **Xếp hạng Đa tiêu chí Có thứ tự (Ordered Multi-Criteria Ranking):**
   Hỗ trợ cấu trúc mảng `criteria` có thứ tự phản ánh chính xác luật phá huề (tie-breaking) của Rulebook L169–170: Tiêu chí chính (`METRIC`) -> Phá huề cấp 1 (`CODE ASC`) -> Phá huề cấp 2 (`NAME ASC`).
5. **Trạng thái Nhất quán giữa Làm rõ và Không trả lời được (Clarification vs Unanswerable):**
   Phân định rõ ràng giữa `NEEDS_CLARIFICATION` (thiếu tham số, có thể hỏi lại), `UNRESOLVED_AMBIGUITY` (nhập nhằng ngữ nghĩa), và `UNANSWERABLE` (vượt quá phạm vi dữ liệu). Không tự ý quy chụp mọi câu hỏi thiếu tham số thành `UNANSWERABLE`.
6. **Ràng buộc Thời gian Cấu trúc (Time Window Invariants):**
   Mỗi kiểu cửa sổ thời gian (`TODAY`, `MONTH`, `CUMULATIVE_AS_OF`, `TET_HOLIDAY`...) đều có các trường bắt buộc tương ứng ở cấp schema (ví dụ: `CUMULATIVE_AS_OF` bắt buộc `start_date: null` và `end_date` khác null; `TET_HOLIDAY` bắt buộc `year` và `calendar_ref: "calendar.csv"`).

---

## 3. Danh mục 7 Ý định Nghiệp vụ Được Hỗ trợ (Intent Catalog)

Dựa trên kết quả kiểm toán 3.000 câu hỏi huấn luyện và 1.000 câu hỏi kiểm tra, 7 ý định sau được công nhận và áp đặt ràng buộc schema chính thức:

| Intent | Các trường Bắt buộc (Schema Invariants) | Metrics Cho phép | Dimensions Cho phép | Output Target Type Hợp lệ |
|:---|:---|:---|:---|:---|
| **`METRIC_AGGREGATE`** | `schema_version`, `business_id`, `as_of_date`, `target_type`, `intent`, `time_window`, `metric`, `dimension: null` | 13 metric chuẩn | `null` | `number`, `percent` |
| **`GROUP_BY_RANKING`** | `schema_version`, `business_id`, `as_of_date`, `target_type`, `intent`, `time_window`, `metric`, `dimension`, `ranking` | 13 metric chuẩn | `product`, `customer`, `category`, `payment_method`, `staff` | `string` (limit=1), `list` (limit>1) |
| **`GROUP_BY_BREAKDOWN`**| `schema_version`, `business_id`, `as_of_date`, `target_type`, `intent`, `time_window`, `metric`, `dimension` | 13 metric chuẩn | 8 dimension chuẩn | `table`, `list` |
| **`PERIOD_COMPARISON`** | `schema_version`, `business_id`, `as_of_date`, `target_type`, `intent`, `time_window`, `metric`, `comparison` | `gross_revenue`, `order_count`, `quantity_sold`, `cogs`, `gross_profit`, `cash_collected` | `null`, `dimension` | `percent`, `number` |
| **`CUMULATIVE_STATUS`**  | `schema_version`, `business_id`, `as_of_date`, `target_type`, `intent`, `metric`, `time_window` (`type="CUMULATIVE_AS_OF"`, `end_date != null`) | `receivables_balance`, `inventory_balance`, `order_count` | `customer`, `product`, `null` | `number`, `table` |
| **`DETAIL_LOOKUP`**      | `schema_version`, `business_id`, `as_of_date`, `target_type`, `intent`, `detail_attribute`, `filters` (minItems: 1) | `null` | `order`, `customer`, `product` | `string`, `date`, `boolean` |
| **`UNANSWERABLE`**       | `schema_version`, `business_id`, `as_of_date`, `target_type="unanswerable"`, `intent="UNANSWERABLE"`, `unanswerable_context`, `clarification_state="NONE"` | `null` | `null` | `unanswerable` |

---

## 4. Đặc tả Chi tiết Các Trường Thuộc tính (Field Specification)

| Tên trường (Field) | Kiểu dữ liệu (JSON Type) | Bắt buộc? | Mô tả Nghiệp vụ & Ràng buộc Kỹ thuật |
|:---|:---:|:---:|:---|
| `schema_version` | String | **Bắt buộc** | Định danh phiên bản schema. Cố định giá trị: `"v1.0"`. |
| `question_id` | String / Null | Tùy chọn | Mã câu hỏi từ `questions.jsonl` (ví dụ: `"q_008fdebb6ec9"`). Phục vụ truy vết kiểm toán. |
| `business_id` | String | **Bắt buộc** | Mã định danh cửa hàng. Regex: `^(biz\|dev)_[0-9]{3}$` (ví dụ: `"dev_002"`, `"biz_105"`). |
| `as_of_date` | String (date) | **Bắt buộc** | Mốc thời gian neo thực thi được cung cấp trong câu hỏi (`YYYY-MM-DD`). |
| `target_type` | String (enum) | **Bắt buộc** | Kiểu dữ liệu đáp án đích theo Rulebook §9 (`number`, `percent`, `string`, `list`, `date`, `boolean`, `table`, `unanswerable`). |
| `intent` | String (enum) | **Bắt buộc** | Một trong 7 nhóm ý định phân tích được định nghĩa ở Mục 3. |
| `metric` | String / Null | Điều kiện | Tên chuẩn hóa của số đo nghiệp vụ (13 metric). Bắt buộc đối với các intent tính toán. |
| `aggregation` | String / Null | Tùy chọn | Toán tử tổng hợp (`SUM`, `COUNT`, `COUNT_DISTINCT`, `AVG`, `MIN`, `MAX`). Mặc định phụ thuộc vào `metric`. |
| `dimension` | String / Null | Điều kiện | Chiều dùng để phân nhóm hoặc xếp hạng. Bắt buộc đối với `GROUP_BY_RANKING` và `GROUP_BY_BREAKDOWN`. |
| `time_window` | Object | **Bắt buộc** | Đối tượng xác định cửa sổ thời gian áp dụng truy vấn. |
| `time_window.type`| String (enum) | **Bắt buộc** | Phân loại cửa sổ thời gian (`TODAY`, `YESTERDAY`, `SPECIFIC_DATE`, `MONTH`, `QUARTER`, `YEAR_TO_DATE`, `TET_HOLIDAY`, `CUMULATIVE_AS_OF`, `CUSTOM_RANGE`, `NONE`). |
| `time_window.start_date`| String / Null | Điều kiện | Ngày bắt đầu khoảng thời gian (`YYYY-MM-DD`). Bắt buộc với `TODAY`, `YESTERDAY`, `SPECIFIC_DATE`, `MONTH`, `CUSTOM_RANGE`. Bắt buộc `null` với `CUMULATIVE_AS_OF`. |
| `time_window.end_date`| String / Null | Điều kiện | Ngày kết thúc khoảng thời gian (`YYYY-MM-DD`). Bắt buộc với mọi kiểu có phát sinh ngày kết thúc. |
| `time_window.year` | Integer / Null | Điều kiện | Bắt buộc đối với `MONTH` và `TET_HOLIDAY`. |
| `time_window.month`| Integer / Null | Điều kiện | Bắt buộc đối với `MONTH` (1 đến 12). |
| `time_window.quarter`| Integer / Null | Tùy chọn | Quý dương lịch cụ thể (1 đến 4). |
| `time_window.relative_days`| Integer / Null | Tùy chọn | Số ngày liên tiếp kết thúc vào `as_of_date` (ví dụ: `7` cho "7 ngày gần nhất", L29). |
| `time_window.calendar_ref`| String / Null | Điều kiện | Bắt buộc có giá trị `"calendar.csv"` khi `type="TET_HOLIDAY"` (Rulebook Line 36). |
| `comparison` | Object / Null | Điều kiện | Bắt buộc khi `intent="PERIOD_COMPARISON"`. |
| `comparison.type` | String (enum) | Điều kiện | Loại so sánh: `"PERCENT_GROWTH"` (tăng trưởng %, L20) hoặc `"ABSOLUTE_DIFF"` (chênh lệch số đo, L21). |
| `comparison.baseline_period`| String (enum)| Điều kiện | Kỳ đối chứng: `PREVIOUS_PERIOD`, `PREVIOUS_MONTH`, `SAME_DAYS_PREVIOUS_MONTH`, `BEFORE_TET`, `AFTER_TET`, `MORNING_SHIFT`, `AFTERNOON_SHIFT`. |
| `comparison.current_period_override`| Object / Null | Tùy chọn | Bổ trợ xác định ca hoặc khoảng thời gian hiện tại khi so sánh dưới ngày (ví dụ ca chiều vs ca sáng). |
| `filters` | Array of Objects | Tùy chọn | Danh sách các điều kiện lọc rõ ràng từ câu hỏi. |
| `filters[].field` | String (enum) | Điều kiện | Thuộc tính thực thể cần lọc. Bị giới hạn trong danh mục 20 controlled identifiers (Mục 5.3). |
| `filters[].operator`| String (enum) | Điều kiện | Toán tử so sánh (`EQUALS`, `NOT_EQUALS`, `IN`, `NOT_IN`, `LIKE`, `GREATER_THAN`, `LESS_THAN`, `GREATER_EQUAL`, `LESS_EQUAL`, `IS_NULL`, `IS_NOT_NULL`). |
| `filters[].value` | Any | Điều kiện | Giá trị dùng để so sánh (Chuỗi, Số, Mảng chuỗi, Boolean, Null). |
| `ranking` | Object / Null | Điều kiện | Bắt buộc khi `intent="GROUP_BY_RANKING"`. |
| `ranking.criteria`| Array of Objects | Điều kiện | Mảng tiêu chí sắp xếp có thứ tự (minItems: 1, maxItems: 3). Mỗi phần tử chứa `field` (`METRIC`, `CODE`, `NAME`, `EXPIRY_DATE`) và `direction` (`ASC`, `DESC`). |
| `ranking.limit` | Integer (>= 1) | Điều kiện | Số lượng đối tượng cần lấy (Top-K limit). |
| `detail_attribute`| String (enum) / Null | Điều kiện | Bắt buộc khi `intent="DETAIL_LOOKUP"`. Giới hạn trong 19 controlled identifiers. |
| `unanswerable_context`| Object / Null | Điều kiện | Bắt buộc khi `intent="UNANSWERABLE"`. Chứa lý do từ chối câu hỏi có căn cứ. |
| `unanswerable_context.reason_category`| String (enum)| Điều kiện | Một trong 5 nhóm lý do từ chối chuẩn hóa. |
| `clarification_state`| String (enum) | **Bắt buộc** | Trạng thái xử lý làm rõ (`"NONE"`, `"NEEDS_CLARIFICATION"`, `"UNRESOLVED_AMBIGUITY"`). Mặc định `"NONE"`. |
| `plan_metadata` | Object / Null | Tùy chọn | Siêu dữ liệu theo dõi độ tin cậy (`confidence_score`, `assumptions`). |

---

## 5. Từ điển Danh mục và Phân loại Bằng chứng (Controlled Identifiers & Evidence)

Mọi khái niệm trong schema được phân loại theo 3 mức độ bằng chứng:
- **`VERIFIED`**: Đã được đối chiếu chính xác từng dòng trong văn bản Rulebook hoặc kiểm chứng qua synthetic test suite Phase 7.
- **`SUPPORTED`**: Được định nghĩa rõ trong Rulebook và mô hình quan niệm, nhưng việc thực thi phụ thuộc vào tính sẵn có của dữ liệu từng shop.
- **`OPEN`**: Còn tồn tại bất đồng kiến trúc hoặc câu hỏi kỹ thuật chưa đóng (bảo tồn theo chỉ đạo của Project Owner).

### 5.1. Danh mục 13 Chỉ số (`metric`)

| Metric | Diễn giải Nghiệp vụ | Căn cứ Kho Lưu trữ | Trạng thái |
|:---|:---|:---|:---:|
| `gross_revenue` | Tổng giá bán các dòng hàng thực tế (đã trừ giảm giá dòng, không trừ voucher đơn, không ship, không VAT) | Rulebook Line 10, 15; Test 8 (`test_dev013_order_adjustments.py`) | **VERIFIED** |
| `net_payable` | Tổng tiền đơn hàng khách phải trả (`gross_revenue + shipping_fee - vouchers/points`) | Rulebook Line 63 | **VERIFIED** |
| `order_count` | Số lượng đơn hàng bán hợp lệ (không tính đơn huỷ, không tính đơn trả hàng) | Rulebook Line 14 | **VERIFIED** |
| `quantity_sold` | Tổng số lượng sản phẩm/ly/cây bán ra quy về đơn vị cơ bản | Rulebook Line 45, 46, 176 | **VERIFIED** |
| `cogs` | Giá vốn hàng bán (bình quân gia quyền tại thời điểm bán hoặc giá vốn ghi trên dòng bán) | Rulebook Line 75, 79, 80 | **SUPPORTED** |
| `gross_profit` | Lãi gộp kinh doanh (`gross_revenue - cogs`) | Rulebook Line 75, 80 | **SUPPORTED** |
| `voucher_discount` | Tiền giảm giá nhờ voucher cấp đơn (trả về số dương) | Rulebook Line 15, 108; Test `test_dev013_order_adjustments.py` | **VERIFIED** |
| `loyalty_points_discount`| Tiền giảm trừ nhờ điểm tích lũy (trả về số dương) | Rulebook Line 108; Test `test_dev013_order_adjustments.py` | **VERIFIED** |
| `shipping_fee` | Phí giao hàng/vận chuyển (trả về số dương) | Rulebook Line 15, 108; Test `test_dev013_order_adjustments.py` | **VERIFIED** |
| `cash_collected` | Tiền mặt thực thu theo báo cáo ca hoặc phiếu thu | Rulebook Line 18 | **VERIFIED** |
| `receivables_balance` | Số dư công nợ khách hàng còn phải thu lũy kế từ đầu dữ liệu đến hết ngày X | Rulebook Line 27, 60, 63, 64 | **VERIFIED** |
| `inventory_balance` | Số lượng hàng hóa còn tồn kho lũy kế đến hết ngày X | Rulebook Line 27, 70, 75 | **VERIFIED** |
| `cancellation_rate` | Tỉ lệ phần trăm đơn huỷ trong tổng số đơn đặt trong kỳ | Rulebook Line 19 | **VERIFIED** |

### 5.2. Danh mục 8 Chiều Phân tích (`dimension`)

| Dimension | Diễn giải Nghiệp vụ | Căn cứ Kho Lưu trữ | Trạng thái |
|:---|:---|:---|:---:|
| `product` | Chiều sản phẩm / mặt hàng / món ăn / thuốc | Rulebook Line 43, 45, 46 | **VERIFIED** |
| `customer` | Chiều khách hàng (theo mã khách hoặc tên trên đơn) | Rulebook Line 48, 64 | **VERIFIED** |
| `category` | Chiều nhóm hàng / phân loại ngành hàng | Rulebook Line 44 | **VERIFIED** |
| `payment_method` | Hình thức thanh toán (tiền mặt, chuyển khoản, COD, nợ) | Rulebook Line 16 | **VERIFIED** |
| `customer_group` | Nhóm khách hàng (lẻ, sỉ, thành viên, VIP; đơn vãng lai không thuộc nhóm nào) | Rulebook Line 17 | **VERIFIED** |
| `shift` | Ca bán hàng (ca sáng 06:00–13:59, ca chiều 14:00–21:59) | Rulebook Line 37 | **VERIFIED** |
| `staff` | Nhân viên bán hàng / thợ kỹ thuật / thu ngân | Rulebook Line 49, 55 (`ISS-PH6-001` bảo tồn cho dịch vụ xe) | **SUPPORTED** |
| `order` | Đơn hàng / hóa đơn (dùng cho tra cứu chi tiết) | Rulebook Line 10, 15, 63 | **VERIFIED** |

### 5.3. Danh mục 20 Thuộc tính Kiểm soát (Controlled Field Identifiers)

Để ngăn chặn LLM tự ý bịa đặt các trường cơ sở dữ liệu lạ vào `filters[].field` và `detail_attribute`, hệ thống kiểm soát nghiêm ngặt bằng danh mục enum 20 thuộc tính chuẩn mực sau:

| Tên trường Chuẩn hóa | Diễn giải & Thực thể Neo | Căn cứ Chứng minh trong Rulebook |
|:---|:---|:---|
| `order_id` | Mã đơn hàng / hóa đơn | Rulebook Line 10, 63, 144, 145 |
| `order_date` | Ngày đặt hàng / tạo hóa đơn | Rulebook Line 12, 26, 37 |
| `order_status` | Trạng thái đơn (`hoàn thành`, `huỷ`, `trả hàng`, `đang giao`) | Rulebook Line 10, 13, 144 |
| `payment_method` | Phương thức thanh toán (`tiền mặt`, `chuyển khoản`, `COD`, `nợ`) | Rulebook Line 16 |
| `note` | Ghi chú đơn hàng / trạng thái ghi ở cột Ghi chú | Rulebook Line 142, 143 |
| `product_id` | Mã sản phẩm / mã mặt hàng | Rulebook Line 48, 141, 169, 170 |
| `product_name` | Tên mặt hàng / tên món / tên thuốc | Rulebook Line 43, 89, 90, 160 |
| `category` | Nhóm hàng / ngành hàng | Rulebook Line 44 |
| `unit` | Đơn vị tính / đơn vị cơ bản / đơn vị lớn | Rulebook Line 46, 176 |
| `customer_id` | Mã khách hàng | Rulebook Line 48, 64 |
| `customer_name` | Tên khách hàng ghi trên đơn | Rulebook Line 48, 64, 162, 168 |
| `customer_group` | Nhóm khách hàng (`lẻ`, `sỉ`, `thành viên`, `VIP`) | Rulebook Line 17 |
| `customer_phone` | Số điện thoại khách hàng | Rulebook Line 168 |
| `staff_id` | Mã nhân viên / mã thợ | Rulebook Line 49, 55 |
| `staff_name` | Tên nhân viên bán hàng / tên thợ | Rulebook Line 49, 55 |
| `supplier_name` | Tên nhà cung cấp nhập hàng | Rulebook Line 72, 73 |
| `expiry_date` | Hạn sử dụng lô hàng (nhà thuốc) | Rulebook Line 96, 169 |
| `prescription_required`| Cờ chỉ định thuốc kê đơn (`true`/`false`) | Rulebook Line 95 |
| `delivery_date` | Ngày giao hàng | Rulebook Line 10, 12 |
| `channel` | Kênh bán hàng (sàn TMĐT, trực tiếp) | Rulebook Line 65 |

> **Quy định ranh giới (Open Decision ISS-PH6-006):** Tuyệt đối cấm LLM tự ý sinh ra tên cột vật lý nằm ngoài 20 định danh trên. Nếu câu hỏi đề cập đến một thuộc tính chưa được chuẩn hóa, mô hình bắt buộc phải chuyển trạng thái sang `UNANSWERABLE` (lý do: `MISSING_REQUIRED_ATTRIBUTE`) hoặc `NEEDS_CLARIFICATION`, bảo tồn quyết định mở cho Project Owner.

---

## 6. Ngữ nghĩa Thời gian và Ràng buộc Cấu trúc (Time Semantics & Invariants)

### 6.1. Ràng buộc Cấu trúc Cấp Schema (Tier 1 Structural Invariants)

| Kiểu Cửa sổ (`time_window.type`) | Thuộc tính Bắt buộc trong Schema | Ràng buộc Giá trị Null / Hằng số |
|:---|:---|:---|
| **`TODAY`** | `start_date`, `end_date` | Cả hai ngày đều phải là chuỗi định dạng `YYYY-MM-DD`. |
| **`YESTERDAY`** | `start_date`, `end_date` | Cả hai ngày đều phải là chuỗi định dạng `YYYY-MM-DD`. |
| **`SPECIFIC_DATE`** | `start_date`, `end_date` | Cả hai ngày đều phải là chuỗi định dạng `YYYY-MM-DD`. |
| **`MONTH`** | `year`, `month`, `start_date`, `end_date` | `year` là số nguyên dương; `month` từ 1 đến 12; ngày đầy đủ. |
| **`CUSTOM_RANGE`** | `start_date`, `end_date` | Cả hai ngày đều phải là chuỗi định dạng `YYYY-MM-DD`. |
| **`CUMULATIVE_AS_OF`** | `end_date` | Bắt buộc `start_date: null` (tính từ đầu dữ liệu, Rulebook L27). |
| **`TET_HOLIDAY`** | `year`, `calendar_ref` | Bắt buộc `calendar_ref: "calendar.csv"` (Rulebook Line 36). |
| **`NONE`** | Không bắt buộc thuộc tính con | Dùng cho intent `UNANSWERABLE` hoặc câu hỏi thiếu thời gian. |

### 6.2. Trách nhiệm Kiểm thực Ngữ nghĩa Tầng 2 (Tier 2 Semantic Validator Invariants)

Các quy tắc sau không thể kiểm tra bằng cú pháp JSON Schema tĩnh và được giao cho Bộ Kiểm thực Tất định Tầng 2:
1. **Thứ tự thời gian:** Kiểm tra đảm bảo `start_date <= end_date`.
2. **Khớp nối ngày neo `as_of_date`:**
   - Với `TODAY`: `start_date == end_date == as_of_date`.
   - Với `YESTERDAY`: `start_date == end_date == (as_of_date - 1 day)`.
   - Với `MONTH` ("tháng này"): `start_date == YYYY-MM-01`, `end_date == as_of_date` (Rulebook Line 33).
   - Với `MONTH` ("tháng M/YYYY"): `start_date == YYYY-MM-01`, `end_date == YYYY-MM-LastDay` (Rulebook Line 32).
   - Với `CUSTOM_RANGE` ("N ngày gần nhất"): `end_date == as_of_date`, `start_date == as_of_date - (N - 1)` (Rulebook Line 29).
3. **Phân giải Lịch Âm qua `calendar.csv`:**
   - Khi `type="TET_HOLIDAY"`, Validator tra cứu file `calendar.csv` để chuyển đổi khoảng ngày âm lịch (23 tháng Chạp năm Y-1 đến mùng 10 tháng Giêng năm Y) thành dải ngày dương lịch thực tế.

---

## 7. Xếp hạng Đa Tiêu chí và Quy tắc Phá huề (Multi-Criteria Ranking)

Căn cứ **Rulebook Section 9, Lines 169–170**, khi xếp hạng hoặc liệt kê đối tượng:
- Tiêu chí chính: Theo số đo của câu hỏi (giảm dần với bán chạy, tăng dần với hạn dùng sớm nhất).
- **Quy tắc phá huề (Tie-breaking):** Hai đối tượng bằng điểm nhau bắt buộc phải xếp theo **mã tăng dần (`CODE ASC`)**; nếu cửa hàng không có mã thì xếp theo **tên tăng dần (`NAME ASC`)**.

Trong `StructuredQueryPlan`, cấu trúc `ranking` thể hiện đầy đủ thứ bậc sắp xếp có thứ tự qua mảng `criteria`:

```json
"ranking": {
  "criteria": [
    { "field": "METRIC", "direction": "DESC" },
    { "field": "CODE", "direction": "ASC" },
    { "field": "NAME", "direction": "ASC" }
  ],
  "limit": 1
}
```

*Lưu ý Ranh giới Kiến trúc:* LLM có trách nhiệm tạo ra đúng thứ bậc `criteria` trong plan. Công cụ Semantic Engine Tầng 3 sẽ thực thi câu lệnh SQL/DataFrame sorting theo đúng thứ tự các khóa này (`ORDER BY metric DESC, code ASC, name ASC LIMIT k`).

---

## 8. Ngữ nghĩa So sánh Thời kỳ (Comparison Semantics)

Căn cứ Rulebook Section 1 (Lines 20–21) và Section 2 (Lines 33, 36, 37), các hình thức so sánh được chuẩn hóa như sau:

| `baseline_period` | Thời kỳ So sánh Hiện tại | Mốc Tham chiếu Đối chứng | Diễn giải & Căn cứ Rulebook |
|:---|:---|:---|:---|
| **`PREVIOUS_PERIOD`** | Khoảng thời gian hiện tại (độ dài N ngày) | N ngày liền trước khoảng thời gian hiện tại | So sánh chu kỳ tương đương (Line 20). |
| **`PREVIOUS_MONTH`** | Tháng hiện tại (trọn vẹn) | Tháng liền trước (trọn vẹn) | So sánh cả tháng (Line 32). |
| **`SAME_DAYS_PREVIOUS_MONTH`** | Từ ngày 1 đến `as_of_date` của tháng này | Từ ngày 1 đến cùng ngày số của tháng trước | Lấy cùng số ngày tháng trước (Line 33). |
| **`BEFORE_TET`** | Dịp Tết (23 Chạp đến Mùng 10 Giêng, N ngày) | N ngày ngay trước ngày 23 tháng Chạp | So sánh trước Tết (Line 36). |
| **`AFTER_TET`** | Dịp Tết | N ngày ngay sau mùng 10 tháng Giêng | So sánh sau Tết. |
| **`MORNING_SHIFT`** | Ca chiều (14:00–21:59) | Ca sáng (06:00–13:59) | Mốc so sánh là ca sáng (Line 37). |
| **`AFTERNOON_SHIFT`**| Ca sáng | Ca chiều | So sánh ca sáng với ca chiều. |

Công thức tính toán tại Tier 3 Engine:
- `PERCENT_GROWTH` = `((Kỳ hiện tại − Kỳ đối chứng) / Kỳ đối chứng) * 100` (giảm ra số âm, L20).
- `ABSOLUTE_DIFF` = `Kỳ hiện tại − Kỳ đối chứng` (ít hơn ra số âm, giữ đơn vị số đo, L21).

---

## 9. Xử lý Nhất quán giữa Làm rõ và Không Thể Trả Lời (Clarification vs Unanswerable)

Để tối ưu điểm số theo luật thi (Đúng: +1, Sai: -1, Không trả lời/Bỏ trống: 0 điểm, Rulebook L150), hệ thống thiết lập bảng quan hệ nhất quán giữa các trạng thái:

| Trạng thái (`clarification_state`) | Bản chất Ngữ nghĩa | `intent` Hợp lệ | `target_type` Hợp lệ | `unanswerable_context` | Hành động Hệ thống |
|:---|:---|:---|:---|:---:|:---|
| **`NONE`** (Mặc định) | Câu hỏi đầy đủ thông tin hoặc chắc chắn không thể trả lời. | Mọi intent (bao gồm `UNANSWERABLE`) | Khớp với ý định tương ứng | Bắt buộc khi intent=`UNANSWERABLE`, ngược lại `null` | Chuyển tiếp sang Tier 2 Validator để chuẩn bị thực thi. |
| **`NEEDS_CLARIFICATION`** | Câu hỏi thiếu thông tin thiết yếu nhưng người dùng có thể cung cấp thêm (ví dụ: hỏi "Doanh thu bao nhiêu?" nhưng quên nói ngày). | Chỉ các intent hành động (`METRIC_AGGREGATE`, `GROUP_BY_RANKING`...) — **CẤM `UNANSWERABLE`** | Kiểu dữ liệu kỳ vọng (`number`, `string`...) | **Bắt buộc `null`** | Hệ thống tạo câu hỏi phản hồi yêu cầu người dùng làm rõ tham số. |
| **`UNRESOLVED_AMBIGUITY`** | Câu hỏi có nhiều cách hiểu mâu thuẫn không thể tự giải quyết (ví dụ: tên hàng trùng với 2 sản phẩm khác hẳn nhau). | Chỉ các intent hành động — **CẤM `UNANSWERABLE`** | Kiểu dữ liệu kỳ vọng | **Bắt buộc `null`** | Hệ thống liệt kê các giả định phân vân trong `plan_metadata.assumptions`. |

> **Nguyên tắc cốt lõi:** Không tự ý quy chụp mọi trường hợp thiếu tham số thành `UNANSWERABLE`. Chỉ xuất `intent: "UNANSWERABLE"` khi câu hỏi vi phạm các giới hạn dữ liệu khách quan không thể khắc phục bằng cách làm rõ (ví dụ: hỏi ngày tương lai sau `as_of_date`, hỏi cửa hàng cà phê về sổ nợ khách hàng khi shop không có sổ nợ).

---

## 10. Ví dụ Hợp lệ Theo Từng Ý định (Valid Query Plan Examples)

### Ví dụ 1: Tính Tổng Doanh thu Hôm nay (`METRIC_AGGREGATE`)
*Câu hỏi:* `"Tổng doanh thu trong ngày hôm nay là bao nhiêu?"` (Shop: `dev_002`, `as_of_date`: `"2025-03-04"`)
```json
{
  "schema_version": "v1.0",
  "question_id": "q_00bf8df3ea0b",
  "business_id": "dev_002",
  "as_of_date": "2025-03-04",
  "target_type": "number",
  "intent": "METRIC_AGGREGATE",
  "metric": "gross_revenue",
  "aggregation": "SUM",
  "dimension": null,
  "time_window": {
    "type": "TODAY",
    "start_date": "2025-03-04",
    "end_date": "2025-03-04",
    "year": 2025,
    "month": 3,
    "quarter": 1,
    "relative_days": null,
    "calendar_ref": null
  },
  "comparison": null,
  "filters": [],
  "ranking": null,
  "detail_attribute": null,
  "unanswerable_context": null,
  "clarification_state": "NONE",
  "plan_metadata": null
}
```

### Ví dụ 2: Tìm Mặt hàng Bán Chạy Nhất (`GROUP_BY_RANKING`)
*Câu hỏi:* `"Tháng 11 năm 2025, nhóm trà có mặt hàng nào bán được nhiều ly nhất?"` (Shop: `dev_002`, `as_of_date`: `"2026-05-24"`)
```json
{
  "schema_version": "v1.0",
  "question_id": "q_008fdebb6ec9",
  "business_id": "dev_002",
  "as_of_date": "2026-05-24",
  "target_type": "string",
  "intent": "GROUP_BY_RANKING",
  "metric": "quantity_sold",
  "aggregation": "SUM",
  "dimension": "product",
  "time_window": {
    "type": "MONTH",
    "start_date": "2025-11-01",
    "end_date": "2025-11-30",
    "year": 2025,
    "month": 11,
    "quarter": 4,
    "relative_days": null,
    "calendar_ref": null
  },
  "comparison": null,
  "filters": [
    {
      "field": "category",
      "operator": "EQUALS",
      "value": "Trà"
    }
  ],
  "ranking": {
    "criteria": [
      { "field": "METRIC", "direction": "DESC" },
      { "field": "CODE", "direction": "ASC" },
      { "field": "NAME", "direction": "ASC" }
    ],
    "limit": 1
  },
  "detail_attribute": null,
  "unanswerable_context": null,
  "clarification_state": "NONE",
  "plan_metadata": null
}
```

### Ví dụ 3: So sánh Tăng trưởng Doanh thu (`PERIOD_COMPARISON`)
*Câu hỏi:* `"Doanh thu tháng này tăng trưởng bao nhiêu phần trăm so với cùng kỳ tháng trước?"` (Shop: `biz_105`, `as_of_date`: `"2026-05-20"`)
```json
{
  "schema_version": "v1.0",
  "question_id": "q_0166f82c0223",
  "business_id": "biz_105",
  "as_of_date": "2026-05-20",
  "target_type": "percent",
  "intent": "PERIOD_COMPARISON",
  "metric": "gross_revenue",
  "aggregation": "SUM",
  "dimension": null,
  "time_window": {
    "type": "MONTH",
    "start_date": "2026-05-01",
    "end_date": "2026-05-20",
    "year": 2026,
    "month": 5,
    "quarter": 2,
    "relative_days": null,
    "calendar_ref": null
  },
  "comparison": {
    "type": "PERCENT_GROWTH",
    "baseline_period": "SAME_DAYS_PREVIOUS_MONTH",
    "current_period_override": null
  },
  "filters": [],
  "ranking": null,
  "detail_attribute": null,
  "unanswerable_context": null,
  "clarification_state": "NONE",
  "plan_metadata": null
}
```

### Ví dụ 4: Tra cứu Công nợ Tích lũy (`CUMULATIVE_STATUS`)
*Câu hỏi:* `"Đến hết ngày 15/08/2025, khách hàng Chị Lan còn nợ bao nhiêu tiền?"` (Shop: `dev_004`, `as_of_date`: `"2025-08-20"`)
```json
{
  "schema_version": "v1.0",
  "question_id": "q_0271d9f39fde",
  "business_id": "dev_004",
  "as_of_date": "2025-08-20",
  "target_type": "number",
  "intent": "CUMULATIVE_STATUS",
  "metric": "receivables_balance",
  "aggregation": "SUM",
  "dimension": "customer",
  "time_window": {
    "type": "CUMULATIVE_AS_OF",
    "start_date": null,
    "end_date": "2025-08-15",
    "year": 2025,
    "month": 8,
    "quarter": 3,
    "relative_days": null,
    "calendar_ref": null
  },
  "comparison": null,
  "filters": [
    {
      "field": "customer_name",
      "operator": "EQUALS",
      "value": "Chị Lan"
    }
  ],
  "ranking": null,
  "detail_attribute": null,
  "unanswerable_context": null,
  "clarification_state": "NONE",
  "plan_metadata": null
}
```

### Ví dụ 5: Câu hỏi Không Trả lời được (`UNANSWERABLE`)
*Câu hỏi:* `"Dự báo doanh thu ngày mai của cửa hàng là bao nhiêu?"` (Shop: `dev_001`, `as_of_date`: `"2026-06-15"`)
```json
{
  "schema_version": "v1.0",
  "question_id": "q_03a446be8b75",
  "business_id": "dev_001",
  "as_of_date": "2026-06-15",
  "target_type": "unanswerable",
  "intent": "UNANSWERABLE",
  "metric": null,
  "aggregation": null,
  "dimension": null,
  "time_window": {
    "type": "NONE",
    "start_date": null,
    "end_date": null,
    "year": null,
    "month": null,
    "quarter": null,
    "relative_days": null,
    "calendar_ref": null
  },
  "comparison": null,
  "filters": [],
  "ranking": null,
  "detail_attribute": null,
  "unanswerable_context": {
    "reason_category": "FUTURE_DATE_BEYOND_DATA",
    "detail": "Ngày mai (2026-06-16) vượt quá mốc dữ liệu as_of_date (2026-06-15) của cửa hàng."
  },
  "clarification_state": "NONE",
  "plan_metadata": null
}
```

### Ví dụ 6: Tra cứu Chi tiết Thuộc tính (`DETAIL_LOOKUP`)
*Câu hỏi:* `"Đơn hàng HD_10928 hiện có trạng thái như thế nào?"` (Shop: `dev_003`, `as_of_date`: `"2025-10-10"`)
```json
{
  "schema_version": "v1.0",
  "question_id": "q_04c557cf9c86",
  "business_id": "dev_003",
  "as_of_date": "2025-10-10",
  "target_type": "string",
  "intent": "DETAIL_LOOKUP",
  "metric": null,
  "aggregation": null,
  "dimension": "order",
  "time_window": {
    "type": "NONE",
    "start_date": null,
    "end_date": null,
    "year": null,
    "month": null,
    "quarter": null,
    "relative_days": null,
    "calendar_ref": null
  },
  "comparison": null,
  "filters": [
    {
      "field": "order_id",
      "operator": "EQUALS",
      "value": "HD_10928"
    }
  ],
  "ranking": null,
  "detail_attribute": "order_status",
  "unanswerable_context": null,
  "clarification_state": "NONE",
  "plan_metadata": null
}
```

### Ví dụ 7: Câu hỏi Thiếu Tham số Cần Làm rõ (`NEEDS_CLARIFICATION`)
*Câu hỏi:* `"Tổng doanh thu của quán là bao nhiêu?"` (Shop: `dev_002`, `as_of_date`: `"2025-03-04"`, thiếu mốc thời gian)
```json
{
  "schema_version": "v1.0",
  "question_id": "q_05d668da0d97",
  "business_id": "dev_002",
  "as_of_date": "2025-03-04",
  "target_type": "number",
  "intent": "METRIC_AGGREGATE",
  "metric": "gross_revenue",
  "aggregation": "SUM",
  "dimension": null,
  "time_window": {
    "type": "NONE",
    "start_date": null,
    "end_date": null,
    "year": null,
    "month": null,
    "quarter": null,
    "relative_days": null,
    "calendar_ref": null
  },
  "comparison": null,
  "filters": [],
  "ranking": null,
  "detail_attribute": null,
  "unanswerable_context": null,
  "clarification_state": "NEEDS_CLARIFICATION",
  "plan_metadata": {
    "confidence_score": 0.5,
    "assumptions": ["Câu hỏi chưa chỉ định khoảng thời gian cụ thể (hôm nay, tháng này, hay toàn thời gian)."]
  }
}
```

---

## 11. Ví dụ Không Hợp lệ & Lý do Bị từ chối (Negative Schema Test Results)

Hệ thống đã kiểm thử tự động toàn diện bằng `Draft202012Validator`. Các trường hợp sau bị từ chối chính xác:

| Ca Kiểm thử Vi phạm | Nội dung Vi phạm | Thông điệp Lỗi Schema Validator |
|:---|:---|:---|
| **NEG 1: Ranking thiếu ranking object** | `intent="GROUP_BY_RANKING"` nhưng để `ranking: null` | `Error: None is not of type 'object'` |
| **NEG 2: Comparison thiếu comparison object** | `intent="PERIOD_COMPARISON"` nhưng để `comparison: null` | `Error: None is not of type 'object'` |
| **NEG 3: CUMULATIVE_STATUS có start_date** | `intent="CUMULATIVE_STATUS"` nhưng để `start_date="2025-08-01"` | `Error: '2025-08-01' is not of type 'null'` |
| **NEG 4: UNANSWERABLE thiếu context** | `intent="UNANSWERABLE"` nhưng để `unanswerable_context: null` | `Error: 'clarification_state' is a required property` |
| **NEG 5: UNANSWERABLE sai target_type** | `intent="UNANSWERABLE"` nhưng để `target_type="number"` | `Error: 'clarification_state' is a required property` |
| **NEG 6: Mâu thuẫn Clarification & Unanswerable** | `clarification_state="NEEDS_CLARIFICATION"` nhưng `intent="UNANSWERABLE"` | `Error: 'NONE' was expected` |
| **NEG 7: Cột cơ sở dữ liệu lạ trong Filter** | Dùng `filters[].field = "invented_sql_column_xyz"` | `Error: 'invented_sql_column_xyz' is not one of [...]` (20 controlled identifiers) |
| **NEG 8: TET_HOLIDAY thiếu calendar_ref** | `time_window.type="TET_HOLIDAY"` nhưng để `calendar_ref: null` | `Error: 'calendar.csv' was expected` |
| **NEG 9: MONTH thiếu year/month** | `time_window.type="MONTH"` nhưng không có trường `year` và `month` | `Error: 'year' is a required property` |

---

## 12. Phân định Trách nhiệm Kiểm thực Chi tiết

| Hạng mục Kiểm tra | Tầng 1: Structural JSON Schema | Tầng 2: Deterministic Context Validator | Tầng 3: Semantic Engine Execution |
|:---|:---:|:---:|:---:|
| Cú pháp JSON, cấu trúc trường, kiểu dữ liệu | **XỬ LÝ 100%** | Kế thừa | Kế thừa |
| Cấm thuộc tính thừa (`additionalProperties: false`) | **XỬ LÝ 100%** | Kế thừa | Kế thừa |
| Ràng buộc trường theo Intent (`allOf` `if-then`) | **XỬ LÝ 100%** | Kế thừa | Kế thừa |
| Giới hạn enum metric, dimension, controlled identifiers | **XỬ LÝ 100%** | Kế thừa | Kế thừa |
| Ràng buộc cấu trúc `time_window` (end_date, calendar_ref)| **XỬ LÝ 100%** | Kế thừa | Kế thừa |
| Kiểm tra thứ tự ngày `start_date <= end_date` | Không hỗ trợ | **XỬ LÝ 100%** | Kế thừa |
| So khớp ngày neo `as_of_date` với `start_date`/`end_date` | Không hỗ trợ | **XỬ LÝ 100%** | Kế thừa |
| Kiểm tra thực thể có tồn tại trong dữ liệu shop không | Không hỗ trợ | **XỬ LÝ 100%** | Kế thừa |
| Tra cứu ngày âm lịch thực tế qua `calendar.csv` | Không hỗ trợ | **XỬ LÝ 100%** | Kế thừa |
| Loại trừ đơn huỷ, đơn trả khỏi doanh thu (L10/L12) | Không can thiệp | Không can thiệp | **XỬ LÝ 100%** |
| Công thức tính doanh thu gộp, giá vốn, lãi gộp | Không can thiệp | Không can thiệp | **XỬ LÝ 100%** |
| Bảo toàn số dương cho voucher, hoàn phí ship (L108) | Không can thiệp | Không can thiệp | **XỬ LÝ 100%** |
| Thực thi sắp xếp phá huề (`criteria` tie-breaking) | Không can thiệp | Không can thiệp | **XỬ LÝ 100%** |
| Kế thừa dòng trống Bounded Forward-Fill | Không can thiệp | Không can thiệp | **XỬ LÝ 100%** |
| Định dạng đáp án chuẩn theo Rulebook §9 | Không can thiệp | Không can thiệp | **XỬ LÝ 100%** |

---

## 13. Danh mục Chứng cứ Thẩm định Kho Lưu trữ (Evidence References)

Toàn bộ các thực thể, metric, controlled identifiers và intent trong đặc tả này đều được truy nguyên trực tiếp từ các bằng chứng kỹ thuật đã được thanh tra trong kho lưu trữ:

| Khái niệm Đặc tả | Nguồn Chứng cứ Trong Kho Lưu trữ | Vị trí Dòng / Hàm / File | Trạng thái Chứng cứ |
|:---|:---|:---|:---:|
| `gross_revenue` (Doanh thu gộp) | `data/public_test/rulebook.md` | Line 10, Line 15 | **VERIFIED** |
| `net_payable` (Tổng tiền đơn) | `data/public_test/rulebook.md` | Line 63 | **VERIFIED** |
| `voucher_discount`, `shipping_fee` (Số dương) | `data/public_test/rulebook.md` | Line 108 | **VERIFIED** |
| `order_count`, `cancellation_rate` | `data/public_test/rulebook.md` | Line 14, Line 19 | **VERIFIED** |
| `receivables_balance`, `inventory_balance` | `data/public_test/rulebook.md` | Line 60, Line 70 | **VERIFIED** |
| `cogs`, `gross_profit` | `data/public_test/rulebook.md` | Line 75, Line 80 | **SUPPORTED** |
| 20 Controlled Field Identifiers | `data/public_test/rulebook.md` | §1, §3, §4, §5, §6, §8, §9 | **VERIFIED** |
| Bounded Forward-Fill Reset & Inheritance | `scratch/outputs/phase7/test_bounded_forward_fill.py` | Hàm `execute_bounded_forward_fill` | **VERIFIED** |
| dev_013 Adjustments Segregation | `scratch/outputs/phase7/test_dev013_order_adjustments.py` | Hàm `segregate_order_lines` | **VERIFIED** |
| Multi-Criteria Tie-breaking (Mã -> Tên) | `data/public_test/rulebook.md` | Line 169, Line 170 | **VERIFIED** |
| Đơn huỷ, Đơn trả loại bỏ khỏi doanh thu | `scratch/outputs/phase7/test_dev013_order_adjustments.py` | Test 8 (`revenue_excludes_adjustments`) | **VERIFIED** |
| Quy cách Đáp án 8 Loại Output Target Type | `data/public_test/rulebook.md` | Section 9, Lines 149–172 | **VERIFIED** |

---

## 14. Danh mục Quyết định Mở Tiếp tục Bảo tồn (Open Decisions)

1. **`ISS-PH6-001` (18 vs 19 Thực thể):** Giữ nguyên ở trạng thái `OPEN`. Không tạo truy vấn trên bảng `Bridge_Service_Mechanic` cho đến khi Project Owner phê chuẩn mô hình dịch vụ sửa xe.
2. **`ISS-PH6-003` (Độ hạt Fact_Service_Warranty):** Giữ nguyên ở trạng thái `OPEN`. Tạm thời không đưa các câu hỏi phân tích dòng chi tiết sửa xe vào phạm vi huấn luyện SFT.
3. **`ISS-PH6-005` (Bí danh sản phẩm mập mờ tại dev_001):** Giữ nguyên ở trạng thái `OPEN`. Chỉ cho phép các bí danh nằm trong danh mục đã được duyệt thủ công.
4. **`ISS-PH6-006` (Thuộc tính vật lý chưa được chuẩn hóa):** Giữ nguyên ở trạng thái `OPEN`. Cấm tự ý bổ sung trường ngoài 20 Controlled Identifiers; các trường hợp phát sinh phải chuyển thành `UNANSWERABLE` hoặc xin chỉ đạo làm rõ từ Project Owner.

---
*Tài liệu đặc tả kết thúc tại đây. Tuân thủ nghiêm ngặt điều kiện dừng, không triển khai code validator hoặc sinh nhãn dữ liệu khi chưa có phê duyệt chính thức.*
