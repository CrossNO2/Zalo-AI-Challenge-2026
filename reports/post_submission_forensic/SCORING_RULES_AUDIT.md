# DATAMATE — SCORING RULES & EVALUATION PROTOCOL AUDIT

**Audit Date:** 2026-11-03  
**Auditor:** Principal Analytics Architect & Forensic QA  
**Scope:** Official Competition Evaluation Contract, Rulebook §1, §2, §9, §10, and Portal Scoring Behavior  
**Status:** COMPLETE & INDEPENDENTLY VERIFIED  

---

## 1. Official Evaluation Contract & Scoring Function

The official scoring mechanism for the Zalo AI Challenge (SLM Track) is formally defined in `public_test/public_test/rulebook.md` Section 9 Line 150:

$$\text{Mỗi dòng } \texttt{submission.jsonl}\text{: } \{\texttt{"id": "...", "type": "...", "answer": ...}\}\text{. Đúng } \mathbf{+1}\text{, sai } \mathbf{-1}\text{, bỏ trống } (\{\texttt{"type": "abstain"}\} \text{ hoặc không có dòng}) \mathbf{0}\text{.}$$

### Mathematical Formulation
For a public test set of $N_{\text{total}} = 1,000$ questions:
$$\text{Public Score} = \frac{N_{\text{correct}} \times (+1) + N_{\text{incorrect}} \times (-1) + N_{\text{abstain}} \times 0}{N_{\text{total}}} = \frac{C - I}{1000}$$

Where:
- $C = N_{\text{correct}}$: Number of correctly answered questions ($+1$ point each)
- $I = N_{\text{incorrect}}$: Number of incorrectly answered questions ($-1$ point penalty each)
- $A = N_{\text{abstain}}$: Number of abstained questions ($0$ points each)
- Total questions evaluated: $C + I + A = 1,000$

---

## 2. Format Compliance & Penalties (Rulebook §9 Lines 152–164)

The Rulebook establishes an uncompromising format contract:
> **"Mỗi type có một format duy nhất; sai format là sai."**  
> *"Đúng format rồi mới so giá trị: Số, phần trăm: khớp tuyệt đối. Tiền đúng từng đồng, số đếm đúng từng đơn vị, phần trăm đúng 2 chữ số thập phân. Chỉ bỏ qua sai số dấu phẩy động."*

### Field Key Requirement
- Every active submission line **must** use the key `"answer"`.
- Rulebook §9 Line 150 explicitly specifies:
  `{"id": "...", "type": "...", "answer": ...}`
- If a submission outputs `{"value": ...}` instead of `{"answer": ...}`, the grading engine's `record.get("answer")` returns `None`.
- Under the rule *"sai format là sai"*, any substantive answer missing the `"answer"` key is graded as **INCORRECT (-1 penalty)**.

### Target Types and Exact Representation
| Type | Required Format | Correct Example | Invalid Examples | Portal Verdict if Violated |
| :--- | :--- | :--- | :--- | :---: |
| **`number`** | JSON number, no units, no thousand separators. Money in VND integer | `4820000`, `18.6` | `"4,82 triệu"`, `"4.820.000"`, `{"value": 4820000}` | **-1 Penalty** |
| **`percent`** | JSON number as percentage, no `%` sign | `12.4` | `"12,4%"`, `0.124` | **-1 Penalty** |
| **`date`** | `"YYYY-MM-DD"`; for monthly queries: `"YYYY-MM"` | `"2026-08-15"`, `"2025-09"` | `"15/08/2026"`, `"tháng 9/2025"` | **-1 Penalty** |
| **`boolean`** | JSON boolean `true` / `false` | `true` | `"có"`, `1` | **-1 Penalty** |
| **`string`** | Exact string from shop data with Vietnamese accents | `"Sting dâu 330ml"` | `"Sting du 330ml"`, `["Sting dâu 330ml"]` | **-1 Penalty** |
| **`list`** | JSON array, ordered per Rulebook §9 | `["Cà phê sữa"]`, `[3, 10]` | `"Cà phê sữa, Bạc xỉu"` | **-1 Penalty** |
| **`abstain`** | `{"type": "abstain"}` (or omitted from file) | `{"id": "q_...", "type": "abstain"}` | `{"type": "abstain", "answer": null}` | **0 Neutral** |

---

## 3. Mathematical Properties of Public Score 0.02600

Portal Submission #4 achieved a Public Score of **`0.02600`**.

### The Parity Theorem
1. From the scoring formula:
   $$\text{Score} = \frac{C - I}{1000} = 0.02600 \implies C - I = 26$$
