# Tách nền, sửa đầu ngón tay và né vật cản

| Nội dung | Ghi nhận |
| --- | --- |
| Ca kiểm tra | KT01, KT02, KT08, kiểm thử tự động ngày 2026-12-20 |
| Môi trường | Python 3.12.10, NumPy 2.5.4, OpenCV 5.0.0; CPU: Intel64 Family 6 Model 151 Stepping 2, GenuineIntel; 12 luồng; hệ điều hành Windows |
| Tái hiện | Chạy `python -m tools.run_mask_and_collision_checks` từ thư mục gốc. Xem thêm [sửa mặt nạ](../../../../tests/integration/test_mask_editing.py) và [va chạm](../../../../tests/integration/test_obstacle_collisions.py). |
| Dữ liệu | Nhân vật mẫu 400 × 500 px, cảnh 800 × 600 px. Ảnh giấy và thao tác điều khiển đều được mô phỏng. |

## KT01. Áo trắng và khe chân

Áp dụng Chương 1 tr. 13–15, 54, Chương 2 tr. 65–68, 72–76, Chương 4 tr. 24, 33–35 và Chương 5 tr. 40–42, 54, 56–57.
Ảnh `deu` dùng chì 110/255 trên giấy trắng. Ảnh `bong` lấy cùng hình vẽ, độ sáng tăng tuyến tính từ 40% đến 100%, nhiễu Gaussian σ = 8, seed 0. Bản có bóng được chia cho nền Gaussian σ = 25 px rồi lọc trung vị 3 × 3 có bảo vệ nét mảnh. Cả hai dùng Otsu, đóng 3 × 3 với hai lượt giãn và hai lượt co rồi đổ nước từ viền phụ.

Yêu cầu toàn bộ áo giữ màu nguồn và khe chân hiện nền tối BGR (60, 40, 40). IoU đo phần giao chia phần hợp với mặt nạ chuẩn. Cột đầu dùng ảnh trước lọc.

| Ảnh | IoU trước lọc | IoU cuối | Áo đúng màu (px) | Khe đúng nền (px) |
| --- | --- | --- | --- | --- |
| deu | 0.9993 | 0.9993 | 7168/7168 | 700/700 |
| bong | 0.2980 | 0.9681 | 7168/7168 | 700/700 |

[Ảnh nguồn](character_original.png) · [Sau lọc](character_cleaned.png) · [Mặt nạ](character_mask.png) · [RGBA](character_rgba.png) · [Khớp](character_joints.json) · [Đổi tọa độ](character_transform.json)

![Ánh sáng đều](nen_toi_deu.png) ![Có bóng](nen_toi_bong.png)

**Nét mảnh.** Thêm nét 1 × 20 px ở đầu tay. Lọc trung vị thông thường giữ 1/20 px. Bảo vệ chuỗi ít nhất ba điểm tối bị bộ lọc làm sáng hơn 45 mức xám bằng phép mở theo bốn hướng giúp giữ 20/20 px. Ba ảnh lần lượt là ảnh gốc, lọc thường và lọc có bảo vệ nét. Dùng Tab để tìm chỗ mất nét rồi tô lại nếu cần. Màu được lấy từ ảnh nguồn.

![So sánh nét một pixel](net_manh.png)

## KT02. Sửa mặt nạ và gập tay

Áp dụng Chương 6 tr. 7–8 và mục 3.2.5 của báo cáo. Xóa phần cuối ngón tay, thu ảnh còn 50% và đặt lề (20, 10) px. Nhấp (5, 5) phải được bỏ qua. Tô ở (208, 103) với bán kính 2 px phải khôi phục điểm (376, 186). Dựng lại ảnh con rồi xoay −90° quanh khuỷu (292, 186).

Điểm đích (292, 102) có RGB [200, 42, 5], alpha 255 như màu nguồn, vị trí cũ trong suốt. Ba hình lần lượt cho thấy đầu tay bị xóa, được tô lại và sau khi gập.

![Ngón tay trước và sau khi sửa](ngon_tay.png)

## KT08. Va chạm theo vùng đã biến đổi

Áp dụng Chương 6 tr. 7–8 và mục 3.2.6 của báo cáo. Mỗi lượt chạy 48 khung. So sánh đứng yên với giữ phím phải 20 khung, mỗi khung 8 px. Sau khung 20 đặt vật cản 60 × 60 px tại (370, 450), tốc độ 5 px/khung. Dùng vùng alpha > 10/255 của cùng khung. Dự kiến đứng yên bị chạm đúng một lần, dịch phải được một điểm khi vật cản qua đáy.

| Dịch phải (px) | Mép trái hộp bao (px) | Va chạm | Điểm né |
| --- | --- | --- | --- |
| 0 | 350 | 1 | 0 |
| 160 | 510 | 0 | 1 |

![Cùng vật cản, bên trái va chạm, bên phải tránh được](va_cham_va_ne.png)

**Kết luận.** Ba ca đạt trên dữ liệu mẫu. Lọc trung vị có thể làm mất nét rất mảnh. Các ngưỡng và cách cộng điểm đang dùng để thử nghiệm, cần nhóm xác nhận. Chưa đánh giá trên ảnh chụp giấy thật hoặc webcam.
