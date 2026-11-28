# DataMate — Rulebook

Đáp án tính theo các điều dưới đây, trừ khi câu hỏi hoặc README của shop quy định khác; câu hỏi thắng README.

**Hôm nay** là trường `as_of_date` của câu, chưa hết ngày: kỳ kéo tới hôm nay dừng ở hết hôm qua, trừ khi câu ghi đến hết hôm nay. Bản ghi sau hôm nay coi như chưa xảy ra, trừ trạng thái huỷ, trả hàng ghi trên đơn.

## 1. Đơn hàng và doanh thu
| Điều | Quy định |
|---|---|
| Đơn tính | mỗi đơn đúng một trạng thái: hoàn thành, huỷ, trả hàng hoặc đang giao. Đơn tính là đơn không huỷ, gồm đơn trả hàng và đơn đang giao; số đơn chỉ đếm đơn tính. Đơn trả hàng không trừ phần trả lại |
| Kỳ của đơn | theo ngày đặt |
| Doanh thu, tiền hàng, tiền bán | tổng thành tiền các dòng hàng của đơn tính; không trừ giảm giá trên cả đơn, không gồm thuế, phí giao |
| Bán chạy, bán nhiều | theo số lượng quy về đơn vị cơ bản |
| Hình thức thanh toán | theo hình thức ghi trên đơn; ghi nợ, COD là hình thức riêng |
| Phần trăm thay đổi | lấy kỳ trước làm mốc |
| Chênh lệch | kỳ hỏi trừ kỳ so |
| Tỉ lệ đơn huỷ | trên mọi đơn đặt trong kỳ, kể cả đơn huỷ |

## 2. Thời gian
| Cách nói | Nghĩa |
|---|---|
| Đến hết ngày X, cuối ngày X | tình trạng lúc hết ngày X, tính từ đầu dữ liệu |
| Tính đến, tính tới, đến, tới ngày X | tình trạng lúc hết ngày liền trước X |
| Từ X đến Y | gồm X và Y |
| N ngày gần nhất | N ngày liền nhau, kết thúc hôm qua |
| Quá N, hơn N, trên N, dưới N | không gồm N; từ N trở lên gồm N |
| Tuần | Chủ nhật đến thứ Bảy. Tuần này: đến hết hôm qua. Tuần trước: cả tuần liền trước |
| Tháng này, từ đầu năm | đến hết hôm qua |
| Tháng, quý không ghi năm | năm nay nếu không sau hôm nay, ngược lại năm trước. Quý theo dương lịch |
| Tết năm Y | mùng 1 đến hết mùng 7 tháng Giêng năm âm Y, theo `calendar.csv` |
| Dịp 14/2, 8/3, 20/10, 20/11 | từ 3 ngày trước đến hết ngày lễ |
| Ca sáng, ca chiều | theo giờ đặt đơn: ca sáng từ 6 giờ đến trước 14 giờ, ca chiều từ 14 giờ đến trước 22 giờ |

## 3. Khách, người bán
| Điều | Quy định |
|---|---|
| Khách | shop có mã khách: mỗi mã một khách. Shop không có mã: các cách ghi cùng chỉ một người là một khách, số điện thoại ghi kèm tên không thuộc tên; khác người là hai khách. Đơn không ghi khách hoặc ghi khách lẻ không phải khách |
| Danh bạ | shop có danh bạ: mỗi người trong danh bạ là một khách, mọi cách ghi tên người đó là một khách; thắng điều trên |
| Người bán giỏi nhất | nhiều đơn nhất |

## 4. Kho, nhập hàng
| Điều | Quy định |
|---|---|
| Quy đổi đơn vị | về đơn vị cơ bản theo hệ số của shop; đơn vị không có quy đổi là đơn vị cơ bản; đơn vị có số trong tên cho biết hệ số |
| Nhập trong kỳ | theo ngày phiếu, bỏ phiếu huỷ; nhập đầu kỳ là phiếu nhập |
| Nhập trừ bán | phần bán là số lượng của đơn tính, cùng đơn vị với phần nhập |
| Giá nhập bình quân | bình quân theo số lượng nhập |
| Tiền vốn của hàng theo lô | giá nhập của chính lô, quy về đơn vị cơ bản |

## 5. Theo ngành
Luật ngành thắng luật chung.

