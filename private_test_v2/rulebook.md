# DataMate — Rulebook

Mọi đáp án chuẩn tính theo các luật dưới đây. Câu hỏi nói khác thì làm theo câu hỏi; không nói thì áp luật mặc định ở đây. Nghĩa của thuật ngữ, viết tắt, đơn vị: xem §10.

**Hôm nay** của mỗi câu là trường `as_of_date` trong `questions.jsonl`. Mọi cách nói tương đối ("tháng này", "tuần rồi", "hôm qua", "còn bao nhiêu") tính theo ngày này. File có thể có bản ghi ngày sau hôm nay: với câu hỏi theo hôm nay, những bản ghi đó coi như chưa xảy ra. Riêng trạng thái huỷ, trả hàng của đơn lấy theo trạng thái ghi trên đơn, kể cả khi phiếu trả ghi ngày sau hôm nay.

## 1. Đơn hàng và doanh thu
| Luật | Mặc định |
|---|---|
| Đơn tính vào doanh thu | đơn **không huỷ** và **không trả hàng**. Đơn có trả hàng, **kể cả chỉ trả một phần**, là đơn trả hàng: bỏ **cả đơn**. Đơn đang giao vẫn tính |
| Bán được bao nhiêu tiền, thu về bao nhiêu tiền (cửa hàng, mặt hàng, nhóm hàng, dịp) | là **doanh thu** theo các luật của mục này, không phải tiền khách đã trả |
| Đơn thuộc kỳ nào | theo **ngày đặt**, không theo ngày giao hay ngày thu tiền. Đơn trả hàng sau kỳ, kể cả trả sau hôm nay, vẫn bị loại khỏi doanh thu kỳ đặt |
| Đơn bị huỷ | đơn có trạng thái huỷ. Đơn trả hàng **không** phải đơn huỷ |
| Số đơn | chỉ tính đơn không huỷ, không trả; cả khi đếm số đơn có một mặt hàng, số đơn của một khách. **Khách đã mua** trong kỳ là khách có ít nhất một đơn như vậy trong kỳ |
| Doanh thu một đơn | tổng **thành tiền các dòng hàng** (đã trừ giảm giá trên từng dòng). **Không** trừ giảm giá trên cả đơn (khuyến mãi theo tổng tiền đơn, voucher shop), **không** cộng thuế VAT, **không** gồm phí giao hàng. **Tiền hàng**, **tiền bán** của đơn bán cùng nghĩa với doanh thu |
| Doanh thu theo hình thức thanh toán | theo hình thức **ghi trên đơn**, không theo lần trả nợ về sau: đơn ghi nợ không tính vào tiền mặt hay chuyển khoản. Đơn **COD** là hình thức riêng, không tính vào tiền mặt |
| Doanh thu theo nhóm khách | nhóm theo cột nhóm khách (ở **danh sách khách**, hoặc ghi trên đơn). Đơn không ghi khách (khách vãng lai) **không thuộc nhóm nào**, kể cả nhóm `lẻ`. Tỉ trọng của nhóm chia cho doanh thu **cả shop** cùng kỳ, tính cả đơn vãng lai |
| Báo cáo tiền mặt theo ca | chỉ ghi **tiền mặt**, theo **giờ thu tiền**, gồm cả tiền khách trả nợ. Doanh thu, số đơn (của cả ngày, của một ca, theo hình thức thanh toán) tính từ đơn hàng theo ngày, giờ đặt như trên, không tính từ báo cáo ca |
| Tỉ lệ đơn huỷ trong kỳ | phần trăm đơn huỷ trong **mọi đơn đặt trong kỳ** (theo ngày đặt, **mọi trạng thái**: cả đơn huỷ, đơn trả, đơn đang giao). Làm tròn 2 chữ số thập phân. |
| Đơn bị bom | đơn kênh **mạng xã hội** bị **huỷ** (khách không nhận hàng). Tỉ lệ đơn bị bom: phần trăm trên **mọi đơn mạng xã hội** đặt trong kỳ (mọi trạng thái), làm tròn 2 chữ số thập phân |
| Phần trăm thay đổi, tăng trưởng | lấy **kỳ trước** làm mốc: tăng ra số dương, giảm ra số âm. Làm tròn 2 chữ số thập phân |
| Chênh lệch, hơn / kém, tăng / giảm bao nhiêu (số, không phải %) | **kỳ hỏi − kỳ so**: ít hơn ra số âm, giữ đơn vị của số đo |

## 2. Thời gian
| Cách nói | Nghĩa |
|---|---|
| Ngày X, hôm nay, hôm qua | hỏi số phát sinh (doanh thu, số đơn, giá bán…): chỉ **trong** ngày đó |
| Đến hết ngày X, cuối ngày X | hỏi số còn lại (còn nợ, còn tồn, còn hàng, chưa giao…): **tình trạng lúc hết ngày X**, tính mọi phát sinh **từ đầu dữ liệu** đến hết ngày X; không phải chỉ phần phát sinh trong ngày X |
| Từ X đến Y, trong khoảng X – Y | gồm cả X và Y |
| Nhóm X–Y (0–7 ngày, 8–15 ngày) | gồm cả X và Y |
| Tính đến hôm nay (không kèm tháng này) | là **mốc thời điểm**: tình trạng lúc hết hôm nay (còn nợ, còn tồn, còn thiếu), không phải kỳ **tháng này** |
| N ngày gần nhất | N ngày liền nhau **kể cả hôm nay**, ngày cuối là hôm nay |
| Quá N, hơn N, trên N, dưới N (ngày, điểm…) | **không** gồm N. **Từ N trở lên**, **đạt N trở lên** thì gồm N |
| Tuần | bắt đầu **thứ Hai** |
| Tuần này | từ thứ Hai của tuần chứa hôm nay đến hết hôm nay |
| Tuần trước, tuần rồi | **cả** tuần liền trước, thứ Hai đến Chủ nhật |
| Tháng M/Y (ghi số tháng) | cả tháng, từ ngày 1 đến hết ngày cuối tháng |
| Tháng này | từ ngày 1 đến **hết hôm nay**. So với tháng trước thì lấy **cùng số ngày** của tháng trước: từ ngày 1 đến hết ngày trùng số với hôm nay; tháng trước không có ngày đó thì đến hết tháng trước (vd hôm nay 31/03 thì so với cả tháng 2) |
| Từ đầu năm, từ đầu năm tới nay | từ 01/01 của năm nay đến **hết hôm nay** |
| Tháng M, quý Q không ghi năm | của **năm nay** nếu không sau hôm nay; sau hôm nay thì của **năm trước**. Quý theo dương lịch: quý 1 = tháng 1–3, quý 2 = tháng 4–6, quý 3 = tháng 7–9, quý 4 = tháng 10–12 |
| 3 tháng (xu hướng) | 3 tháng **trọn** liên tiếp, tháng nêu trong câu là tháng cuối. **Tăng liên tục** = tháng 2 > tháng 1 **và** tháng 3 > tháng 2; bằng nhau là không tăng |
| Cùng kỳ năm ngoái | cùng tháng, năm trước |
| Tết năm Y, dịp Tết, mùa Tết | từ ngày dương của **23 tháng Chạp** (năm âm Y − 1) đến **hết** ngày dương của **mùng 10 tháng Giêng** (năm âm Y). Tra lịch âm trong `calendar.csv` cùng thư mục với `rulebook.md` (cột `lunar_year`, `lunar_month`, `lunar_day`). **So với trước Tết** = cùng số ngày ngay trước 23 tháng Chạp |
| Dịp lễ | **dịp 14/2** (Valentine), **8/3**, **20/10**, **20/11** năm Y = từ **3 ngày trước** ngày lễ đến **hết** ngày lễ năm Y, theo ngày đặt (dịp 8/3 năm 2026: 05/03/2026 đến hết 08/03/2026, 4 ngày). **N ngày trước đó** của một dịp lễ là N ngày liền trước ngày đầu dịp |
| Ca sáng, ca chiều | theo giờ tạo đơn: ca sáng 06:00–13:59, ca chiều 14:00–21:59. So ca chiều với ca sáng: mốc là **ca sáng** |
| Mùa mưa, mùa khô | mùa mưa = tháng 5 đến hết tháng 11, mùa khô = tháng 12 đến hết tháng 4. So mùa mưa với mùa khô: mốc là **mùa khô** |
| Trung bình mỗi ngày | của một mùa, một dịp lễ, các ngày thứ X…: chia cho **số ngày lịch** của khoảng đó, kể cả ngày không có đơn, phiếu |

