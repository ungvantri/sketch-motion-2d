# Các ca kiểm tra SketchMotion

[Điều khiển bằng video](motion/test_video.py) kiểm tra chiều ảnh, thời gian, phát lại, mất dấu và clip mẫu. [Kiểm thử sân khấu](stage/test_recording.py) thử mở, hủy, thả tệp và xuất một lượt. Giữ [test-app](../test-app/README.md) cạnh `tests` nếu sao chép bộ kiểm thử sang máy khác.

[KT03 và KT06](rigging/test_limb_joints.py) kiểm tra tâm khớp, độ rộng mép chồng, đầu ngón và các góc gập 45–150° ở hai chế độ hiển thị. [Ca găng tay](rigging/test_clothing.py) dùng Mochi đã gộp lớp. [Kết quả và ảnh minh họa](../docs/experiments/2026-12-22/limb_joints/ket_qua.md).

[Đợt kiểm tra toàn ứng dụng](../docs/experiments/2026-12-22/app_review/ket_qua.md) ghi các bước tái hiện lỗi cọ, mép sân khấu, danh sách động tác, video và kết quả chơi trọn lượt.

[Phông nền riêng](rendering/test_backgrounds.py) kiểm tra cắt giữa ảnh dọc và ngang, kênh alpha và các định dạng ảnh. [Thao tác sân khấu](stage/test_navigation.py) kiểm tra thêm nhiều phông, sửa khớp, hủy chọn và thả tệp lỗi. [Lưu nhân vật](character/test_storage.py) xác nhận mở lại được phông khi mất tệp nguồn và loại dữ liệu nhúng không hợp lệ.