### Nhà thuốc
| Điều | Quy định |
|---|---|
| Số lượng, tiền vốn của hàng bán ra | theo ngày đơn, trừ phần khách trả lại |
| Hoạt chất | thuốc phối hợp nhiều hoạt chất là một loại riêng |
| Hàng của một nhà cung cấp | hàng thuộc các lô trên phiếu nhập của nhà cung cấp đó. Còn trong kho là phần còn tồn của lô |

### Vật liệu xây dựng
| Điều | Quy định |
|---|---|
| Đợt giao | mỗi đợt của mỗi đơn là một đợt, kể cả đơn sau đó trả hàng |
| Kỳ của đợt giao | theo ngày đi giao |
| Giao trong ngày | đợt giao đầu cùng ngày đặt |
| Lượng giao theo đơn vị lớn | số thập phân |

### Tiệm bánh
| Điều | Quy định |
|---|---|
| Hàng huỷ | phần còn lại của lô khi hết hạn; kỳ theo ngày huỷ |
| Tỉ lệ huỷ | của hàng nhập trong kỳ theo ngày nhập của lô, so với số nhập của chính lô, theo đơn vị cơ bản |
| Đơn đặt trước | ngày giao sau ngày đặt; giao trong kỳ theo ngày giao; số ngày đặt trước theo ngày lịch |

### Shop online
| Điều | Quy định |
|---|---|
| Doanh thu, số lượng | gồm đơn trên sàn và ngoài sàn |
| Kênh sàn | phí sàn, tiền về, voucher theo ngày sàn trả tiền; phí, voucher ghi số dương. Thực nhận là tiền hàng trừ voucher shop và phí sàn |
| Sản phẩm, mặt hàng | một SKU |
| Mẫu | tên sản phẩm bỏ màu và size. Tỉ lệ màu, size trong mẫu theo số lượng |
| Đối soát tiền sàn | đơn đặt trong kỳ theo ngày đặt; đơn sàn trả trong kỳ theo ngày thanh toán. Đơn chờ sàn trả tại ngày D: đơn sàn đặt đến hết D, không huỷ, chưa thanh toán đến hết D. Tiền theo thực nhận; tiền hàng của mẫu chưa trừ voucher shop |
| Vận đơn | theo ngày giao ghi ở từng dòng; phí bên giao hàng gồm mọi khoản bên giao hàng tính cho shop. COD thực nhận là tiền thu hộ của lần giao thành công trừ phí giao của mọi lần giao, chuyển hoàn |
| Phí sàn | phí cố định, phí dịch vụ, phí xử lý giao dịch |

### Tiệm hoa
| Điều | Quy định |
|---|---|
| Đơn vị | hoa lẻ tính theo cành; mẫu cắm sẵn theo đơn vị của nó, không phải hoa lẻ |
| Giá nhập một cành | số cành mua gồm cả cành héo |
| Hao hụt | cành bỏ so với cành mua |
| STT ở sổ bán | số thứ tự đơn trong tháng |
| Phí ship | của đơn đặt trong kỳ, trừ đơn huỷ |
| Tỉ lệ đơn của một kênh | trên số đơn cả kỳ |
| Đơn đặt trước chưa giao tại ngày D | đặt đến hết D, ngày giao trống hoặc sau D. Tiền cọc đang giữ là tổng cọc các đơn đó |
| Đơn đặt trước | doanh thu lấy ở sổ bán; giao trong kỳ theo ngày giao; số ngày giao sau theo ngày lịch. Cọc không phải doanh thu |

### Sổ chi tiêu
| Điều | Quy định |
|---|---|
| Phạm vi | chủ sổ và gia đình chủ sổ |
| Giao dịch ở nhiều file | tính một lần |
| Chi | khoản ra trong kỳ, loại chuyển nội bộ. Chuyển cho người thân là chi |
| Nhóm chi | đúng nhóm câu hỏi nêu. Hỏi một khoản thì chỉ lấy dòng có nội dung là khoản đó |
| Thu | tiền người khác chuyển đến; tiền từ tài khoản của chủ không phải thu |
| Tồn quỹ | gộp tiền mặt, mọi tài khoản và ví |
| Lãi tiền gửi, giao dịch được hoàn tiền | không phải chi, không phải thu, không vào tồn quỹ |