## 3. Xếp hạng
| Luật | Mặc định |
|---|---|
| Mặt hàng | dòng **Phí phục vụ** (quán ăn) không phải mặt hàng: không xếp hạng, không đếm. Vẫn tính vào doanh thu, kể cả mẫu số tỉ trọng nhóm hàng |
| Nhóm hàng | theo cột nhóm hàng (ở danh mục hàng, hoặc ghi trên dòng bán), đúng tên nhóm câu hỏi nêu; không gộp nhóm khác tên dù tên gần nhau (nhóm `trà` không gồm nhóm `trà sữa`) |
| Bán chạy | theo **số lượng quy về đơn vị cơ bản** (lon, gói, viên…), không theo số dòng hay số tiền; bỏ đơn huỷ, trả. Mặt hàng khác đơn vị cơ bản (viên với chai) vẫn xếp chung theo số đó. **Bán nhiều nhất**, **bán được nhiều nhất**, **hot nhất** cùng nghĩa với **bán chạy nhất** |
| Bán được bao nhiêu <đơn vị> (cái, gói, ly, cây…) | cộng số lượng quy về đơn vị cơ bản của các mặt hàng **có đơn vị cơ bản là <đơn vị>**, kể cả dòng bán theo đơn vị lớn (thùng, lốc); mặt hàng có đơn vị cơ bản khác không tính |
| Hàng lời nhất | theo **tổng lãi gộp** của mặt hàng (§5) |
| Xác định khách | Shop có mã khách: mỗi **mã khách** là một khách, hai mã trùng tên là hai khách; đơn không ghi mã (**khách lẻ**) không phải khách, không đếm và không xếp hạng. Shop không có mã khách: xác định khách theo **tên ghi trên đơn**: hai tên **chỉ khác cách viết** là cùng một khách, hai tên **khác chữ hoặc khác số** là hai khách; đơn **khách lẻ** không tính. Khách mua **nhiều tiền** nhất xếp theo doanh thu (§1). |
| Nhân viên bán giỏi nhất | theo **doanh thu** (§1) của nhân viên trong kỳ, không theo số đơn |
| Giá trị trung bình một đơn | doanh thu chia số đơn cùng kỳ (§1), làm tròn về đồng; nửa đồng làm tròn lên |
| Khách trung thành nhất | khách (xác định như dòng Xác định khách) có **nhiều ngày có mua nhất** trong kỳ; nhiều đơn cùng ngày tính một ngày. Không theo số đơn, số tiền hay nhóm khách |
| Khách sộp nhất | khách có **giá trị trung bình một đơn** cao nhất trong kỳ, chỉ xét khách có **từ 3 đơn trở lên** trong kỳ. Không theo tổng tiền |
| Khách hay đổi ý nhất | khách có **nhiều đơn huỷ nhất** trong kỳ: đếm số đơn, không theo tỉ lệ. Đơn trả hàng không phải đơn huỷ |
| Mặt hàng được ưa chuộng nhất | mặt hàng có mặt trong **nhiều đơn nhất** trong kỳ; một đơn mua nhiều cái vẫn tính một đơn. Khác **bán chạy** |
| Nhân viên, thợ chăm chỉ nhất | người có **nhiều ngày làm việc nhất** trong kỳ; ngày làm việc là ngày có ít nhất một đơn (phiếu, kể cả phiếu bảo hành) do người đó bán (làm). Không theo số đơn hay doanh thu |
| Ngày đắt khách nhất | ngày có **nhiều đơn nhất** trong kỳ. Không theo doanh thu |
| Giờ cao điểm | khung **một giờ tròn** theo giờ tạo đơn (từ h giờ đến trước h + 1 giờ) có nhiều đơn nhất trong kỳ. Đáp án là **giờ bắt đầu khung**, type `number` |

## 4. Công nợ
| Luật | Mặc định |
|---|---|
| Đơn được tính vào nợ | đơn không huỷ; **đơn trả hàng vẫn tính** nếu còn nợ |
| Nợ một đơn tại ngày X | phần chưa trả của **tổng đơn** (số khách phải trả cả đơn: đã trừ giảm giá trên cả đơn, **gồm phí giao**), tính các khoản trả đến hết ngày X. Còn nợ = cộng các đơn **còn nợ > 0** |
| Nợ theo khách | Xác định khách như dòng Xác định khách ở §3. Đơn **khách lẻ** vẫn tính vào **tổng nợ**, nhưng không có dòng trong bảng nợ theo khách. |
| Đơn COD, đơn bán qua sàn TMĐT | **không phải khách nợ**, kể cả khi chưa thu được tiền; bỏ khỏi công nợ và tuổi nợ |
| Tuổi nợ | số ngày tính từ **ngày đặt**, không từ hạn thanh toán. Đơn đặt hôm nay có tuổi nợ **0** ngày, đơn đặt hôm qua **1** ngày |
| Quá hạn thanh toán | số ngày tính từ **hạn thanh toán** ghi trên đơn, đếm như tuổi nợ; đơn không ghi hạn thì hạn là **ngày đặt** |
| Nợ thêm, trả nợ, thu nợ trong kỳ | chỉ đơn **ghi nợ**, không huỷ. **Nợ thêm**: phần tổng đơn chưa trả ngay trong ngày mua, của đơn đặt trong kỳ. **Trả nợ / thu nợ**: các khoản trả **sau ngày mua** có ngày trả trong kỳ, của mọi đơn ghi nợ (kể cả đơn kỳ trước, đơn trả hàng). Tiền trả cùng ngày mua là trả lúc mua. Hoàn tiền trả hàng không trừ |