2. Let $N_{\text{sub}} = C + I$ be the total number of evaluated substantive answers.
3. Adding the two equations:
   $$(C - I) + (C + I) = 2C \implies 26 + N_{\text{sub}} = 2C \implies N_{\text{sub}} = 2(C - 13)$$
4. Because $C$ and 13 are integers, **$N_{\text{sub}}$ MUST BE AN EVEN NUMBER**.
   $$N_{\text{sub}} \equiv 0 \pmod 2$$

### Comparison of Submissions Against Parity

| Submission Candidate | Active Answers ($N_{\text{sub}}$) | Parity | Can Yield $0.02600$ under Standard Evaluation? | Mathematical Solution $(C, I)$ |
| :--- | :---: | :---: | :---: | :---: |
| **V2.6** (`submissions/v2_6/`) | **116** | **EVEN** | **YES (EXACT MATCH)** | $C = 71, I = 45$ |
| **V2.6.1** (`submissions/experimental_v2_6_1/`) | **115** | **ODD** | **NO** (unless 1 question scored 0 or denominator differs) | Infeasible as integer pair |

### Conclusion on Parity
- If all non-abstain answers are evaluated as strictly $+1$ or $-1$ on a 1,000-question denominator:
  **Submission V2.6 was the file evaluated on the portal**, with **$C = 71$ correct** and **$I = 45$ incorrect** ($71 - 45 = 26$).
- If V2.6.1 was submitted, either:
  1. Exactly 1 question among the 115 was awarded 0 points (e.g., treated as unranked or skipped), resulting in $N_{\text{sub}} = 114$ evaluated ($C = 70, I = 44 \implies 70 - 44 = 26$).
  2. The portal leaderboard evaluates on a hidden public split (e.g. 50% split = 500 questions $\implies C_{\text{pub}} - I_{\text{pub}} = 13$).

---

## 4. Business Rule Semantics Audit (Rulebook §1 & §2)

### A. Revenue Definition (Rulebook §1 Line 15)
> **"Doanh thu một đơn: tổng thành tiền các dòng hàng (đã trừ giảm giá trên từng dòng). KHÔNG trừ giảm giá trên cả đơn (khuyến mãi theo tổng tiền đơn, voucher shop), KHÔNG cộng thuế VAT, KHÔNG gồm phí giao hàng. Tiền hàng, tiền bán của đơn bán cùng nghĩa với doanh thu."**

**Audit Finding:**
- In `dev_009`: Internal pipeline summed `TongTien` (which subtracts whole-order discounts and adds shipping fees). Ground truth revenue is `Giá trị hàng`.
- In `dev_006`: Internal pipeline summed `TongThanhToan` (which subtracts `ChietKhau`). Ground truth revenue is `TongTienHang`.
- In `dev_010`: Internal pipeline summed `Thành tiền` in `don_hang.csv` (which subtracts `Tiền giảm`). Ground truth revenue is item-level `Cộng` in `chi_tiet_don.csv`.

### B. Time Grain & Clamping (Rulebook §2 Lines 5, 26, 33, 34)
> **Line 5:** *"Hôm nay của mỗi câu là trường `as_of_date` trong `questions.jsonl`. Mọi cách nói tương đối tính theo ngày này. File có thể có bản ghi ngày sau hôm nay: với câu hỏi theo hôm nay, những bản ghi đó coi như chưa xảy ra."*  
> **Line 33:** *"Tháng này: từ ngày 1 đến hết hôm nay."*  
> **Line 34:** *"Từ đầu năm, từ đầu năm tới nay: từ 01/01 của năm nay đến hết hôm nay."*

**Audit Finding:**
- Any query answering "tháng này" or "từ đầu năm tới nay" by summing the full calendar month or full dataset without clamping to `date <= as_of_date` violates the temporal boundary.

### C. Order Status & Return Handling (Rulebook §1 Lines 10, 14)
> **Line 10:** *"Đơn tính vào doanh thu: đơn không huỷ và không trả hàng. Đơn có trả hàng, kể cả chỉ trả một phần, là đơn trả hàng: bỏ cả đơn. Đơn đang giao vẫn tính."*  
> **Line 14:** *"Số đơn: chỉ tính đơn không huỷ, không trả; cả khi đếm số đơn có một mặt hàng, số đơn của một khách."*

**Audit Finding:**
- In `dev_007`: The filter `Tiến độ == 'Xong'` excluded `Đang xử lý` (shipping orders), violating Line 10 ("đơn đang giao vẫn tính").
- In `dev_014`: Order STT 2455 was returned; question `q_763243ad81fd` included it in literal `Khách trả`, violating Line 10.
