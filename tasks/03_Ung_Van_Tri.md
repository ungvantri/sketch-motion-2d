# Ung Văn Trí – Phân vùng bộ phận, ghép ảnh và trò chơi đập chuột

**Nhóm 6 · MSSV 24110361 · CN03, phần tổng hợp ảnh của CN05 và CN07**

[Tổng quan](../README.md) · [Dựng xương](../src/rigging/) · [Ghép ảnh](../src/rendering/) · [Trò chơi](../src/games/)

Trí phụ trách tách nhân vật thành các bộ phận và ghép lại sau khi Huân biến đổi từng ảnh. Phần xử lý ảnh cần tự cài đặt và giải thích gồm phân vùng bộ phận, xử lý vùng chồng lấp, làm mềm biên khớp và hòa trộn alpha.

## 1. Phân vùng bộ phận và tổng hợp ảnh

- [x] Dựa trên hình học mặt nạ để gợi ý khớp. Cho người dùng kéo thả để chỉnh và quy ước trái, phải theo cơ thể nhân vật.
- [x] Tạo mặt nạ và cắt 10 ảnh con RGBA gồm đầu, thân, hai cánh tay trên, hai cẳng tay, hai đùi và hai cẳng chân. Kiểm tra độ phủ tại vai, khuỷu, hông và gối.
- [x] Dựng cây xương gốc hông. Lưu quan hệ cha con, tọa độ vùng cắt, điểm neo cục bộ, hướng và chiều dài xương. Cập nhật các bộ phận liên quan sau khi sửa khớp hoặc mặt nạ.
- [x] Nhận các lớp đã biến đổi, ghép đúng thứ tự che khuất, làm mềm biên tại vùng nối và hòa trộn alpha lên nền ảo. Giữ lại vùng nhân vật trước khi ghép nền để xét va chạm.

## 2. Trò chơi đập chuột

- [x] Bổ sung [thời hạn mục tiêu, chuỗi điểm và chuột vàng](../src/games/whack_a_mole.py). [Kiểm tra](../tests/games/test_rounds.py) cộng thưởng, mất chuỗi và dừng khi hết 45 giây mô phỏng.

- [x] Xác định vùng bàn tay từ ảnh cẳng tay và mặt nạ sau biến đổi. Đối chiếu với mục tiêu trong cùng khung hình, kể cả khi đầu ngón tay nhô ra khỏi cổ tay.
- [x] Phân biệt lần chạm mới với giữ tay tại chỗ. Bỏ qua tay thiếu dữ liệu, cập nhật mục tiêu, điểm và trạng thái lượt chơi theo luật nhóm thống nhất.

## 3. Bàn giao và tích hợp

- [x] Nhận ảnh RGBA và mặt nạ toàn thân từ [Vinh](01_Nguyen_Quang_Vinh.md). Gửi [Huân](02_Nguyen_Minh_Huan.md) một cẳng tay mẫu trước, sau đó gửi đủ 10 ảnh con, mặt nạ tương tác và cây xương.
- [x] Nhận lại các lớp ảnh, mặt nạ, tọa độ khớp và trạng thái hợp lệ từ Huân. Chuyển cho Vinh khung hình đã ghép, vùng nhân vật theo tọa độ màn hình và kết quả trò đập chuột cùng thời điểm.

## 4. Kiểm tra và minh chứng

- [x] Ghép lại tư thế ban đầu và so với ảnh toàn thân. Kiểm tra vùng thiếu màu, họa tiết bị lặp và khe hở giữa các bộ phận.
- [x] Chỉnh khuỷu rồi phát lại động tác gập tay. Cẳng tay phải xoay quanh khớp mới, không lộ nền ở vùng nối. Khi tay rời ngực, họa tiết áo phải hiện lại.
- [x] Chạm rồi giữ tay trên mục tiêu. Kiểm tra điểm chỉ tăng một lần cho lần chạm đó và không tăng khi cổ tay bị che.
- [x] Lưu ảnh các mặt nạ bộ phận, ảnh phóng to vùng khớp trước và sau làm mềm biên cùng kết quả ghép. Viết phần thực nghiệm về phân vùng và tổng hợp ảnh.

Đối chiếu [Bảng 3.1](../docs/report/Report_SketchMotion.docx), [Bảng 3.2](../docs/report/Report_SketchMotion.docx) và [Bảng 3.3](../docs/report/Report_SketchMotion.docx).


## Đối chiếu mã và minh chứng