## 5. Kho, nhập hàng, giá vốn
| Luật | Mặc định |
|---|---|
| Quy đổi đơn vị | về **đơn vị cơ bản** của mặt hàng, theo hệ số trong bảng quy đổi của shop (khác nhau theo shop và theo mặt hàng; không dùng hệ số chung). Nhiều bậc thì nhân hệ số qua từng bậc |
| Tiền nhập hàng trong kỳ | tổng tiền các phiếu nhập có **ngày phiếu** trong kỳ, bỏ phiếu huỷ. Phiếu, dòng ghi **nhập đầu kỳ** là phiếu nhập như mọi phiếu khác: có ngày phiếu trong kỳ thì tính. Nhà cung cấp nhập nhiều nhất = nhà cung cấp có tiền nhập cao nhất |
| Nhà cung cấp chính | nhà cung cấp có **nhiều phiếu nhập nhất** trong kỳ, bỏ phiếu huỷ. Khác nhà cung cấp nhập nhiều tiền nhất |
| Nhập trừ bán, chênh nhập và bán | phần **bán** là số lượng của đơn tính vào doanh thu (§1), quy về cùng đơn vị với phần nhập |
| Giá nhập bình quân một mặt hàng trong tháng | bình quân **theo số lượng nhập**, **không** phải trung bình cộng các mức giá nhập; theo đơn vị nhập, các phiếu có ngày phiếu trong tháng, bỏ phiếu huỷ |
| Còn bao nhiêu, tồn kho | tồn **cuối hôm nay**, sau mọi giao dịch kho đến hết hôm nay (hàng theo lô có hạn: theo §6) |
| Tồn theo đơn vị lớn (còn mấy thùng, mấy chai lẻ) | list 2 số `[số đơn vị lớn nguyên, số đơn vị cơ bản lẻ]`; không có phần lẻ thì số thứ hai là 0. Hàng nhiều cấp (hộp → vỉ → viên): phần lẻ vẫn tính bằng đơn vị cơ bản (viên), không đổi sang vỉ |
| Giá trị hàng tồn kho (theo giá vốn) | tồn **hết hôm nay** của từng mặt hàng nhân **giá vốn một đơn vị cơ bản ghi trong danh mục hàng**; chỉ tính hàng còn tồn |
| Mặt hàng hết hàng cuối ngày (cháy hàng) | mặt hàng **mua về để bán** (không tính món pha chế, chế biến tại chỗ) mà lúc **hết ngày** đó tồn kho bằng 0; hết giữa ngày nhưng nhập thêm trước cuối ngày thì không tính |
| Mặt hàng không bán được trong kỳ (ế, món đang bán mà không bán được) | mặt hàng cửa hàng **đã từng bán trước kỳ** (có trong đơn §1, không tính đơn huỷ, đơn trả) nhưng trong kỳ không có đơn nào (§1) mua mặt hàng đó |
| Giá bán X ngày D | đơn giá ghi trên dòng bán X của các đơn đặt ngày D, cho **một đơn vị cơ bản**, **trước** chiết khấu dòng; tính cả dòng của đơn huỷ, đơn trả |
| Hiệu ứng tăng giá | lần tăng giá = ngày D giá mới cao hơn giá liền trước (theo bảng giá); tăng lên cùng một giá nhiều lần thì lấy lần đầu. So số lượng (đơn vị cơ bản) **N ngày kể từ D** (tính cả D) với **N ngày ngay trước D**; cả hai khoảng bỏ đơn huỷ và đơn trả |
| Giá vốn | bình quân gia quyền theo lô nhập, tại thời điểm bán; không theo FIFO, không theo giá nhập lần cuối |
| Lãi gộp | Lãi gộp là doanh thu (§1) trừ giá vốn của hàng đã bán. Giá vốn của mỗi dòng bán bằng số lượng nhân với **giá vốn ghi trên dòng bán**; giá vốn này tính cho **một đơn vị bán**, cùng đơn vị với đơn giá. Không tự tính lại giá vốn từ phiếu nhập hay từ lô. Shop không ghi giá vốn trên dòng bán thì không trả lời được lãi gộp, kể cả khi danh mục có giá vốn. |
| Lãi ròng một tháng | lãi gộp của tháng trừ **mọi khoản** ghi trong sổ chi phí của tháng đó (thuê, điện, nước, lương…, kể cả sửa chữa, thay thiết bị); shop không có sổ chi phí thì không trả lời được |

## 6. Theo ngành
Luật riêng của từng ngành, dùng cùng với luật chung ở các mục trên. Khi luật ngành khác luật chung, theo **luật ngành**.

### Cà phê
| Luật | Mặc định |
|---|---|
| Size M, size L | món có tên kết thúc bằng `(M)` hoặc `(L)`, **không phân biệt hoa thường** |
| Topping ghi chung ô với món | món và topping là **hai** mặt hàng bán: số lượng, tiền của topping tính vào mặt hàng topping (cùng mặt hàng với topping ghi dòng riêng), không tính vào món |

### Nhà thuốc
| Luật | Mặc định |
|---|---|
| Thuốc kê đơn | **Thuốc kê đơn** = sản phẩm ghi kê đơn trong danh mục thuốc; mọi sản phẩm còn lại (thuốc không kê đơn, thực phẩm chức năng, dụng cụ y tế) là **hàng không kê đơn**. Tỉ lệ kê đơn tính theo doanh thu |
| Hàng hết hạn trong N ngày tới | tính tại hôm nay D: lô còn tồn có hạn dùng từ D đến hết ngày D + N (tính cả hai đầu). **Tiền vốn** là giá trị phần **còn tồn** của lô, theo giá nhập của chính lô đó quy về đơn vị cơ bản, không theo giá vốn bình quân |
| Doanh thu theo hoạt chất | doanh thu (§1) các thuốc có hoạt chất ghi **đúng như vậy** trong danh mục thuốc. Thuốc phối hợp nhiều hoạt chất (vd `Paracetamol + Cafein`) là **một loại riêng**, không tính vào từng hoạt chất trong đó |
| Lô gần hết hạn nhất của một thuốc | trong các lô còn tồn chưa quá hạn tại hôm nay, lô có hạn sớm nhất |
| Hàng của một nhà cung cấp | hàng thuộc các lô nhập trên phiếu nhập của nhà cung cấp đó; **bán ra** trong kỳ theo ngày đơn, bỏ đơn huỷ và đơn có trả hàng (§1); **tiền vốn** theo giá nhập của chính lô quy về đơn vị cơ bản, không theo giá vốn bình quân; **còn trong kho** là phần còn tồn của lô cuối hôm nay |

### Vật liệu xây dựng
| Luật | Mặc định |
|---|---|
| Giao nhiều đợt | tính đến hết hôm nay. **Số đợt giao trong tháng X** = số đợt có ngày giao trong tháng X; **mỗi đợt của mỗi đơn tính một đợt**, kể cả đợt của đơn sau đó trả hàng. **Còn thiếu** của một dòng: phần số đặt chưa giao, theo đơn vị cơ bản; chỉ đơn đã giao ít nhất một đợt; đơn trả hàng không còn thiếu |
| Giao trong ngày, chia nhiều đợt | đơn **giao trong ngày** là đơn có đợt giao đầu tiên cùng ngày đặt; đơn **chia nhiều đợt** là đơn có từ hai đợt giao trở lên; đợt đã chở vẫn tính dù đơn sau đó trả hàng |
| Lượng giao hỏi theo đơn vị lớn (mấy cuộn, mấy xe…) | đổi số đơn vị cơ bản ra đơn vị lớn theo hệ số; không chia hết thì trả **số thập phân**, không trả list `[nguyên, lẻ]` như tồn kho |

