# Zalo AI Challenge 2026 — Track DataMate | Team `[ITIS]Mythos` (`itismythos`)

<p align="center">
  <b>Offline, Deterministic-First Hybrid Business Intelligence & Text-to-SQL System for Vietnamese SMEs</b><br/>
  <i>Public Test Peak: <b>0.968 PA (v17)</b> · Clean-Room Docker Freeze (v18) · Private Test V1 & V2</i>
</p>

<p align="center">
  <a href="#-english-documentation">English</a> •
  <a href="#-tài-liệu-tiếng-việt">Tiếng Việt</a>
</p>

---

<a name="-english-documentation"></a>
## 🇬🇧 English Documentation

### 1. Competition Overview & Scoring Metric
**DataMate (Zalo AI Challenge 2026)** challenges teams to build an offline analytical QA agent capable of answering Vietnamese natural-language business questions over heterogeneous, noisy store files (`.xlsx`, `.csv`, `.sqlite`, `.json`, `.md`).

The evaluation metric is **Penalized Accuracy (PA)**:
$$\text{PA} = \frac{N_{\text{correct}} - N_{\text{incorrect}}}{N_{\text{total}}}$$
- **Correct answer:** `+1`
- **Abstain (`{"type": "abstain"}`):** `0`
- **Incorrect answer / wrong format:** `-1`

Because wrong predictions are heavily penalized (`-1`), precision on answered questions (`> 50%` break-even, ideally `> 90%`) and disciplined abstention are just as critical as recall.

---

### 2. System Architecture & Pipeline

```text
Raw Store Files (.xlsx / .csv / .sqlite / README.md)
        │
        ▼
[1] Schema-Aware Normalization (engine_v5/dm/normalize.py, qwen_pipeline/prepare.py)
    ├─ Read-only ingestion (?mode=ro&immutable=1)
    ├─ Domain archetype detection (Retail, Pharmacy, Cafe, Bakery, Online Shop, Flower Shop, etc.)
    ├─ Unit conversion, header unmerging, & unified SQLite generation
    └─ Non-sales stores flagged as NO_SALES_ARCHETYPE -> Safe Abstain (0 pts)
        │
        ▼
[2] Deterministic Rule Engine v5 (engine_v5/dm/engine.py)
    ├─ Rulebook-aligned templates (Revenue, Order Count, AOV, Debt, Inventory/COGS, Industry Rules)
    └─ Strict slot contracts (is_clean_slot_contract) & semantic assertions
        │ (If engine abstains / unmapped)
        ▼
[3] Offline QLoRA Text-to-SQL Fallback (qwen_pipeline/predict_hybrid.py, qwen_verifier.py)
    ├─ Base: Qwen3.5-4B (4.660B) + LoRA Adapter (32.465M) = 4.692B params
    ├─ Deterministic decoding (temp=0.0, seed=42, enable_thinking=False)
    └─ Read-only SQLite execution (SELECT / WITH + custom FOLD() accent-insensitive matching)
        │
        ▼
[4] LOSO Safety Gate & Type Verifier (gate_config_loso.json)
    ├─ Leave-One-Store-Out calibrated precision thresholds
    └─ Strict Rulebook §9 JSON format & type validation -> Answer or Safe Abstain
```

---

### 3. Competition Journey & Milestones

1. **Phase 1 — Deterministic Engine Evolution (`v1` → `v14`):**
   - Built `engine_v5` from scratch to handle Vietnamese SME bookkeeping quirks (multi-row headers, merged cells, unit conversions, cancelled vs. returned orders, COD vs. debt, lunar/solar dates).
   - Iteratively patched edge cases across `3,000` training questions (`30` stores) and `1,000` public test questions (`14` stores).
2. **Phase 2 — QLoRA Text-to-SQL & LOSO Safety Gate (`v15` → `v17`):**
   - Fine-tuned **Qwen3.5-4B** (`adapter_real_4b`) on `142` execution-verified SQL samples from `24` training stores (`0%` overlap with `6` holdout validation stores).
   - Introduced **LOSO (Leave-One-Store-Out) Confidence Gating** (`gate_config_loso.json`) to suppress low-precision predictions under the `+1 / 0 / -1` metric.
   - **Milestone:** Achieved **`0.968` Penalized Accuracy** on the Public Test Leaderboard (`v17`).
3. **Phase 3 — Clean-Room Audit & Docker Freeze (`v18`):**
   - Conducted independent clean-room audits across all `14` public stores, isolating `16` subtle logic bugs and hardening offline reproducibility (`HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`).
   - Packaged and froze Docker image `zaic2026_datamate_itismythos:final` (`15.2 GB`) before the Nov 16 deadline.
4. **Phase 4 — Private Test V1 (Early Termination & Rule 8 Crisis):**
   - The initial Private Test (`pvt_004`–`pvt_024`) introduced unseen non-retail schemas (spa treatments, pawn shop, keg deposits) and triggered an unhandled regex edge case at question #310 (`30/06` parsed as month `30` in `extract_3_months` → `ValueError: month must be in 1..12`).
   - Using **Rule 8** (*early termination scores only written answers; rest count as abstain; $|PA_{\text{uploaded}} - PA_{\text{re-run}}| \le 0.03$*), we diagnosed that an empty `/result/submission.jsonl` on crash yields `PA(re-run) = 0.00000`, and submitted an all-abstain file (`0.00000`) to preserve Rule 8 reproducibility and avoid disqualification after the first run scored `-0.05600`.
