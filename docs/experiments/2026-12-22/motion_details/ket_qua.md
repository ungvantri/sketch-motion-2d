# KT03–KT06: Mặt nạ, khớp và chuyển động

| Nội dung | Ghi nhận |
| --- | --- |
| Ca kiểm tra | KT03–KT06, kiểm thử tự động bằng `tools/experiments/benchmark.py`, ngày 2026-12-22 |
| Dữ liệu đầu vào | Nhân vật áo trắng 400 × 500 px và 8 mẫu cổ tay mô phỏng. |
| Môi trường | Python 3.12.10, NumPy 2.5.4, OpenCV 5.1.0; CPU: Intel64 Family 6 Model 151 Stepping 2, GenuineIntel; 12 luồng; hệ điều hành Windows |
| Cách tái hiện | `python -m tools.experiments.benchmark` |
| Kết quả mong đợi | Có đủ 10 lớp, giữ khuỷu khi xoay và đánh dấu cổ tay bị mất. |
| Kết luận | Đã thu đủ lớp và tọa độ. Hai ảnh khớp dùng cùng vùng cắt, lần lượt đặt feather bằng 0 và 2. |

## Kết quả quan sát

Khuỷu ở (292, 186) px. Cổ tay từ (355, 186) tới (292, 123) px sau khi xoay −90°. Xem [tọa độ và chuỗi làm mượt](toa_do.json). Mẫu số 5 mất dấu, mẫu số 6 bắt đầu lại.

![Mười mặt nạ cùng hệ tọa độ](mat_na.png)

![Cẳng tay trước và sau xoay](gap_tay.png)

![Khớp phóng đại trước và sau làm mềm](bien_khuyu.png)

> Dữ liệu là nhân vật mẫu vẽ bằng code và nhiễu mô phỏng, chưa phải hình vẽ tay hay webcam thật.
