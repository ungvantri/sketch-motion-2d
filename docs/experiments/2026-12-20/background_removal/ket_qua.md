# KT01: Tách nền và giữ vùng áo trắng

| Nội dung | Ghi nhận |
| --- | --- |
| Ca kiểm tra | KT01, kiểm thử tự động bằng `tools/run_experiments.py`, ngày 2026-12-20 |
| Dữ liệu đầu vào | Nhân vật mẫu 400x500, áo trắng trên giấy trắng, 4 bộ dữ liệu x 5 ảnh |
| Môi trường | Python 3.12.10, NumPy 2.5.4, OpenCV 5.0.0; CPU: Intel64 Family 6 Model 151 Stepping 2, GenuineIntel; 12 luồng; hệ điều hành Windows |
| Cách tái hiện | `python -m tools.experiments.benchmark` |
| Kết quả mong đợi | Áo trắng còn nguyên, nền và khe giữa hai chân trong suốt. |
| Kết luận | Đạt với M3 ở cả 4 bộ dữ liệu: IoU từ 0.968 và áo trắng còn nguyên. M2 (không tiền xử lý) ngang M3 khi bóng nhẹ nhưng hỏng khi bóng rất mạnh (IoU 0.299). M3 kém M2 0.031 IoU ở bút chì nhạt với bóng vừa. M1 mất toàn bộ áo trắng trên ảnh sạch (IoU 0.773) và hỏng khi có bóng đổ (IoU thấp nhất 0.194). Vì vậy tiền xử lý nên là tùy chọn (bật bằng `--photo`), dùng khi ảnh chụp có bóng nặng. |

## Kết quả quan sát

| Bộ dữ liệu | Phương pháp | IoU trung bình | Áo trắng còn nguyên | Nền và khe chân đúng |
| --- | --- | --- | --- | --- |
| Ảnh sạch, mực đậm | M1. Ngưỡng màu đơn giản (khác màu giấy là nhân vật) | 0.773 | 0.0% | 5/5 |
| Ảnh sạch, mực đậm | M2. Otsu + đổ nước, ảnh thô | 0.999 | 100.0% | 5/5 |
| Ảnh sạch, mực đậm | M3. Chia nền sáng + trung vị bảo vệ nét + Otsu + đổ nước | 0.999 | 100.0% | 5/5 |
| Ảnh chụp có bóng đổ + nhiễu, mực đậm | M1. Ngưỡng màu đơn giản (khác màu giấy là nhân vật) | 0.210 | 100.0% | 0/5 |
| Ảnh chụp có bóng đổ + nhiễu, mực đậm | M2. Otsu + đổ nước, ảnh thô | 0.999 | 100.0% | 5/5 |
| Ảnh chụp có bóng đổ + nhiễu, mực đậm | M3. Chia nền sáng + trung vị bảo vệ nét + Otsu + đổ nước | 0.999 | 100.0% | 5/5 |
| Ảnh chụp có bóng đổ + nhiễu, bút chì nhạt | M1. Ngưỡng màu đơn giản (khác màu giấy là nhân vật) | 0.210 | 100.0% | 0/5 |
| Ảnh chụp có bóng đổ + nhiễu, bút chì nhạt | M2. Otsu + đổ nước, ảnh thô | 0.999 | 100.0% | 5/5 |
| Ảnh chụp có bóng đổ + nhiễu, bút chì nhạt | M3. Chia nền sáng + trung vị bảo vệ nét + Otsu + đổ nước | 0.968 | 100.0% | 5/5 |
| Bóng đổ rất mạnh (tối còn 40%) + nhiễu, bút chì nhạt | M1. Ngưỡng màu đơn giản (khác màu giấy là nhân vật) | 0.194 | 100.0% | 0/5 |
| Bóng đổ rất mạnh (tối còn 40%) + nhiễu, bút chì nhạt | M2. Otsu + đổ nước, ảnh thô | 0.299 | 100.0% | 0/5 |
| Bóng đổ rất mạnh (tối còn 40%) + nhiễu, bút chì nhạt | M3. Chia nền sáng + trung vị bảo vệ nét + Otsu + đổ nước | 0.968 | 100.0% | 5/5 |

IoU: tỷ lệ giao trên hợp giữa mặt nạ và đáp án (1,0 là trùng khớp). Mỗi ô là trung bình 5 ảnh với nhiễu khác nhau.

![So sánh](so_sanh_tach_nen.png)

> Dữ liệu là nhân vật mẫu vẽ bằng code và nhiễu mô phỏng, chưa phải hình vẽ tay hay webcam thật.