### Mẹ và bé
| Luật | Mặc định |
|---|---|
| Tiền giảm voucher, tiền giảm nhờ dùng điểm, phí ship | trả **số dương** (sổ ghi voucher, điểm là số âm); cộng theo **ngày của hoá đơn**; chỉ tính hoá đơn không huỷ, không trả |
| Số sữa, size bỉm | lấy theo cột Số / Size của danh mục: hàng để trống cột Số / Size thì không xếp vào số, size nào, dù tên hàng có số. Phần trăm của một size hay một hãng chia cho tổng số bịch mọi hàng **bỉm tã** cùng kỳ |
| Khách thành viên mới trong tháng | số khách có **Ngày đăng ký** trong tháng đó, kể cả khách chưa mua lần nào |

### Sửa xe
| Luật | Mặc định |
|---|---|
| Lượt xe, phiếu | mỗi dòng sổ sửa xe là **một lượt xe** (một phiếu), kể cả phiếu bảo hành; một xe tới hai lần là hai lượt. **Số phiếu, số lượt xe** của tiệm hay của một thợ tính cả phiếu bảo hành. Tiền trung bình một phiếu chia cho số phiếu **có thu tiền** (không tính phiếu bảo hành) |
| Việc ghi trong ô Làm gì | lượt xe có làm một việc = phiếu có việc đó, tính một lượt. `Nhớt` ghi trơn là nhớt máy, không phải nhớt láp; `ruột` ghi trơn là thay ruột mới, không phải vá. **Sửa điện** không gồm thay bóng đèn, thay ắc quy. **Phiếu bảo hành** **không** tính là lượt làm việc đó |
| Dòng xe, biển số | Tên dòng xe chỉ khác hoa/thường hoặc ghi tắt là cùng một dòng. **Số chiếc xe** mang tới = số biển số khác nhau, tính cả xe chỉ tới bảo hành |
| Thợ làm nhiều nhất | theo **số lượt xe**, kể cả phiếu bảo hành thợ đó làm |
| Bảo hành | Phiếu bảo hành (Tiền `0`) thuộc về **phiếu gốc**: phiếu có thu tiền gần nhất của cùng biển số, có ngày **trước** ngày phiếu bảo hành; nếu ngày đó có nhiều phiếu thì lấy phiếu ghi sau cùng (dòng dưới cùng). **Tỉ lệ bảo hành** bằng số phiếu bảo hành có ngày trong kỳ, chia cho số phiếu có thu tiền trong cùng kỳ; phiếu bảo hành của xe sửa từ kỳ trước vẫn tính. **Xe do thợ X sửa quay lại** đếm theo thợ của phiếu gốc, không theo thợ làm phiếu bảo hành. |
| Khách quen, xe tới nhiều lần | xác định xe theo **biển số**. Chỉ đếm phiếu **có thu tiền**: phiếu bảo hành không tính là một lần tới. **Xe khách quen** = xe có từ 2 phiếu có thu tiền trong kỳ. Câu hỏi **xe nào** thì trả lời bằng biển số |

### Cửa hàng điện thoại
| Luật | Mặc định |
|---|---|
| Thu máy cũ | **Khách phải trả** là tiền của đơn sau bớt và sau trừ máy cũ, gồm cả phần còn nợ. Tiền thu máy cũ **không** trừ vào doanh thu. Tổng khách phải trả, tiền thu máy cũ của một kỳ chỉ tính đơn không huỷ, không trả (§1) |
| Trả góp | Đơn trả góp là đơn **ghi nợ** (§4): phần góp chưa trả là tiền khách còn nợ, tiền góp mỗi kỳ là tiền khách trả nợ (tính vào thu nợ). Tiền góp không tính vào doanh thu, vì doanh thu đã tính đủ giá máy vào ngày mua; tiền trả trước không phải tiền góp. Câu hỏi khách nợ, mua chịu, trả nợ, thu nợ gồm cả đơn trả góp, dù shop ghi sổ góp riêng với sổ nợ. Kỳ góp có hạn **trước** ngày hỏi mà chưa góp đủ là **quá hạn**; kỳ có hạn đúng ngày hỏi thì chưa quá hạn. |
| Bảo hành | **Tỉ lệ bảo hành** của một quý bằng số **lượt** bảo hành có ngày nhận trong quý, chia cho số máy bán trong quý (bỏ đơn huỷ, đơn trả). Lượt bảo hành của máy bán từ quý trước vẫn tính. |
| Dòng máy, hãng | **dòng máy** = phần tên hàng đứng trước dung lượng `…GB` (`iPhone 16 Pro Max 256GB Titan Đen` → `iPhone 16 Pro Max`); tên không có phần `…GB` thì dòng máy là cả tên (`Nokia 105 4G`: `4G` là mạng, không phải dung lượng). **Hãng** = chữ đầu tên hàng; máy `iPhone` là hãng Apple. Máy khách mang tới đổi không phải máy bán |

### Tiệm bánh
| Luật | Mặc định |
|---|---|
| Hết hạn hôm nay, ngày mai | tồn tính cuối ngày D **trước** giờ huỷ. **Hôm nay** = lô hạn đúng D; **hôm nay hoặc ngày mai** = lô hạn D hoặc D + 1. **Tiền vốn** theo **giá nhập của chính lô đó** quy về đơn vị cơ bản, không theo giá vốn bình quân |
| Size bánh | tên bánh chỉ khác cách ghi size (cùng một số đo) là **cùng một** bánh |
| Hàng huỷ, tỉ lệ huỷ | hàng huỷ trong tháng theo **ngày huỷ**; **tỉ lệ huỷ** của hàng nhập trong tháng theo **ngày nhập của lô**, so phần huỷ với số nhập của chính các lô đó, theo đơn vị cơ bản. **Tiền vốn** hàng huỷ theo giá nhập của chính lô quy về đơn vị cơ bản |
| Đơn đặt trước (sổ đặt bánh) | đơn có **Ngày giao sau Ngày đặt**; đơn lấy ngay tại tiệm không phải đơn đặt trước. Số ngày đặt trước tính theo ngày lịch từ Ngày đặt đến Ngày giao |
| Đơn đặt trước giao trong tháng | theo **Ngày giao**, không theo Ngày đặt |

### Shop online
| Luật | Mặc định |
|---|---|
| Doanh thu | gồm đơn trên sàn và đơn ngoài sàn |
| Kênh sàn | phí sàn, tiền về, voucher tính theo **ngày sàn trả tiền**, không theo ngày đặt; phí sàn, voucher trả **số dương** (sổ sàn ghi số âm). Đơn sàn ghi *Thanh toán khi nhận hàng* là đơn **COD**. **Thực nhận**: tiền hàng sau khi trừ voucher shop và phí sàn |
| Sản phẩm, mặt hàng | một **SKU** (một mẫu, một màu, một size), tên gồm mẫu, màu, size; chỉ khác dấu câu thì coi là một (`Áo thun - Đen - M` = `Áo thun (Đen, M)`). Câu hỏi theo **mẫu** thì xem dòng Mẫu, màu, size |
| Đối soát tiền sàn | **đơn đặt trong kỳ** theo ngày đặt; **đơn sàn trả trong kỳ** theo ngày thanh toán. **Đơn chờ sàn trả** tại ngày D: đơn sàn đặt đến hết D, không huỷ, chưa có ngày thanh toán đến hết D. Tiền theo **thực nhận**; **tiền hàng** của một mẫu theo tổng giá bán sản phẩm, chưa trừ mã giảm giá của shop |
| Mẫu, màu, size | **mẫu** là Tên sản phẩm ở đơn sàn, là phần trước ` - <màu> - <size>` ở Tên hàng của sổ ngoài sàn; số lượng, doanh thu của một mẫu, màu, size tính cả đơn trên sàn lẫn đơn ngoài sàn. Tỉ lệ của một màu, một size trong một mẫu tính theo **số lượng** |