Các dấu tích phản ánh phần đã cài đặt và kiểm tra trên dữ liệu mẫu. [Mười mặt nạ và ảnh khớp trước, sau làm mềm](../docs/experiments/2026-12-22/motion_details/ket_qua.md) dùng mẫu áo trắng. [Kiểm thử điểm neo](../tests/rigging/test_joint_update.py) và [ghép ảnh](../tests/rendering/test_rest_pose.py) kiểm tra hai trạng thái của cây xương. [Bộ ghép](../src/rendering/compositor.py) đưa vùng alpha của từng cẳng tay sau khi xoay cho [trò đập chuột](../src/games/whack_a_mole.py). [KT07](../tests/games/test_whack_a_mole.py) bao gồm trường hợp mất nét ở đầu ngón và hai tay chạm đồng thời.

Các lớp ở bước OpenCV dùng BGRA, ảnh bàn giao từ khâu chuẩn bị dùng RGBA. Hai bên `_l` và `_r` trong mã theo bên ảnh. Giao diện chuyển sang tên bên cơ thể khi hiển thị. Với ảnh phẳng, vùng áo vốn bị che chưa thể phục hồi đầy đủ như mẫu Mochi có sẵn nhiều lớp.

## Đối chiếu ngày 22/12/2026

- [x] Giữ đầu ngón khi tay buông dưới hông, căn giữa khuỷu và gối theo viền chi, thu vùng chồng theo bề dày thật. [Kiểm thử gập tay, nâng gối](../tests/rigging/test_limb_joints.py) và [kết quả đối chiếu](../docs/experiments/2026-12-22/limb_joints/ket_qua.md).

- [x] Kiểm tra hộp bao alpha, điểm và kỷ lục sau khi chơi lại, đóng danh sách động tác và xử lý lỗi ghi MP4 khi rời sân khấu. [Kết quả kiểm tra](../docs/experiments/2026-12-22/app_review/ket_qua.md).

- [x] Bám đường viền ở vai và gấu áo, giới hạn vùng chồng ở khuỷu và gối, đệm mặt khuất của thân. [Kiểm tra màu áo, nét vẽ và alpha](../tests/rigging/test_clothing.py) và [so sánh trước, sau khi xoay](../docs/experiments/2026-12-22/realtime_rigging/ket_qua.md).

Đã [đo tám tình huống](../docs/report/Report_SketchMotion.docx), giữ nhánh mặt nạ ở mẫu áo trắng và sửa cách tìm vùng cổ trên hình đầu to. [Kiểm thử](../tests/rigging/test_image_pose.py) kiểm tra riêng khớp gối bị nhầm sang tay áo, chiều dài hai đoạn tay mất cân đối và tư thế hạ tay. Xem [ảnh gợi ý và điểm tham chiếu](../docs/experiments/2026-12-22/pose_models/khop.png).

[Kiểm tra tích hợp ngày 23/12/2026](../docs/experiments/2026-12-23/kiem_tra_tich_hop/ket_qua.md). Tám ảnh thử đều tạo được 15 khớp và 10 phần. Sai số trung bình trên năm tư thế Mochi là 11,02 px. Điểm cần chú ý nhất là cổ tay gập, lệch 30,16 px.

- [x] 24/12/2026. Tách vai, nách và gấu áo kể cả khi áo và quần cùng màu. [Kiểm tra phân vùng](../tests/rigging/test_clothing.py) và [sửa, lưu, mở lại đường cắt](../tests/stage/test_navigation.py).

- [x] 24/12/2026. Giữ phần liền theo trục xương, bám khe nách và hiệu chỉnh điểm tiếp xúc trong phép xoay. [Đối chiếu trên COCO](../tests/README.md#ảnh-chụp-toàn-thân).

- [x] 24/12/2026. Đo bề rộng tay áo, ưu tiên khe nách thật và [biến dạng vải quanh vai](../src/rendering/shoulder.py) khi giơ tay. [Kiểm tra đường viền ở sáu kiểu tay áo](../tests/rigging/test_shoulders.py) và độ phủ vai quanh tâm khớp.

- [x] 24/12/2026. Tách tay buông sát áo, giữ ngón tay trước hông và bù phần vải bị che. [Kiểm thử nâng tay](../tests/rigging/test_arm_parsing.py) và [đối chiếu trên ảnh ATR](../tests/README.md#tay-buông-sát-thân).

- [x] 25/12/2026. Tách vải ở vùng hông, giữ liên kết cổ tay và bù vải khi nâng tay. [Kiểm thử các lớp tay](../tests/rigging/test_arm_parsing.py). [Đối chiếu 300 ảnh ATR](../tests/README.md#kiểm-tra-lại-300-ảnh).