### Trường học
| Điều | Quy định |
|---|---|
| ĐTB môn học kỳ | TX hệ số 1, GK hệ số 2, CK hệ số 3; làm tròn nửa lên 1 chữ số thập phân. Thiếu GK hoặc CK thì không có ĐTB |
| ĐTB cả năm | ĐTB HK1 hệ số 1, HK2 hệ số 2, từ ĐTB học kỳ đã làm tròn; làm tròn như trên. Thiếu một học kỳ thì không có |
| TB lớp | trung bình ĐTB đã làm tròn của các em có ĐTB; làm tròn nửa lên 2 chữ số thập phân |
| Tỉ lệ đạt | trên số em có ĐTB |
| Tiến bộ | ĐTB HK2 trừ ĐTB HK1, đã làm tròn |
| Xếp loại | theo ĐTB đã làm tròn mọi môn của kỳ. Tốt: mọi môn từ 6,5, ít nhất 6 môn từ 8,0. Khá: mọi môn từ 5,0, ít nhất 6 môn từ 6,5. Đạt: mọi môn từ 3,5, ít nhất 6 môn từ 5,0. Còn lại Chưa đạt. Thiếu ĐTB một môn thì không xếp loại |
| Vắng | lượt vắng là một buổi vắng của một em; vắng của lớp là tổng buổi, không chia sĩ số |
| Vắng và điểm | vắng xét cả năm học; điểm kèm là ĐTB cả năm |
| Cả năm học | mọi tháng có điểm danh |
| Học sinh chuyển đến | tính vào mọi học kỳ của lớp |
| Khối | mọi lớp cùng số khối |
| Học phí | chưa đóng đợt k: đợt k bằng 0. Đóng thiếu là đã đóng đợt đó và còn nợ |

### Chấm công
| Điều | Quy định |
|---|---|
| Đi trễ | vào sau giờ vào ca cộng phút ân hạn; mỗi ngày một lần; ngày P, K, không có ca không tính |
| Giờ tăng ca | phần sau giờ hết ca, làm tròn khối đủ 30 phút từng ngày |
| Làm ca | có lịch ca và có giờ vào ngày đó |
| Ngày nghỉ theo đơn | đơn đã duyệt; ngày có ca trong khoảng của đơn; hỏi theo kỳ chỉ tính phần trong kỳ |

### Nhà trọ
| Điều | Quy định |
|---|---|
| Hoá đơn tháng M | thu trong tháng M + 1; không gồm nợ cũ |
| Chưa đóng đủ | phòng có người thuê, đã thu ít hơn phải thu gồm nợ cũ; hoá đơn chưa tới ngày thu cũng là chưa đóng |
| Còn nợ | gồm hoá đơn chưa tới hạn |
| Đóng sau hạn | theo ngày đóng ghi ở dòng hoá đơn của tháng đó; phòng chưa đóng đồng nào không tính |
| Đóng trước | nợ cũ âm. Còn đủ thì tháng đó không phải thu; không bù phòng khác; tính vào tiền đã thu |
| Trả phòng trừ cọc | không phải tiền đã thu, không phải nợ, vẫn thuộc tiền phải thu; phòng đó đã đóng đủ |
| Lấp đầy | trên mọi phòng; một tháng: có người ở trong tháng, kể cả một phần tháng |
| Tiền cọc đang giữ tại ngày D | cọc các lượt thuê đã vào đến hết D, chưa trả phòng; trả phòng ngày D là đã trả |
| Lầu, tầng | đếm từ trệt là tầng 1 |
| Thay đồng hồ điện | đồng hồ mới chạy từ 0 |

### Tiệm tóc – nail
| Điều | Quy định |
|---|---|
| Giá một buổi của thẻ liệu trình | tiền thẻ chia đều mọi buổi, kể cả buổi tặng |
| Lượt | mỗi ngày khách tới làm là một lượt; khách lẻ mỗi dòng một lượt |

### Cầm đồ
| Điều | Quy định |
|---|---|
| Tiền lãi khách đóng | gồm phần lãi trả kèm khi trả bớt gốc và khi chuộc |

### Đồ cưới
| Điều | Quy định |
|---|---|
| Tiệm thực thu | tiền thuê, phạt trễ, tiền đền, cọc khách huỷ bỏ lại; cọc gửi và cọc trả lại không phải thu; chi giặt hấp, sửa đồ không trừ |