### Tiệm hoa
| Luật | Mặc định |
|---|---|
| Cành, bó | hoa lẻ tính theo cành. Dòng mua hoặc bán theo bó thì đổi ra cành theo cột Số cành / bó ở sheet Quy cách. Mẫu cắm sẵn (bó hoa, giỏ, lẵng, hộp) không có trong Quy cách, tính theo đơn vị của nó: `bó` của bó hoa cắm sẵn là 1 bó |
| Giá nhập (giá vốn) một cành | giá **mua vào**, không phải giá bán; bình quân theo số **cành** mua như §5. Số cành mua gồm cả cành héo phải bỏ |
| Đơn đặt trước | đơn đặt trước ghi ở cả sổ bán và sổ đơn đặt: doanh thu và số đơn tính theo sổ bán, không cộng thêm. Đơn chưa giao vẫn tính doanh thu theo ngày đặt |
| Phí ship | cộng cột Ship của các đơn đặt trong kỳ (theo ngày), bỏ đơn huỷ dù sổ vẫn ghi Ship |
| Đơn theo kênh | đếm **đơn**, không đếm dòng; bỏ đơn huỷ. Phần trăm đơn của một kênh chia cho số đơn cả tháng (mọi kênh) |
| Đơn đặt trước chưa giao tại ngày D | đơn có ngày đặt đến hết D, và **Ngày giao** trống hoặc **sau** D (giao đúng ngày D là đã giao). Xét theo Ngày giao, không theo cột Đã giao: cột này ghi tình trạng lúc gửi sổ, nên đơn giao sau D vẫn có `x`. **Tiền cọc đang giữ** = cộng Cọc của các đơn đó |
| Doanh thu đơn đặt trước theo ngày giao, theo cọc | doanh thu lấy ở sổ bán; đơn ở sổ đơn đặt là các dòng cùng **STT sổ bán** trong sheet tháng của **Ngày đặt**. Hỏi đơn giao trong tháng thì theo **Ngày giao**; số ngày giao sau tính theo ngày lịch từ Ngày đặt đến Ngày giao. Đơn **có cọc** là đơn có ghi Cọc; Cọc không phải doanh thu |
| Hoa lẻ bán nguyên bó | dòng sổ bán của hoa có trong sheet Quy cách mà ĐVT là bó; mẫu cắm sẵn (bó hoa, giỏ, hộp, lẵng) không phải hoa lẻ dù ĐVT ghi bó |

### Sổ chi tiêu
| Luật | Mặc định |
|---|---|
| Dữ liệu của ai | chỉ tính dữ liệu của chủ sổ (tên ghi ở đầu README, nếu có) và gia đình chủ sổ |
| File chồng kỳ | hai file của **cùng một tài khoản** có khoảng ngày chồng nhau: giao dịch ở phần chồng là một, tính một lần |
| Tiêu, chi | tổng khoản **ra** có ngày giao dịch trong kỳ, **loại chuyển nội bộ** (tiền đi giữa hai tài khoản, ví của chính chủ). Chuyển cho người thân **là chi**. Giao dịch **thất bại** (không thành công) không phải khoản chi |
| Nhóm chi | hỏi theo **nhóm** thì lấy cả nhóm chi đó; không gộp nhóm gần nghĩa. Hỏi **một khoản** (tiền điện, học phí…) thì chỉ lấy các dòng có **nội dung là khoản đó**, không lấy cả nhóm chứa nó. Ví dụ nhóm `học phí` gồm khoản `Học phí` và `Học thêm`: hỏi nhóm học phí thì lấy cả hai, hỏi khoản học phí thì chỉ lấy `Học phí` |
| Thu | lương, thưởng, tiền người khác chuyển đến; tiền từ tài khoản của chủ không phải thu |
| Để dành, thu trừ chi | tổng thu trừ tổng chi của tháng (thu, chi như trên) |
| Tháng nào cao nhất | chỉ xét khoản cố định hằng tháng (tiền điện, nước, internet…) |

### Trường học
| Luật | Mặc định |
|---|---|
| ĐTB môn học kỳ | trung bình có hệ số: mỗi đầu điểm TX hệ số 1, GK hệ số 2, CK hệ số 3. Làm tròn nửa lên 1 chữ số thập phân. Ô TX trống thì không tính; thiếu GK hoặc CK thì em đó không có ĐTB môn đó |
| Vắng, nghỉ, nghỉ học | ô P (có phép) hoặc K (không phép) là vắng; không nói rõ có phép hay không phép thì tính cả hai; ô trống là không có buổi học. **Lớp vắng nhiều nhất** theo tổng buổi vắng, không chia sĩ số. **Lượt vắng**: mỗi buổi vắng của mỗi học sinh tính một lượt |
| Sĩ số lớp ngày D | số em **đang ở lớp** ngày D, không theo điểm danh |
| Chuyển lớp đúng ngày D | em chuyển đến đúng ngày D có ở lớp ngày D; em chuyển đi đúng ngày D không còn ở lớp ngày D |
| Học sinh chuyển đến | em chuyển đến có điểm cả năm (chép từ trường cũ) và được tính vào **mọi học kỳ** của lớp, cả học kỳ 1 |
| Học phí | **Chưa đóng đợt k** = đợt k bằng 0; đóng thiếu vẫn tính là đã đóng. Ô đợt ghi `x` là đã đóng đủ phần còn lại của học phí sau đợt kia |
| TB lớp | trung bình cộng ĐTB môn **đã làm tròn** của các em có ĐTB (em thiếu GK hoặc CK không tính); làm tròn nửa lên 2 chữ số thập phân |
| Tỉ lệ đạt | số em có ĐTB (đã làm tròn) từ ngưỡng trở lên chia cho số em **có ĐTB**; em thiếu GK hoặc CK không vào mẫu |
| Còn nợ học phí | em còn nợ = ô `Còn lại` > 0, tính sau khi hiểu ô đợt `x` là đã đóng đủ phần còn lại; đóng thiếu một phần vẫn là còn nợ |
| Khoảng tháng | **từ tháng A đến hết tháng B** gồm cả tháng A và B; **cả năm học** = mọi tháng có điểm danh |
| Tiến bộ | ĐTB học kỳ 2 trừ ĐTB học kỳ 1 của cùng môn, cả hai **đã làm tròn**; giảm ra số âm |
| Hỏi em nào | trả **họ tên đầy đủ** của học sinh |
| ĐTB cả năm | ĐTB cả năm một môn = (ĐTB học kỳ 1 + 2 × ĐTB học kỳ 2) / 3, dùng ĐTB **đã làm tròn** của từng học kỳ; làm tròn nửa lên 1 chữ số thập phân. Thiếu ĐTB một học kỳ thì môn đó không có ĐTB cả năm |
| Xếp loại kết quả học tập | xét ĐTB (đã làm tròn) mọi môn của kỳ: học kỳ dùng ĐTB học kỳ, cả năm dùng ĐTB cả năm. **Tốt**: mọi môn từ 6,5 trở lên, ít nhất 6 môn từ 8,0 trở lên. **Khá**: mọi môn từ 5,0 trở lên, ít nhất 6 môn từ 6,5 trở lên. **Đạt**: mọi môn từ 3,5 trở lên, ít nhất 6 môn từ 5,0 trở lên. Còn lại là **Chưa đạt**. Xét từ Tốt xuống, lấy mức đầu tiên đạt. Em thiếu ĐTB một môn ở kỳ đó thì không xếp loại, không đếm |
| Khối | gồm mọi lớp có cùng số khối đứng trước chữ cái tên lớp (7A1, 7A2 thuộc khối 7; 10A1 thuộc khối 10, không thuộc khối 1) |
| Vắng và điểm | "em vắng nhiều nhất", "các em vắng từ N buổi" xét **cả năm học** trong lớp; điểm so kèm là **ĐTB cả năm**; trung bình của nhóm làm tròn như TB lớp; em không có ĐTB cả năm môn đó không tính |