5. **Phase 5 — Private Test V2 (Dual Submission Strategy):**
   - Organizers released **Private Test V2** (`pvt_003`–`pvt_019`, `500` questions), removing `pvt_020`–`pvt_024` (eliminating the question #310 crash completely).
   - Evaluated both submission slots on V2:
     - **Slot 1 (`No Abstain`, `500/500` answered):** `153` correct / `347` incorrect (`30.60%` acc) → **`-0.38800` PA**. (Notably, raw CSV/Excel domain solvers on the `337` expanded questions achieved `41.84%` accuracy vs. `7.36%` on the legacy gated subset.)
     - **Slot 2 (`Careful Abstain`, `163` answered / `337` abstain — Final):** `12` correct / `151` incorrect → **`-0.27800` PA**, matching the frozen Docker image 1:1 to guarantee Rule 8 compliance.

---

### 4. Model & Compliance Declarations
- **Base Model:** `Qwen/Qwen3.5-4B` (Revision `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a`, released `2026-03-02`, Apache-2.0)
- **Total Parameters:** `4.660B` base + `32.465M` LoRA = **`4.692B`** (`<= 15B` limit)
- **Runtime:** 100% offline (`HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `--network none`)

---

### 5. Repository Structure
```text
├── engine_v5/              # Core deterministic normalization, dataset & rule engine
│   ├── dm/                 # config, io, text, normalize, dataset, engine
│   └── tests/              # Unit & clean-room regression tests
├── qwen_pipeline/          # Hybrid inference, QLoRA SQL verifier, LOSO gate configs
│   ├── prepare.py          # Multi-format store -> SQLite normalizer
│   ├── predict_hybrid.py   # Primary hybrid inference & safety gate pipeline
│   ├── qwen_verifier.py    # Read-only SQL sandbox & Rulebook §9 type verifier
│   └── predict_v15.sh      # Docker container entrypoint
├── training_code/          # QLoRA SFT training script & data manifest
├── tests/                  # SQL safety, schema compliance & pipeline tests
├── Dockerfile              # Reproducible CUDA 12.8 offline container definition
├── requirements.txt        # Pinned Python dependencies
└── SUBMIT_*.jsonl          # Competition milestone submission outputs
```

---
---

<a name="-tài-liệu-tiếng-việt"></a>
## 🇻🇳 Tài liệu Tiếng Việt

### 1. Giới thiệu Bài toán & Thang điểm
**DataMate (Zalo AI Challenge 2026)** là bài toán xây dựng hệ thống AI phân tích dữ liệu kinh doanh chạy hoàn toàn offline, trả lời các câu hỏi tiếng Việt tự nhiên trên dữ liệu thực tế của các cửa hàng/hộ kinh doanh Việt Nam (nhiều định dạng rời rạc: `.xlsx`, `.csv`, `.sqlite`, `.json`, `.md`).

Hệ thống chấm điểm theo **Penalized Accuracy (PA)**:
$$\text{PA} = \frac{\text{Số câu đúng} - \text{Số câu sai}}{\text{Tổng số câu}}$$
- **Trả lời đúng:** `+1` điểm
- **Bỏ qua có chủ đích (`{"type": "abstain"}`):** `0` điểm
- **Trả lời sai / sai định dạng:** `-1` điểm

Vì mỗi câu sai bị trừ tới `-1` điểm, độ chính xác trên tập câu trả lời (phải vượt ngưỡng hòa vốn `> 50%`) và chiến lược biết **từ chối trả lời (abstain)** đúng lúc đóng vai trò sống còn.

---

### 2. Kiến trúc Hệ thống & Pipeline 4 Tầng

1. **Tầng 1 — Chuẩn hóa Dữ liệu Đa định dạng (`prepare.py`, `engine_v5/dm/normalize.py`):**
   - Đọc dữ liệu chỉ-đọc (`?mode=ro&immutable=1`), tự động xử lý gộp ô (merged cells), nhiều sheet theo tháng, quy đổi đơn vị lớn/cơ bản.
   - Nhận diện cấu trúc ngành hàng (`NO_SALES_ARCHETYPE` cho các bảng phi bán lẻ như bảng điểm, chấm công, phòng trọ, chi tiêu $\rightarrow$ tự động chuyển `abstain` an toàn).
   - Chuẩn hóa các cửa hàng bán lẻ thành cơ sở dữ liệu SQLite thống nhất (`orders`, `lines`, `extras`, `item_categories`, `customer_groups`, `unit_conversions`, `price_changes`, `staff_codes`).
2. **Tầng 2 — Deterministic Rule Engine (`engine_v5/dm/engine.py`):**
   - Bộ máy suy luận tất định bám sát từng điều khoản trong `Rulebook` (doanh thu, số đơn, hoàn/huỷ, công nợ, tồn kho/giá vốn, luật riêng từng ngành).
   - Áp dụng kiểm tra ràng buộc slot (`is_clean_slot_contract`) trước khi xuất đáp án.
3. **Tầng 3 — Fallback QLoRA Text-to-SQL (`predict_hybrid.py`, `qwen_verifier.py`):**
   - Sử dụng **Qwen3.5-4B** gắn **LoRA Adapter** (`adapter_real_4b`), giải mã tất định (`temp=0.0`, `seed=42`).
   - Sinh truy vấn SQL chỉ-đọc (`SELECT` / `WITH`), thực thi trong sandbox SQLite có hàm `FOLD()` hỗ trợ so khớp tiếng Việt không dấu, sau đó kiểm định chặt chẽ kiểu dữ liệu đầu ra.
4. **Tầng 4 — Bộ lọc An toàn LOSO (`gate_config_loso.json`):**
   - Ngưỡng lọc rủi ro được hiệu chỉnh theo phương pháp *Leave-One-Store-Out* trên tập train/holdout, chặn các dự đoán có độ tin cậy thấp để tối ưu PA.

---

### 3. Hành trình Thi đấu & Các Cột mốc Chính

1. **Giai đoạn 1 — Xây dựng Deterministic Engine (`v1` → `v14`):**
   - Xử lý hàng loạt đặc thù sổ sách Việt Nam (sổ ghi tay, đơn sàn TMĐT vs ngoài sàn, ngày âm/dương, đơn trả một phần).
   - Tinh chỉnh liên tục qua `3.000` câu tập Train (`30` cửa hàng) và `1.000` câu Public Test (`14` cửa hàng).
2. **Giai đoạn 2 — Tích hợp QLoRA & LOSO Gate (`v15` → `v17`):**
   - Huấn luyện QLoRA trên `142` mẫu SQL chuẩn hóa từ `24` cửa hàng train (`0%` rò rỉ sang `6` cửa hàng holdout).
   - **Thành tích đỉnh cao Public Test:** Đạt **`0.968` Penalized Accuracy** trên bảng xếp hạng Public (`v17`).
3. **Giai đoạn 3 — Kiểm toán Clean-Room & Đóng băng Docker (`v18`):**
   - Rà soát độc lập toàn bộ `14` cửa hàng public, cô lập `16` lỗi logic tinh vi và đóng gói Docker image `zaic2026_datamate_itismythos:final` (`15.2 GB`) chạy 100% offline trước hạn chót 16/11.
4. **Giai đoạn 4 — Private Test V1 & Bài học Xử lý Khủng hoảng Rule 8:**
   - Bộ Private Test đầu tiên (`pvt_004`–`pvt_024`) xuất hiện các domain hoàn toàn mới (spa/liệu trình, cầm đồ, cọc vỏ két bia) và làm bùng phát lỗi regex tại câu 310 (`30/06` bị nhận nhầm là tháng `30` $\rightarrow$ `ValueError: month must be in 1..12`).
   - Do image đã đóng băng ghi file output ở cuối vòng lặp, khi crash ở câu 310 file `/result/submission.jsonl` bị rỗng (`0 bytes`), đồng nghĩa kết quả re-run của BTC là `0.00000` (500 `abstain`).
   - Sau khi lượt nộp 1 đạt `-0.05600` (vượt ngưỡng sai lệch tái lập `0.03` của **Rule 8**), đội đã áp dụng giải pháp nộp file `all-abstain` (`0.00000`) ở lượt 2 để kéo điểm về `0` và khớp tuyệt đối `0.00000` với Docker re-run, bảo toàn tính hợp lệ của bài thi.
5. **Giai đoạn 5 — Private Test V2 & Chiến lược 2 Lượt Nộp:**
   - BTC phát hành lại **Private Test V2** (`pvt_003`–`pvt_019`, `500` câu), loại bỏ nhóm store `pvt_020`–`pvt_024` (xóa bỏ hoàn toàn lỗi crash câu 310).
   - Thử nghiệm toàn bộ 2 lượt nộp trên V2:
     - **Lượt 1 (`No Abstain` — Trả lời `500/500` câu):** Đúng `153`, sai `347` (`30.60%`) $\rightarrow$ **`-0.38800` PA** *(nhờ bộ giải dữ liệu thô CSV/Excel trên 337 câu mở rộng đạt chính xác `41.84%`)*.
     - **Lượt 2 (`Careful Abstain` — Chốt sau cùng, `163` trả lời / `337` abstain):** Đúng `12`, sai `151` $\rightarrow$ **`-0.27800` PA**, khớp 1:1 với Docker image đã nộp để đảm bảo tuân thủ tuyệt đối **Rule 8**.

---

### 4. Hướng dẫn chạy lại (Inference & Training)

- **Chạy suy luận trong Docker Container:**
  ```bash
  bash /code/predict.sh
  ```
- **Tái lập quá trình huấn luyện QLoRA:**
  Xem chi tiết tại [`training_code/README.md`](training_code/README.md) và chạy:
  ```bash
  bash /code/training_code/train.sh
  ```