Các ca dưới đây lấy từ [Bảng 3.3](../docs/report/Report.md#bang-33). Chạy `python -m pytest tests -q` để kiểm tra toàn bộ. Các ca PyGame dùng trình điều khiển SDL giả lập. Kiểm thử thiếu mô hình chỉ xác minh thông báo lỗi, chưa đo khả năng đọc webcam thật.

[Kiểm thử giao diện](stage/test_navigation.py) bao gồm nhập ảnh từ các nút trên bìa, đổi kích thước, kiểm tra tọa độ chuột trên sân khấu, quay lại bản vẽ, đặt lại khớp, tạm dừng và đổi phông. [Kiểm thử nhận xương](rigging/test_image_pose.py) kiểm tra quy ước tọa độ, điểm chưa chắc chắn, thiếu trọng số và dữ liệu xuất. Ca chạy ONNX thật tự bỏ qua khi thiếu tệp. Chạy `python -m tools.download_models` để có đủ trọng số.

[Kiểm thử webcam](stage/test_webcam_preview.py) dùng bộ đọc giả lập để đối chiếu ảnh lật gương với vị trí xương, tỷ lệ khung hình, điểm bị che, mất tín hiệu và chuyển nguồn.

[Tách nền](character/test_preparation.py), [sửa mặt nạ](editor/test_mask_editing.py) và [va chạm](games/test_obstacle_collisions.py) có [minh chứng KT01, KT02, KT08](../docs/experiments/2026-12-20/mask_and_collision/ket_qua.md). Chạy `python -m tools.experiments.mask_and_collision` để đo lại.

[Màu nền, áo hở viền](character/test_background_removal.py), [chọn vùng và hoàn tác](editor/test_character_screens.py) và [phối cảnh, góc xoay, điểm va chạm](rendering/test_perspective.py) có [kết quả kiểm tra 2.5D và ảnh đối chiếu](../docs/experiments/2026-12-22/mask_and_depth/ket_qua.md).

[Tách chủ thể](character/test_subject_mask.py) kiểm tra bỏ lề, alpha, thiếu mô hình, khôi phục tệp cũ và kết quả trên phông thật của ứng dụng. [Cách đo và giới hạn](../docs/experiments/2026-12-22/subject_mask/ket_qua.md).

[Lưu và mở nhân vật](character/test_storage.py) kiểm tra bảo toàn dữ liệu ảnh và khớp. [Điều hướng](stage/test_navigation.py) kiểm tra nút Lưu, Ctrl+S, phím L và kéo thả. [Ánh xạ](motion/test_pose_mapping.py) kiểm tra chuyển động của gối, cổ chân và tay. [Vùng tay](games/test_whack_a_mole.py) kiểm tra tiếp xúc bằng alpha sau khi xoay.

Các bài kiểm thử được xếp theo phần cần kiểm tra. Mở [nhân vật](character/), [dựng xương](rigging/), [trình sửa](editor/), [chuyển động](motion/), [dựng hình](rendering/), [trò chơi](games/) hoặc [sân khấu](stage/).

- [test_cli.py](stage/test_cli.py) kiểm tra tham số khởi chạy, nơi xuất kết quả và dấu tiếng Việt khi chuyển đầu ra sang tệp trên Windows.
- [test_session.py](stage/test_session.py) kiểm tra ảnh Mochi, 10 lớp nhân vật và hình của cả hai trò chơi khi chạy từ thư mục khác.
- Dùng [dữ liệu mẫu](../assets/samples/) để tái hiện cùng điều kiện khi chạy lại.

| Mã | Thao tác | Kết quả mong đợi |
| --- | --- | --- |
| [KT01](character/test_background_removal.py) | Đặt nhân vật áo trắng lên nền tối | Áo còn nguyên, nền hiện qua khe giữa hai chân |
| [KT02](editor/test_mask_editing.py) | Tô lại đầu ngón tay trên ảnh thu nhỏ rồi di chuyển tay | Nét vẽ khớp con trỏ và còn trên ảnh con sau khi di chuyển |
| [KT03](rendering/test_rest_pose.py) | Ghép 10 ảnh con ở tư thế ban đầu | Đường viền, màu và họa tiết khớp ảnh toàn thân |
| [KT04](rendering/test_affine.py) | Giữ khuỷu tại `(160, 100)`, xoay cẳng tay dài 40 điểm ảnh từ hướng phải lên trên | Cổ tay từ `(200, 100)` đến `(160, 60)`, điểm neo đứng yên |
| [KT05](motion/test_missing_wrist.py) | Giữ yên người rồi che một cổ tay | Tay không nhảy về góc ảnh, trò chơi không ghi nhận chạm giả |
| [KT06](rigging/test_joint_update.py) | Chỉnh khuỷu rồi phát lại động tác gập tay | Cẳng tay xoay quanh điểm neo mới, không hở nền ở khớp |
| [KT07](games/test_whack_a_mole.py) | Chạm một mục tiêu rồi giữ tay tại đó | Điểm chỉ tăng một lần cho lần chạm đó |
| [KT08](games/test_obstacle_course.py) | Dịch nhân vật sang bên để né vật cản | Vùng va chạm đi cùng nhân vật và kết quả khớp với hình hiển thị |

[Xem phân công kiểm tra](../tasks/README.md).

Khi cần tìm lỗi, kiểm tra tư thế gốc trước, sau đó phát động tác mẫu rồi mới dùng webcam. Ghi kết quả từng lần chạy theo [mẫu thực nghiệm](../docs/experiments/README.md).

## Kiểm tra mô hình không mở webcam

`python main.py --check-models` xác nhận trọng số, khả năng chạy ONNX và MediaPipe. [Ca nhận khớp](rigging/test_image_pose.py) chạy trên ảnh thật của mẫu Mochi và bốn tư thế dựng lại khi có ONNX. [Ca MediaPipe](stage/test_webcam_preview.py) đưa hai khung đen vào bộ nhận diện và xác nhận mã không mở camera. Tệp sai mã băm bị từ chối trước khi truy cập thiết bị.

`python -m tools.experiments.pose_models --reference` đối chiếu trên ảnh người của Google. [Bảng kết quả](../docs/report/Report.md#kiem-tra-mo-hinh) tách riêng vị trí khớp ảnh, khớp xem trước và mốc điều khiển. Các ca liên quan thiết bị trong pytest dùng mô phỏng. Khi thiếu cả hai tệp trọng số, ba ca cần mô hình thật được bỏ qua.

## Đường cắt và phản hồi webcam

Chạy `python -m pytest -q tests/rigging/test_clothing.py tests/motion/test_realtime.py tests/stage/test_webcam_preview.py`. Kiểm tra áo trắng và áo màu, khớp đã chỉnh, PNG bán trong suốt, người dùng vung tay, nhận diện chậm, mất hình và nhả webcam. Các ca webcam dùng nguồn mô phỏng. Xem [ảnh cắt và kết quả đo](../docs/experiments/2026-12-22/realtime_rigging/ket_qua.md).

## Động tác, luật chơi và video

Chạy `python -m pytest -q tests/motion/test_presets.py tests/games/test_rounds.py tests/stage/test_recording.py`. [Động tác](motion/test_presets.py) đối chiếu chiều dài xương và chỗ nối bài. [Trò chơi](games/test_rounds.py) kiểm tra thưởng, mục tiêu hết hạn, báo làn rơi, khiên và kết thúc lượt. [Video](stage/test_recording.py) kiểm tra bằng tệp MP4 thật trong thư mục tạm, kể cả tạm dừng, mở danh sách, quay về trang chủ và từ chối ghi đè.