### Chấm công
| Luật | Mặc định |
|---|---|
| Đi trễ | vào **sau** giờ vào của ca cộng phút ân hạn; vào đúng mốc đó không trễ. Mỗi ngày trễ tính **một lần**; ngày nghỉ (P, K) và ngày không có ca không phải lần trễ |
| Giờ tăng ca (OT) của quý | tổng giờ OT của **3 tháng** trong quý |
| Quỹ lương | tổng **Tổng thu nhập** (lương gộp, trước khấu trừ) của cả công ty, hoặc của bộ phận câu hỏi nêu |
| Ngày công thực | **Ngày công chuẩn** không tính ngày K; ngày P vẫn tính công |
| Làm ca | làm ca X một ngày = ngày có lịch ca X **và** chấm công ngày đó có giờ vào; ngày có lịch mà nghỉ (P, K) hoặc ô trống không tính |
| Ngày nghỉ theo đơn | chỉ tính đơn **đã duyệt**; ngày nghỉ là ngày nhân viên **có ca** trong khoảng Từ ngày – Đến ngày của đơn; hỏi theo kỳ chỉ tính phần trong kỳ; một ngày thuộc hai đơn tính một lần |

### Nhà trọ
| Luật | Mặc định |
|---|---|
| Tiền điện, tiền nước | dùng đơn giá của **đúng tháng đó** (giá có thể đổi giữa kỳ) |
| Tổng phải thu, nợ | **Tiền phát sinh / hoá đơn tháng** không gồm nợ cũ. **Phòng chưa đóng đủ** = phòng có người thuê, đã thu ít hơn tổng phải thu **gồm nợ cũ**; hoá đơn tháng cuối mà ngày thu chưa tới cũng là chưa đóng. **Còn nợ** của phòng tại một ngày tính cả hoá đơn chưa tới hạn đóng |
| Hạn đóng, đóng sau hạn | hạn đóng là ngày ghi ở đầu sổ, **thuộc tháng sau** tháng của hoá đơn (hoá đơn tháng 12/2025, hạn ngày 5: hạn 05/01/2026). **Đóng sau hạn** = có thu tiền và ngày thu sau ngày hạn; đóng đúng ngày hạn không trễ; phòng chưa đóng đồng nào không tính là đóng sau hạn |
| Lấp đầy, tiền cọc | tỉ lệ lấp đầy tính trên mọi phòng, **kể cả phòng trống**. Lấp đầy của **một tháng**: phòng có người thuê ở trong tháng đó, kể cả chỉ ở một phần tháng (vào ở hoặc trả phòng giữa tháng). **Tiền cọc đang giữ** tại ngày D = cộng cọc của các lượt thuê đã vào ở đến hết D và chưa trả phòng; trả phòng đúng ngày D là đã trả, không còn giữ cọc |
| Thay đồng hồ điện giữa tháng | số điện của tháng gồm phần chạy trên **đồng hồ cũ** tới lúc chốt và phần chạy trên **đồng hồ mới**; đồng hồ mới chạy từ 0. Tháng sau tính tiếp trên đồng hồ mới |
| Đóng trước | **Nợ cũ âm** là tiền khách đã đóng trước, **không phải nợ** và không bù vào nợ của phòng khác. Tháng mà tiền đóng trước còn nhiều hơn tiền của tháng thì phòng đó **không phải thu** tháng đó (không ghi số âm; phần dư chuyển sang tháng sau, **không trừ vào tiền phải thu của phòng khác** khi cộng cả nhà), không phải phòng chưa đóng đủ. Tiền đã thu tính cả tiền khách đóng trước |
| Trả phòng trừ cọc | tháng trả phòng ghi `trừ cọc`: phần trừ vào cọc **không phải tiền đã thu** và **không phải nợ**, nhưng **vẫn thuộc tiền phải thu** của tháng; phòng đó đã đóng đủ |

## 7. Không trả lời được
Câu **không trả lời được** khi dữ liệu phát hành không đủ để trả lời. Đáp án chỉ lấy từ dữ liệu phát hành, không lấy từ hiểu biết bên ngoài. Nộp `{"type": "unanswerable", "reason": "…"}`.
- Thông tin file không ghi thì không suy ra từ cột khác, trừ khi rulebook ghi cách lấy.
- Không có dữ liệu khác với bằng 0: kỳ nằm **hoàn toàn** ngoài khoảng ngày có dữ liệu của shop, hoặc shop không ghi loại thông tin câu hỏi cần, thì không trả lời được, không phải 0.
- Kỳ chỉ có một phần nằm trong khoảng ngày có dữ liệu thì tính trên phần có dữ liệu.

Trường `reason` không bắt buộc và không chấm tự động. Nếu có, `reason` phải là chuỗi; dòng có `reason` không phải chuỗi không đọc được và tính như bỏ trống.

## 8. Cách ghi trong file
| Cách ghi | Hiểu là |
|---|---|
| Tên gọi, nhãn (trong file và trong câu hỏi) | các tên cùng chỉ một thứ là cùng một thứ (mặt hàng, kênh bán, hình thức thanh toán, trạng thái…). File có mã thì theo mã |
| Ô để trống ở các dòng sau của cùng một nhóm dòng (cùng đơn, cùng ngày, cùng người) | giống ô đó ở dòng đầu nhóm: khách, ghi chú, trạng thái của đơn áp cho mọi dòng của đơn. Không phải thiếu dữ liệu, không có nghĩa là khách lẻ hay đơn hoàn thành |
| Sổ không có cột trạng thái | trạng thái đơn ghi ở cột Ghi chú. Ghi chú không nhắc trạng thái là đơn hoàn thành |
| Trạng thái đơn | mỗi đơn có đúng một trong bốn trạng thái: **hoàn thành**, **huỷ**, **trả hàng**, **đang giao** |
| Dòng tổng (tổng ngày, tổng tháng, cộng tiền…) | không phải dữ liệu: không phải một lần bán, một lần ghi |
| Hai dòng của **cùng một đơn** giống nhau ở mọi ô | lỗi xuất file, tính một lần. Hai dòng giống nhau của hai đơn khác nhau là hai lần bán, tính cả hai |
| Bảng không ghi theo đơn | mỗi dòng là một lần ghi; hai dòng giống nhau trong cùng file vẫn tính cả hai |
| Ngày không ghi năm (vd 5/8) | năm của sheet chứa dòng đó |

