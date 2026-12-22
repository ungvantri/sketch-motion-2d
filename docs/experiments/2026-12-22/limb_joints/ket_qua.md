# Giữ bàn tay và nối khớp khi gập

Ngày 22/12/2026 · KT03, KT06 · Phần dựng xương và ghép của Ung Văn Trí, phần biến đổi của Nguyễn Minh Huân. Kiểm tra tự động trên Windows 11, Python 3.12.10, OpenCV 5.1.0, NumPy 2.5.4. Bản làm việc `refactor/character-motion-stage` sau lần cập nhật tách chủ thể.

## Tái hiện bằng mẫu của dự án

![Mochi trên ảnh đã gộp lớp trước và sau khi giơ hai tay](gang_tay.png)

Bên trái là ảnh đầu vào. Hai ống tay áo vẫn dính với thân ở gần khuỷu. Bên phải là kết quả gập hai tay sau khi sửa. Cả hai găng đi cùng cẳng tay.

1. Trong [ca găng tay](../../../../tests/rigging/test_clothing.py), ghép Mochi từ các lớp vẽ sẵn lên nền trắng 400 × 500 px. Theo thứ tự trái và phải của ảnh, dùng góc cánh tay 120° và 60°, góc cẳng tay 115° và 65°.
2. Tách lại ảnh phẳng, đặt hai cổ tay ở (111, 310) và (289, 310) để mô phỏng mốc cao hơn vị trí vẽ. Đặt góc cẳng tay thành −108° và −72°. Kiểm tra hai điểm (100, 345), (300, 345) trên lớp tay và lớp đùi trước khi xoay. Đếm vùng liên thông sau khi xoay ở ngưỡng alpha ≥ 128.
3. Ở bản thử giới hạn bàn tay theo chiều dài cẳng tay, bốn mảnh diện tích 35, 65, 204 và 166 px tách khỏi nhân vật. Sau khi dùng khoảng vai đến cổ tay để giới hạn độ dài găng, chỉ còn một vùng nhân vật liên thông. Hai điểm mẫu có alpha 255 trên cẳng tay và 0 trên đùi.

Chạy từ thư mục gốc để thử lại mà không cần webcam.

```powershell
.\.venv\Scripts\python.exe -m pytest tests/rigging/test_limb_joints.py tests/rigging/test_clothing.py tests/rigging/test_joint_update.py tests/rendering/test_rest_pose.py -q
```

## Thuật toán và tham số dùng thử

- [Ước lượng khớp](../../../../src/rigging/image_pose.py) chỉ căn lại khuỷu và gối từ RTMPose khi cả ba mốc tin cậy, đoạn ngắn hơn dài ít nhất 12 px và cosin góc giữa hai hướng xương ≥ 0,75. Với L là chiều dài đoạn ngắn hơn, đo ở năm vị trí trong khoảng ±0,1L. Mỗi tia dài khoảng 0,4L. Nếu thấy hai mép rõ, bề rộng ≤ 0,6L và khoảng biến thiên độ lệch ≤ max(2 px, 0,08L), dịch ngang theo trung vị khi biên độ từ 1 px đến 0,12L.
- [Phân vùng](../../../../src/rigging/part_masks.py) thử tối đa 11 hàng từ 40% đoạn vai → khuỷu tới 45% đoạn khuỷu → cổ tay. Tìm vùng 8 liên thông chứa cổ tay và chạm hàng đang xét. Nếu bề ngang vượt 1,3 lần khoảng dọc vai đến cổ tay hoặc vùng dài quá 0,75 lần khoảng đó dưới cổ tay, tiếp tục dò. Khi chưa xác định được tay tách khỏi thân, giữ cách phân theo đường màu và khoảng cách tới xương.
- [Cắt lớp](../../../../src/rigging/body_parts.py) dùng khoảng cách Euclid tới nền với mặt nạ 5 × 5. Bán kính phần chồng là giá trị nhỏ nhất giữa nửa độ dày cấu hình cộng 3 px, 0,4L và khoảng cách tới nền cộng 0,5 px. Giảm alpha ở 2 px phía trong mép đĩa. Chỉ chép điểm có alpha nguồn 255. Đệm ở thân phía sau cổ, vai và hông. Mọi phép đo trên ảnh gốc được thực hiện khi tạo lớp, trước vòng phát.

