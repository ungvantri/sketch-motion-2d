# KT05: Làm mượt và xử lý mất điểm mốc

| Nội dung | Ghi nhận |
| --- | --- |
| Ca kiểm tra | KT05, kiểm thử tự động bằng `tools/run_experiments.py`, ngày 2026-12-20 |
| Dữ liệu đầu vào | Chuỗi điểm mốc mô phỏng (không phải webcam thật) |
| Môi trường | Python 3.12.10, NumPy 2.5.4, OpenCV 5.0.0; CPU: Intel64 Family 6 Model 151 Stepping 2, GenuineIntel; 12 luồng; hệ điều hành Windows |
| Cách tái hiện | `python -m tools.experiments.benchmark` |
| Kết quả mong đợi | Tay không nhảy về góc ảnh; chọn alpha cân bằng giữa rung và trễ. |
| Kết luận | Đạt về mặt thuật toán. Chưa đủ dữ liệu về độ rung và độ trễ trên webcam thật, cần đo thêm. |

## Kết quả quan sát

**(a) Làm mượt hàm mũ** (mô phỏng): điểm đứng yên với nhiễu Gaussian độ lệch chuẩn 0,01 (bằng 6,4 px trên ảnh rộng 640 px), 600 khung; sau đó điểm nhảy 0,1 (64 px) và đo số khung để đạt 90% bước nhảy.

| alpha | Độ rung (px) | Độ trễ (khung) | Độ trễ (ms ở 30 FPS) |
| --- | --- | --- | --- |
| 0.2 | 2.05 | 11 | 367 |
| 0.35 | 3.01 | 6 | 200 |
| 0.5 | 3.77 | 4 | 133 |
| 0.8 | 5.26 | 2 | 67 |
| 1.0 | 6.18 | 1 | 33 |

**(b) Mất cổ tay**: độ lệch hướng cẳng tay so với hướng thật ngay khi mất dữ liệu.

| Cách xử lý | Độ lệch hướng cẳng tay (độ) |
| --- | --- |
| Gán (0, 0) khi mất dữ liệu | 84.0 |
| Bỏ xương (đi theo xương cha) | 66.0 |
| Giữ góc cũ tối đa 10 khung (thiết kế hiện tại) | 0.0 |

> Dữ liệu là nhân vật mẫu vẽ bằng code và nhiễu mô phỏng, chưa phải hình vẽ tay hay webcam thật.