## 9. Đáp án và chấm điểm
Mỗi dòng `submission.jsonl`: `{"id": "...", "type": "...", "answer": ...}`. Đúng **+1**, sai **−1**, bỏ trống (`{"type": "abstain"}` hoặc không có dòng) **0**.

**Mỗi type có một format duy nhất; sai format là sai.** Đáp án chỉ ghi **giá trị**: số không kèm chữ đơn vị hay ký hiệu %; tên lấy nguyên từ dữ liệu, không kèm tên cột hay nhãn nhóm. Ngày, `true` / `false` và bảng ghi theo bảng dưới. Câu hỏi nhiều số thì ghi list theo đúng thứ tự câu hỏi nêu.

| type | Format | Đúng | Sai |
|---|---|---|---|
| number | JSON number, không đơn vị, không dấu phân cách nghìn. Tiền là số nguyên VND | `4820000`, `18.6` | `"4,82 triệu"`, `"4.820.000"`, `"4820K"`, `"4820000"` |
| percent | JSON number là **số phần trăm**: 12,4 % ghi `12.4`, không kèm ký hiệu % | `12.4` | `"12,4%"`, `0.124` |
| date | `"YYYY-MM-DD"`; câu hỏi theo tháng: `"YYYY-MM"` | `"2026-08-15"`, `"2025-09"` | `"15/08/2026"`, `"tháng 9/2025"` |
| boolean | `true` / `false` | `true` | `"có"`, `1` |
| string | tên như trong dữ liệu, đủ dấu tiếng Việt | `"Sting dâu 330ml"` | `"Sting dầu 330ml"` (sai dấu, file không có cách viết này), `["Sting dâu 330ml"]` |
| list | mảng JSON, có thứ tự; một phần tử vẫn là mảng | `["Cà phê sữa"]`, `[3, 10]` | `"Cà phê sữa, Bạc xỉu"`, `"3 thùng 10 chai"` |
| table | `{"columns": [...], "rows": [[...], ...]}`, ô số là JSON number | `{"columns": ["khach_hang", "so_tien_no"], "rows": [["Chị Lan", 3200000]]}` | ô `"3.200.000đ"` |
| unanswerable | `{"type": "unanswerable", "reason": "..."}` | | |

Đúng format rồi mới so giá trị:
- **Số, phần trăm:** khớp tuyệt đối. Tiền đúng từng đồng, số đếm đúng từng đơn vị, phần trăm đúng 2 chữ số thập phân. Chỉ bỏ qua sai số dấu phẩy động (`53.370000000000005` = `53.37`).
- **Làm tròn:** tiền ra số lẻ làm tròn về đồng. Trung bình của một khoản tiền (giá bình quân, tiền bình quân một phiếu, một phòng…) cũng là tiền, làm tròn về đồng như giá trị trung bình một đơn (§3). Phần trăm và số trung bình khác làm tròn 2 chữ số thập phân, trừ khi một luật khác trong rulebook ghi khác.
- **Chuỗi:** không phân biệt hoa thường, khoảng trắng, dấu câu. Nhận **mọi cách viết** tên có trong file của shop, hoặc **mã** (mã hàng, mã khách…). Tên khách chép kèm số điện thoại như trong file (vd `Võ Ngọc Tuyết 0882781202`) cũng được nhận. Ngoài các cách viết đó, dấu tiếng Việt phải đúng.
- **Danh sách:** đúng cả tập và thứ tự. Top k xếp theo tiêu chí câu hỏi, giảm dần. Câu "liệt kê": có số đo thì số đo giảm dần, cùng số đo thì theo **mã** tăng dần (mã nhân viên, mã hàng); liệt kê hàng theo hạn dùng thì hạn sớm nhất của mặt hàng trước, cùng hạn thì theo mã; còn lại (chỉ lọc theo điều kiện, không có số đo) theo mã tăng dần.
- **Bằng nhau:** hai đối tượng bằng nhau ở tiêu chí câu hỏi thì xếp theo mã tăng dần (không có mã thì theo tên). Câu hỏi một đối tượng lấy đối tượng đứng đầu theo thứ tự đó.
- **Bảng:** mỗi dòng một đối tượng; cột **đầu** là tên đối tượng (khách, thợ, mặt hàng…), các cột **sau** là số đo theo **đúng thứ tự câu hỏi nêu** (vd bảng nợ theo khách: tên khách, rồi số tiền còn nợ). Cột so theo tên; tên không khớp thì so theo vị trí, nên ghi đúng thứ tự cột. Thứ tự các dòng không ảnh hưởng kết quả chấm.

Bài nộp được chấm đúng theo mục này.

## 10. Từ ngữ
Nghĩa của thuật ngữ, viết tắt và đơn vị gặp trong câu hỏi và trong file dữ liệu. Từ đã có luật ở §1–§9 thì xem luật đó, không ghi lại ở đây.

### Thời gian
| Từ | Nghĩa |
|---|---|
| Tháng Chạp, tháng Giêng | tháng 12 và tháng 1 **âm lịch**; tra `calendar.csv` cùng thư mục với `rulebook.md` |

### Bán hàng
| Từ | Nghĩa |
|---|---|
| Đơn, hoá đơn, bill | một lần bán, có mã đơn; gồm một hoặc nhiều dòng hàng |
| Dòng hàng | một mặt hàng trong đơn: số lượng, đơn vị, đơn giá, thành tiền |
| Mặt hàng, sản phẩm, hàng, món | thứ được bán |
| Đơn trả hàng, hoàn hàng | khách trả lại hàng |
| Bùng đơn, bom hàng, khách bom | khách đặt rồi không lấy hàng, đơn bị huỷ. **Đơn bị bom** đếm theo §1 (chỉ kênh mạng xã hội); đơn kênh khác (tại shop, sàn) ghi các cụm này là đơn huỷ, không phải đơn bị bom |
| `k.lẻ`, `vãng lai`, `khách vãng lai` (ô khách) | khách lẻ |
| Hình thức thanh toán | tiền mặt, chuyển khoản, ví điện tử, ghi nợ, COD, sàn |
| Kênh bán | nơi khách đặt mua: tại quầy, qua điện thoại, qua Zalo OA, sàn |
| COD | giao hàng, người nhận trả tiền khi nhận hàng |
| Sàn, kênh sàn | sàn thương mại điện tử; người mua trả tiền cho sàn, sàn trả lại shop |

### Kho, nhập hàng
| Từ | Nghĩa |
|---|---|
| Sổ kho, thẻ kho | sổ ghi lịch sử nhập, bán, trả của từng mặt hàng |
| Phiếu nhập | một lần nhập hàng từ nhà cung cấp |
| Nhà cung cấp (NCC) | nơi shop nhập hàng |
| Giá nhập | giá mua vào một đơn vị, ghi trên phiếu nhập hoặc lô |
| Lô, số lô | một đợt nhập của một mặt hàng, có hạn dùng riêng |
| Hạn dùng | ngày cuối lô còn dùng, còn bán được |
| Bảng giá, lịch sử giá | giá bán theo ngày áp dụng; dùng để biết lần tăng giá |

