# Các ca kiểm tra SketchMotion

Các ca dưới đây lấy từ [Bảng 3.3](../docs/report/Report.md#bang-33). Chọn mã KT để mở tệp Python tương ứng. Hiện mỗi tệp chỉ mô tả kết quả mong đợi, chưa có kiểm thử tự động hoặc kết quả thực nghiệm.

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
