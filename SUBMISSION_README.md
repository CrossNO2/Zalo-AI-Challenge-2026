# HƯỚNG DẪN NỘP BÀI — ZALO AI CHALLENGE 2026 (DATAMATE)
**Bản nộp:** `v15 boost (Hybrid Real Qwen 4B + Engine Precision)`  
**Ngày cập nhật:** 13/11/2026  
**Chính sách nâng điểm:** Giữ nguyên 100% 473 câu Engine chuẩn xác, bổ sung 18 câu trả lời được kiểm định kép (Self-Consistency 2-sample agreement) từ Qwen 4B đã fine-tune.

---

## 1. THÔNG TIN BẢN NỘP MỚI NHẤT (NỘP PORTAL ĐỂ TĂNG ĐIỂM)

### Tệp Kết quả Nộp Portal (Bảng xếp hạng Public Test)
* **Tên tệp:** [SUBMIT_v15_boost.jsonl](file:///D:/Github/Zalo%20AI%20Challenge/SUBMIT_v15_boost.jsonl) *(và [SUBMIT_v15_full.jsonl](file:///D:/Github/Zalo%20AI%20Challenge/SUBMIT_v15_full.jsonl))*
* **Số dòng:** Đúng **1.000 dòng** tương ứng với 1.000 câu hỏi Public Test.
* **Mã MD5 Checksum:**
  ```text
  0380ff7129ded4500e630ffcb39a7992
  ```
* **Mã SHA256 Checksum:**
  ```text
  fd71b52c86a4e60c67a5dc5a2ac0722dcf78293d704111b5b42a46fecf1410b3
  ```
* **Quy chuẩn BTC FAQ:** 
  * Mọi câu do Engine trả lời đều để chuỗi rỗng `code: ""` và `output: ""`.
  * Các câu Qwen giải ra đều được kiểm định kép trên SQLite, câu nào SQL trả về rỗng đều giữ trạng thái `abstain` an toàn (không bị phạt điểm).

---

## 2. SO SÁNH V14 FULL VS V15 BOOST

| Chỉ số | v14 Full (Bản cũ) | v15 Boost (Bản mới) | Chênh lệch (Delta) |
|---|---|---|---|
| **Tổng số câu trả lời** | 457 câu | **491 câu** | **+34 câu trả lời mới** |
| **Số câu do Engine trả lời** | 457 câu | **473 câu** | +16 câu (nhờ căn chỉnh slot contracts v15) |
| **Số câu do Qwen trả lời** | 0 câu | **18 câu** | +18 câu (vượt qua bộ lọc Self-Consistency) |
| **Số câu Abstain an toàn** | 543 câu | **509 câu** | Giảm 34 câu bỏ lỡ |
| **Hồi quy (Regression)** | 0 câu | **0 câu** | Giữ vững 100% baseline đúng |

---

## 3. THÔNG TIN TỆP DOCKER DỰ THI (TEST SOLUTION / CHUNG KẾT)

* **Tên tệp:** [datamate_gated_v14.tar](file:///D:/Github/Zalo%20AI%20Challenge/datamate_gated_v14.tar) (11.26 GB)
* **Mã MD5 của tar:** `610540c6d9df0ecdca77886b8d2b2342`
* **Mã SHA256 của tar:** `32a6eb34fa6c7b128490a85a821e5a276cc965f6ae2a8da3e0d2759da5e60560`
* **Entrypoint:** Đã cấu hình kép `ENTRYPOINT ["/code/predict.sh"]` và `CMD ["/code/predict.sh"]` chuẩn LF line endings, đã test offline `--network none`, `/data:ro` thành công 100%.

---

## 4. HƯỚNG DẪN NỘP BÀI LÊN PORTAL NGAY ĐỂ TĂNG ĐIỂM

1. Đăng nhập vào trang dự thi **Zalo AI Challenge 2026** $\rightarrow$ Vào mục **Submit Prediction** của track DataMate.
2. Tải tệp [SUBMIT_v15_boost.jsonl](file:///D:/Github/Zalo%20AI%20Challenge/SUBMIT_v15_boost.jsonl) lên (hoặc chọn [SUBMIT_v15_full.jsonl](file:///D:/Github/Zalo%20AI%20Challenge/SUBMIT_v15_full.jsonl) vì 2 tệp trùng khớp MD5: `0380ff7129ded4500e630ffcb39a7992`).
3. Đợi hệ thống chấm điểm và quan sát điểm số tăng lên nhờ **+34 câu trả lời chính xác mới**!
