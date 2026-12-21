# KT04: Biến dạng ảnh con quanh điểm neo

| Nội dung | Ghi nhận |
| --- | --- |
| Ca kiểm tra | KT04, kiểm thử tự động bằng `tools/run_experiments.py`, ngày 2026-12-19 |
| Dữ liệu đầu vào | Ảnh con tổng hợp 70x20 có chấm đánh dấu cổ tay; ảnh nhân vật mẫu cho phần (b) |
| Môi trường | Python 3.12.3, NumPy 2.5.4, OpenCV 5.0.0; CPU: Intel(R) Xeon(R) Processor @ 2.10GHz; 1 luồng; hệ điều hành Linux |
| Cách tái hiện | `python -m tools.experiments.benchmark` |
| Kết quả mong đợi | Cổ tay đến đúng vị trí FK (sai số dưới 1 px); chất lượng ảnh không giảm theo số lần xoay. |
| Kết luận | Đạt cho (a) (sai số lớn nhất 0.30 px, dưới 1 px). Ở (b), xoay liên tiếp làm độ sắc nét giảm từ 1202 xuống 12 (còn 1.0%), nên thiết kế luôn biến dạng từ ảnh gốc là cần thiết. |

## Kết quả quan sát

**(a) Vị trí cổ tay**: xoay ảnh con quanh điểm neo ở 25 góc từ -180° đến 180° (bước 15°), tìm chấm đỏ trong ảnh kết quả rồi so với công thức FK. Sai số lớn nhất **0.30 px**, trung bình 0.14 px.

**(b) Xoay liên tiếp và xoay từ ảnh gốc**: xoay tổng cộng 37° bằng 37 lần xoay 1° liên tiếp so với một lần xoay 37° từ ảnh gốc.

| Ảnh | Độ sắc nét (phương sai Laplacian) |
| --- | --- |
| Ảnh gốc | 1893 |
| Xoay 1 lần từ ảnh gốc | 1202 |
| Xoay 37 lần liên tiếp | 12 |

Hai kết quả khác nhau trung bình 5.24 mức xám/pixel.

![Xoay liên tiếp](../../2026-12-20/arm_rotation/xoay_lien_tiep.png)

> Dữ liệu là nhân vật mẫu vẽ bằng code và nhiễu mô phỏng, chưa phải hình vẽ tay hay webcam thật.
