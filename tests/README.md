# Các ca kiểm tra SketchMotion

Các ca dưới đây lấy từ [Bảng 3.3](../docs/report/Report.md#bang-33). Chạy `python -m pytest tests -q` để kiểm tra toàn bộ. Các ca PyGame dùng trình điều khiển SDL giả lập. Kiểm thử thiếu mô hình chỉ xác minh thông báo lỗi, chưa đo khả năng đọc webcam thật.

[Kiểm thử giao diện](integration/test_studio.py) bao gồm nhập ảnh từ các nút trên bìa, đổi kích thước, kiểm tra tọa độ chuột trên sân khấu, quay lại bản vẽ, đặt lại khớp, tạm dừng và đổi phông. [Kiểm thử nhận xương](integration/test_pose_model.py) kiểm tra quy ước tọa độ, điểm chưa chắc chắn, thiếu trọng số và dữ liệu xuất. Ca chạy ONNX thật tự bỏ qua khi thiếu tệp. Chạy `python -m tools.download_models` để có đủ trọng số.

[Kiểm thử webcam](integration/test_webcam_preview.py) dùng bộ đọc giả lập để đối chiếu ảnh lật gương với vị trí xương, tỷ lệ khung hình, điểm bị che, mất tín hiệu và chuyển nguồn.

Phần Vinh có thêm [kiểm thử tiền xử lý](unit/test_preprocessing.py), [kiểm thử tích hợp KT01, KT02, KT08](integration/test_vinh.py) và [ảnh minh chứng](../docs/experiments/2026-12-20_KT01_KT02_KT08_nguyen-quang-vinh/ket_qua.md). Dùng `python -m tools.run_vinh_experiments` để đo lại.

- [unit/](unit/) dành cho một phép xử lý hoặc một quy tắc trò chơi với dữ liệu mẫu.
- [integration/](integration/) dành cho các ca có dữ liệu đi qua nhiều mô-đun.
- Dùng [dữ liệu mẫu](../assets/samples/) để tái hiện cùng điều kiện khi chạy lại.

| Mã | Thao tác | Kết quả mong đợi | Người kiểm tra |
| --- | --- | --- | --- |
| [KT01](unit/test_foreground.py) | Đặt nhân vật áo trắng lên nền tối | Áo còn nguyên, nền hiện qua khe giữa hai chân | Vinh |
| [KT02](integration/test_mask_editing.py) | Tô lại đầu ngón tay trên ảnh thu nhỏ rồi di chuyển tay | Nét vẽ khớp con trỏ và còn trên ảnh con sau khi di chuyển | Vinh, Trí |
| [KT03](integration/test_rest_pose.py) | Ghép 10 ảnh con ở tư thế ban đầu | Đường viền, màu và họa tiết khớp ảnh toàn thân | Trí, Vinh |
| [KT04](unit/test_warping.py) | Giữ khuỷu tại `(160, 100)`, xoay cẳng tay dài 40 điểm ảnh từ hướng phải lên trên | Cổ tay từ `(200, 100)` đến `(160, 60)`, điểm neo đứng yên | Huân |
| [KT05](integration/test_missing_wrist.py) | Giữ yên người rồi che một cổ tay | Tay không nhảy về góc ảnh, trò chơi không ghi nhận chạm giả | Huân, Trí |
| [KT06](integration/test_joint_update.py) | Chỉnh khuỷu rồi phát lại động tác gập tay | Cẳng tay xoay quanh điểm neo mới, không hở nền ở khớp | Trí, Huân |
| [KT07](unit/test_whack_a_mole.py) | Chạm một mục tiêu rồi giữ tay tại đó | Điểm chỉ tăng một lần cho lần chạm đó | Trí |
| [KT08](unit/test_obstacle_course.py) | Dịch nhân vật sang bên để né vật cản | Vùng va chạm đi cùng nhân vật và kết quả khớp với hình hiển thị | Vinh |

Khi cần tìm lỗi, kiểm tra tư thế gốc trước, sau đó phát động tác mẫu rồi mới dùng webcam. Ghi kết quả từng lần chạy theo [mẫu thực nghiệm](../docs/experiments/README.md).