## 6. Không trả lời được
Câu không trả lời được khi dữ liệu phát hành không đủ để chốt một đáp án hoặc trái với điều câu hỏi nêu. Nộp `{"type": "unanswerable", "reason": "…"}`. `reason` không chấm; dòng có `reason` không phải chuỗi tính như bỏ trống.
- Không suy thông tin file không ghi từ cột khác, trừ khi rulebook ghi cách lấy.
- Không lấy số liệu từ hiểu biết bên ngoài.
- Kỳ nằm hoàn toàn ngoài khoảng dữ liệu, hoặc shop không ghi loại thông tin cần: không trả lời được, không phải 0. Kỳ có một phần dữ liệu: tính trên phần đó.

## 7. Cách ghi trong file
| Cách ghi | Hiểu là |
|---|---|
| Tên gọi, nhãn | các tên cùng chỉ một thứ là một thứ; có mã thì theo mã |
| Ô trống ở dòng sau của cùng nhóm dòng | giá trị ở dòng đầu nhóm |
| Dòng tổng | số cộng ở dòng tổng không phải dữ liệu |
| Hai dòng giống nhau ở mọi ô của cùng một đơn (cùng mã đơn hoặc STT đơn) | tính một lần |
| Bảng không ghi theo đơn | hai dòng giống nhau ở mọi ô là hai lần ghi |
| tấn | 1.000 kg |
| củ | một triệu đồng |
| lít, xị | một trăm nghìn đồng |
| cá, cành ở ô tiền | một nghìn đồng |
| bom hàng, khách bom, bùng đơn | khách không lấy hàng, đơn huỷ |
| rằm, mùng, tháng Giêng, tháng Chạp, ngày ghi kèm "âm" | ngày, tháng âm lịch, đổi ra dương lịch theo `calendar.csv` |

## 8. Đáp án và chấm điểm
Mỗi dòng `submission.jsonl`: `{"id": "...", "type": "...", "answer": ...}`. Đúng +1, sai −1, bỏ trống (`{"type": "abstain"}` hoặc không có dòng) 0. Sai format là sai.

| type | Format |
|---|---|
| number | JSON number, không đơn vị, không dấu phân cách nghìn. Tiền là số nguyên VND |
| percent | JSON number là số phần trăm, không ký hiệu % |
| date | `"YYYY-MM-DD"`; câu hỏi theo tháng: `"YYYY-MM"` |
| boolean | `true` / `false` |
| string | theo điều Chuỗi, đủ dấu tiếng Việt |
| list | mảng JSON, có thứ tự; một phần tử vẫn là mảng |
| table | `{"columns": [...], "rows": [[...], ...]}` |
| unanswerable | `{"type": "unanswerable", "reason": "..."}` |

- **Số:** khớp tuyệt đối, bỏ qua sai số dấu phẩy động. Tiền làm tròn về đồng, nửa đồng lên; trung bình của tiền là tiền. Phần trăm và trung bình khác làm tròn 2 chữ số thập phân, trừ khi điều khác quy định.
- **Chuỗi:** không phân biệt hoa thường, khoảng trắng, dấu câu. Tên ghi họ tên, tên đầy đủ như trong danh mục, danh sách của shop; không nhận mã, tên gọi, viết tắt. Một loại có nhiều tên trong danh mục thì tên nào cũng đúng. Đối tượng không có danh mục: nhận mọi cách viết có trong file. Câu đòi mã thì ghi mã.
- **Danh sách:** đúng tập và thứ tự. Có số đo thì giảm dần, bằng nhau theo mã tăng dần; theo hạn dùng thì hạn sớm trước; không có số đo thì theo mã tăng dần.
- **Danh sách giá trị của các tháng, các ngày:** theo thứ tự thời gian.
- **Nhiều phần:** câu hỏi một đối tượng nhiều giá trị thì ghi `list` các giá trị câu hỏi đòi, theo đúng thứ tự câu hỏi nêu, mỗi phần đúng loại; câu hỏi nhiều đối tượng thì ghi `table`.
- **Bằng nhau:** xếp theo mã tăng dần, không có mã thì theo tên; hỏi một đối tượng lấy đối tượng đầu.
- **Bảng:** mỗi dòng một đối tượng; cột đầu là tên, các cột sau theo thứ tự câu hỏi. Thứ tự dòng không chấm.
- **Ô trong bảng:** tên theo điều Chuỗi; ngày `"YYYY-MM-DD"`, tháng `"YYYY-MM"`, số là JSON number; cột có đơn vị trong tên ghi số; nhãn là mức thuế suất ghi chuỗi có ký hiệu %; ngược lại ghi đúng như trong file.
