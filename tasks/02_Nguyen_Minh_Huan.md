# Nguyễn Minh Huân – Theo dõi chuyển động và biến dạng ảnh

**Nhóm 6 · MSSV 24110220 · CN04 và phần ánh xạ, biến dạng ảnh của CN05**

[Tổng quan](../README.md) · [Chuyển động](../src/motion/) · [Biến dạng ảnh](../src/rendering/)

Huân phụ trách chuyển tư thế người dùng thành các ảnh bộ phận đã xoay, dịch chuyển và nội suy. Phần xử lý ảnh cần tự cài đặt và giải thích gồm biến đổi affine quanh điểm neo, ánh xạ ngược và nội suy màu cùng kênh alpha.

## 1. Biến đổi hình học và nội suy ảnh

- [x] Từ kích thước khung hình và tọa độ chuẩn hóa, tính hướng từng đoạn xương. Kiểm tra quy ước trái, phải và xử lý góc đi qua mốc ±180°.
- [x] Ánh xạ góc lên cây xương, giới hạn biên độ và dùng động học thuận (FK) từ gốc hông. Giữ chiều dài xương của hình vẽ.
- [x] Lập ma trận affine cho từng ảnh con. Đưa điểm neo về gốc, xoay theo độ lệch góc, co giãn nhẹ khi cần rồi dịch đến khớp đích.
- [x] Ánh xạ ngược từ điểm ảnh đích về ảnh con gốc để nội suy màu và alpha. Giữ vùng ngoài ảnh trong suốt và dùng cùng phép biến đổi cho các mặt nạ tương tác.

## 2. Webcam, video và động tác có sẵn

- [x] [Nhận tư thế từ tệp video](../src/motion/video.py), đồng bộ ảnh với xương, giữ chiều video, ánh xạ bật nhảy và dùng chung bộ lọc với webcam. [Kết quả trên clip mẫu, tệp hỏng và các tốc độ khung hình](../docs/experiments/2026-12-22/video_motion/ket_qua.md).

- [x] Cho chọn [12 động tác](../src/stage/motion_picker.py), chỉnh tốc độ và phát lần lượt. [Kiểm tra](../tests/motion/test_presets.py) độ dài xương và chỗ nối giữa các bài.

- [x] Đọc webcam bằng OpenCV, lấy điểm mốc của một người bằng mô hình có sẵn. Kiểm tra độ tin cậy, làm mượt theo thời gian và phân biệt mất một khớp với mất dấu cả người.
- [x] Cho phép phát lại động tác mẫu qua cùng bước ánh xạ. Chuẩn bị chuỗi dang tay, gập khuỷu và dịch sang bên để cả nhóm thử trước khi ghép webcam.

## 3. Bàn giao và tích hợp

- [x] Bắt đầu với một ảnh cẳng tay mẫu theo [Hình 3.3](../docs/report/Report_SketchMotion.docx). Nhận bộ 10 ảnh con, mặt nạ và cây xương từ [Trí](03_Ung_Van_Tri.md) để chạy toàn thân.
- [x] Dùng kích thước hiển thị của [Vinh](01_Nguyen_Quang_Vinh.md). Gửi Trí các lớp RGBA đã biến đổi, mặt nạ tương ứng, tọa độ khớp, trạng thái hợp lệ và thời điểm của cùng khung hình.

## 4. Kiểm tra và minh chứng

- [x] Đặt khuỷu tại `(160, 100)` và xoay cẳng tay dài 40 điểm ảnh lên trên 90°. Cổ tay phải đi từ `(200, 100)` đến `(160, 60)`. Tọa độ trên ảnh sau biến đổi phải khớp với kết quả FK.
- [x] Xoay tay đi rồi trở lại tư thế gốc nhiều lần. Kiểm tra điểm neo không trượt và họa tiết không nhòe dần do lấy mẫu từ khung hình trước.
- [ ] Kiểm tra bằng webcam thật. Giơ từng tay rồi che một cổ tay. Kiểm tra đúng bên, tay không nhảy về góc ảnh và Trí nhận được trạng thái thiếu dữ liệu để tránh tính điểm giả.
- [x] Lưu ảnh con trước và sau khi xoay, vị trí điểm neo và chuỗi tọa độ trước và sau làm mượt. Viết phần thực nghiệm về biến dạng và nội suy ảnh.