Cơ sở bài giảng gồm Chương 1 trang 13–15 về kênh ảnh, Chương 4 trang 31–35 về biên và liên thông, Chương 5 trang 56–57 về phân hoạch, Chương 6 trang 7–8 về tọa độ và phép xoay. Xem [bảng đối chiếu bài giảng và báo cáo](../../../report/Report.md#bai-giang). Các tỷ lệ trên được chọn thử trong dự án.

## Đối chiếu trên sân khấu

| Dữ liệu | Cách đối chiếu | Kết quả |
| --- | --- | --- |
| [Tám ảnh làm việc](../../../../tools/experiments/pose_models.py) gồm ba mẫu vẽ, Mochi PNG và bốn tư thế | Tự tìm khớp, cắt lớp và ghép ở tọa độ gốc trên nền đen. So alpha ghép với alpha RGBA, so BGR với màu nhân alpha. | Đủ 10 lớp mỗi ảnh. Không lệch alpha. Sai số màu tối đa dưới 0,46 mức trên thang 255. |
| [Hình tay mảnh, đầu ngón thấp hơn cổ tay 37 px](../../../../tests/rigging/test_limb_joints.py) | Gập 45°, 90°, 135°, 150° trong 2D và 2.5D ở −34°, +34°. Kiểm tra vùng liền và ô 5 × 5 px quanh cổ, hông giữa, hai khuỷu và hai gối. | 12 tư thế đều có một vùng liên thông và mọi pixel trong ô có alpha ≥ 128. |
| Ảnh người trên sân bóng, phần ảnh lấy từ màn hình 320 × 570 px, đặt vào khung 400 × 500 px | Tách bằng U²-NetP, gọi RTMPose-M, đưa vào `StageSession`. Bản đầu có ba mảnh rời trên hai lớp đùi ở ngưỡng alpha > 120. | Số mảnh ngoài vùng chính ở hai đùi giảm từ 3 xuống 0. Khi giơ hai tay, các ngón theo cẳng tay và mép sườn không còn kéo thành dải dưới nách. |
| Cùng ảnh trên, khung 800 × 600 px | Mỗi chế độ thử 12 lựa chọn trong `PRESETS`, mỗi lựa chọn 45 mẫu tại t = k/15 giây, k từ 0 đến 44. Góc camera tự động tại k/6 giây. Đo trên alpha nhân vật sau chiếu, trước khi vẽ trò chơi. | 540 khung 2D và 540 khung 2.5D. Không có pixel alpha < 128 trong ô 5 × 5 px quanh cổ, hai vai, hai khuỷu, ba mốc hông và hai gối. Không có mảnh rời ở ngưỡng 128. Không chạm mép khung. |
| Cùng ảnh, chế độ 2.5D tự chơi | Chạy 300 khung mỗi trò. | Đập chuột 249 điểm. Né 4 vật cản, 0 va chạm. |
| Bản Windows sau giải nén | Chạy `--preset knees --auto 60` trên ảnh sân bóng. So 15 khớp và PNG khung 0, 15, 30, 45 với mã nguồn. Đọc lại MP4. | Khớp trùng trong sai số tính toán. Bốn ảnh trùng từng pixel. Đọc đủ 60 khung 800 × 600 px ở 30 hình/giây. |

Bộ kiểm thử đạt 241 ca có trọng số. Bản sao không kèm trọng số đạt 237 ca, bỏ qua 4 ca cần mô hình. Ruff không báo lỗi.

Ảnh sân bóng và video minh họa chỉ lưu trên máy. Chưa thử webcam vật lý. Độ phủ tại khớp không đo được độ tự nhiên của nếp vải hoặc phần cơ thể bị che. Khi găng tay che má hoặc tay áp hẳn vào hông trên ảnh phẳng, lúc giơ tay vẫn có thể lộ mép cắt.