### Công nợ
| Từ | Nghĩa |
|---|---|
| Ghi nợ, bán chịu, mua chịu | bán trước, khách trả sau |
| Trả nhiều đợt | một đơn được trả qua nhiều lần |
| Hạn thanh toán | ngày khách phải trả xong theo thoả thuận |
| Đợt giao | một lần giao hàng của đơn giao nhiều lần |

### Đơn vị
Mỗi mặt hàng có một **đơn vị cơ bản** (đơn vị nhỏ nhất shop đếm) và có thể có các **đơn vị lớn**. Mục này chỉ giải nghĩa chữ. **Hệ số quy đổi khác nhau theo shop và theo mặt hàng, luôn đọc trong dữ liệu của shop:**
- hệ số đọc ở bảng quy đổi của shop (sheet danh mục, bảng đơn vị sản phẩm) và ở README của shop; shop không có bảng quy đổi thì README ghi hệ số từng mặt hàng (ví dụ `1 lốc = 6 lon`);
- đơn vị không có dòng quy đổi nào là đơn vị cơ bản, hệ số 1.

#### Đơn vị cơ bản thường gặp
lon, chai, gói, hộp, cái, cục, quả, bó, kg, lọ, tuýp, ống, viên, vỉ, miếng, ly, phần, tô, đĩa, nồi, con, bịch, bộ, set, can, bình, bao, cây, cuộn, tấm, m, m2, m3.

#### Đơn vị lớn
| Đơn vị | Nghĩa | Số đơn vị lẻ (chỉ để hình dung, luôn đọc hệ số trong data) |
|---|---|---|
| thùng | thùng các-tông chứa nhiều đơn vị lẻ | 4–50 lon, chai, gói, hộp… tuỳ mặt hàng |
| lốc | bó nhỏ vài đơn vị bọc chung | 4–20 |
| két | két nhựa đựng chai | ví dụ 20 chai |
| cây (thuốc lá, băng keo) | cây gồm nhiều gói, nhiều cuộn | ví dụ 10 gói, 10 cuộn |
| hộp (thuốc, hàng tiêu dùng) | hộp chứa nhiều viên, vỉ, gói, ống | 4–180 |
| vỉ | vỉ thuốc, vỉ trứng | 4–25 viên; vỉ trứng 10 quả |
| lọ, chai, tuýp (thuốc) | lọ, chai, tuýp đựng viên | 10–500 viên |
| bao | bao gạo, xi măng | theo số kg; `bao 25kg` = 25 kg |
| tấn (xi măng) | 1.000 kg, tính theo bao | 20 bao 50 kg |
| thiên (gạch, ngói) | 1.000 viên | 1.000 |
| xe (cát, đá) | một chuyến xe chở | `xe 4m3` = 4 m³ |
| cuộn (dây, lưới) | cuộn theo mét hoặc m² | `cuộn 10m` = 10 m |

Đơn vị có số trong tên (`bao 25kg`, `hộp 30`, `cuộn 10m`, `xe 4m3`) cho biết luôn hệ số.

### Theo ngành

#### Nhà thuốc
| Từ | Nghĩa |
|---|---|
| Hoạt chất | chất có tác dụng chữa bệnh trong thuốc; một thuốc có thể có nhiều hoạt chất |

#### Tiệm bánh
| Từ | Nghĩa |
|---|---|
| Huỷ lô | 23:00 ngày hết hạn, tiệm huỷ phần bánh còn lại của lô |

#### Shop online
| Từ | Nghĩa |
|---|---|
| Tiền về | khoản sàn trả cho shop sau khi đơn giao xong |
| Phí sàn | gồm ba loại: phí cố định, phí dịch vụ, phí xử lý giao dịch |
| Voucher shop, voucher sàn | mã giảm giá do shop chịu, do sàn chịu |
| SKU, phân loại hàng | một mẫu cụ thể theo màu, size |

#### Tiệm hoa
| Từ | Nghĩa |
|---|---|
| Nhập chợ, sổ nhập hoa | sổ ghi các lần mua hoa |
| Hoa héo, bỏ héo | cành phải bỏ vì héo, ghi ở dòng mua |
| Hao hụt | phần cành bỏ so với cành mua |
| STT (sổ bán) | số thứ tự đơn trong sheet tháng |
| Đơn đặt trước, sổ đơn đặt | đơn khách đặt trước qua Zalo, điện thoại để giao sau |
| Cọc | tiền khách trả trước khi giao |
| Ship | phí giao hàng của đơn đặt |

#### Sổ chi tiêu
| Từ | Nghĩa |
|---|---|
| Khoản chi, khoản thu | tiền ra, tiền vào |
| Sao kê | danh sách giao dịch ngân hàng; cột Nợ là tiền ra, Có là tiền vào |
| Ví điện tử | ví thanh toán trên điện thoại |
| Nhóm chi, danh mục | loại chi: ăn uống, đi chợ, nhà cửa, … |
| Khoản cố định hằng tháng | khoản mỗi tháng một lần: tiền điện, nước, internet, điện thoại, học phí |

#### Trường học
| Từ | Nghĩa |
|---|---|
| TX | điểm kiểm tra thường xuyên (tối đa 4 đầu điểm) |
| GK, CK | điểm giữa kỳ, cuối kỳ |
| ĐTB | điểm trung bình môn học kỳ |
| HK1, HK2 | học kỳ 1, học kỳ 2 |
| P, K, x (điểm danh) | vắng có phép, vắng không phép, có mặt |
| Đợt học phí | mỗi học kỳ đóng 2 đợt |

#### Chấm công, lương
| Từ | Nghĩa |
|---|---|
| Ca, lịch ca | khung giờ làm; lịch ca ghi ai làm ca nào ngày nào |
| Phút ân hạn | số phút được vào muộn mà chưa tính là đi trễ |
| P, K (chấm công) | nghỉ có phép, nghỉ không phép |
| OT, tăng ca | giờ làm thêm |
| Lương CB | lương cơ bản |
| Ngày công chuẩn | số ngày phải làm trong tháng |
| BH NV đóng, thuế TNCN | bảo hiểm phần nhân viên đóng, thuế thu nhập cá nhân |
| Tạm ứng | tiền nhận trước, trừ vào lương |
| Thực lĩnh | tiền thực nhận sau khấu trừ |

#### Nhà trọ
| Từ | Nghĩa |
|---|---|
| Chỉ số điện, chỉ số nước (cũ, mới) | số đọc trên đồng hồ điện (kWh), nước (khối) đầu và cuối tháng |
| Dòng giá | dòng ở đầu sổ hoặc đầu sheet tháng, ghi đơn giá điện, nước của tháng đó |
| Tiền phòng, rác + wifi, gửi xe | các khoản thu hằng tháng của một phòng |
| Hoá đơn tháng M, đợt thu tháng M | tiền phòng và điện nước của tháng M, thu trong tháng M + 1 |
| Nợ cũ | phần chưa thu của các tháng trước, cộng sang tháng sau |
| Tiền cọc | tiền người thuê đặt khi vào ở, trả lại khi trả phòng hoặc trừ vào tiền tháng cuối |
| ĐH, thay ĐH, ĐH cũ chốt | đồng hồ điện; thay đồng hồ điện; số đọc cuối cùng trên đồng hồ cũ lúc thay |
| Trả phòng | người thuê dọn đi; ghi ở Ghi chú `Đã trả phòng dd/mm/yyyy` |
| Lấp đầy | tỉ lệ phòng có người thuê |