Đối chiếu [mục 3.2.3 đến 3.2.5](../docs/report/Report_SketchMotion.docx) và [Bảng 3.3](../docs/report/Report_SketchMotion.docx).


## Đối chiếu mã và minh chứng

Các dấu tích phản ánh chức năng đã cài đặt và kiểm tra bằng chương trình. [Ánh xạ](../src/motion/pose_mapping.py) lấy 12 mốc để điều khiển hai tay, hai chân, thân và hông. [Nguồn mẫu](../src/motion/presets.py) dùng chung bước tính tư thế và dựng hình trên sân khấu. [KT04](../tests/rendering/test_affine.py) đối chiếu khuỷu và cổ tay. [KT05](../tests/motion/test_missing_wrist.py) và [kiểm thử webcam](../tests/stage/test_webcam_preview.py) dùng dữ liệu mô phỏng.

[Xem ảnh con, điểm neo và tọa độ trước, sau lọc](../docs/experiments/2026-12-22/motion_details/ket_qua.md). Các lớp biến đổi trong OpenCV dùng BGRA. Góc, tay hợp lệ và lớp ảnh được xử lý trong cùng lần gọi `StageSession.step()`, với `frame_no` làm số thứ tự. MediaPipe nhận mốc thời gian tăng dần theo mili giây. Chưa xác nhận độ trễ, tình trạng che tay hoặc chất lượng nhận diện bằng camera vật lý.

## Đối chiếu ngày 22/12/2026

- [x] Kiểm tra góc và tốc độ của động tác JSON, chạy 13 lựa chọn phát trên tám ảnh, kiểm tra giày khi co gối và giới hạn di chuyển ngang. [Kết quả kiểm tra](../docs/experiments/2026-12-22/app_review/ket_qua.md).

- [x] Tách đọc ảnh và nhận dạng khỏi giao diện, lấy mẫu mới nhất, bỏ qua kết quả quá 200 ms và tăng độ bám khi chuyển động nhanh. [Thử camera giả lập](../tests/motion/test_realtime.py) và [đo lại thời gian dựng hình](../docs/experiments/2026-12-22/realtime_rigging/ket_qua.md). Phần webcam vật lý vẫn chờ kiểm tra.

[PoseDetector](../src/motion/webcam_tracking.py) chạy độc lập với thiết bị. [Phép kiểm tra](../docs/report/Report_SketchMotion.docx) dùng một ảnh người công khai của Google và bộ tọa độ đi kèm. Nhận đủ 12 mốc điều khiển, độ lệch trung bình 5,34 px trên ảnh 1.000 × 667. [Kiểm thử](../tests/stage/test_webcam_preview.py) kiểm tra điểm có độ hiện diện thấp, mất hông và tệp trọng số lỗi. Giữ mục webcam vật lý chưa đánh dấu theo lịch thử riêng của nhóm.

[Kiểm tra tích hợp ngày 23/12/2026](../docs/experiments/2026-12-23/kiem_tra_tich_hop/ket_qua.md). Clip mẫu cho 225 bước sân khấu từ 180 khung nguồn. Cả 225 bước có đủ 12 mốc điều khiển. Kiểm tra webcam vật lý vẫn để riêng.

- [x] 24/12/2026. Chừa chỗ cho mũi giày khi duỗi chân và bàn tay khi bật nhảy. [Kiểm tra biên sân khấu](../tests/stage/test_session.py) và 1.080 khung của ba cầu thủ.
- [x] 24/12/2026. [Giữ tư thế gốc khi vào Xem thử](../src/motion/mouse.py), kéo riêng từng cổ tay và giữ hướng gập khuỷu. [Kiểm tra động tác kéo tay](../tests/stage/test_session.py) và [thử kéo qua đường giữa](../tests/stage/test_navigation.py).

- [x] 24/12/2026. Nhận khớp lại trên ảnh màu khi mất dấu ở mặt nạ, đánh dấu xương đi qua nền và đối chiếu sai số trên ảnh có nhãn. [Đối chiếu trên COCO](../tests/README.md#ảnh-chụp-toàn-thân).
