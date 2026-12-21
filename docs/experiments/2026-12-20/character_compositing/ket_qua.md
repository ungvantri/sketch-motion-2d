# KT03 và KT06: Ghép lại tư thế gốc và gập khuỷu

| Nội dung | Ghi nhận |
| --- | --- |
| Ca kiểm tra | KT03 và KT06, kiểm thử tự động bằng `tools/run_experiments.py`, ngày 2026-12-20 |
| Dữ liệu đầu vào | Nhân vật mẫu, 10 ảnh con, gập cẳng tay phải lên 90° |
| Môi trường | Python 3.12.10, NumPy 2.5.4, OpenCV 5.0.0; CPU: Intel64 Family 6 Model 151 Stepping 2, GenuineIntel; 12 luồng; hệ điều hành Windows |
| Cách tái hiện | `python -m tools.experiments.benchmark` |
| Kết quả mong đợi | Tư thế gốc khớp ảnh toàn thân; gập khuỷu không để hở nền ở khớp. |
| Kết luận | Không đo được pixel hở nền tại khuỷu ở cả bốn giá trị overlap (chỉ đo ở góc gập 90°, một khớp). Ở tư thế gốc, sai khác lớn nhất là 0.001 mức xám. Điểm ảnh ngoài vùng phủ được gán cho đoạn xương gần nhất. Khi gập, IoU cao nhất ở overlap 3 (0.920). Với tham số thử nghiệm overlap = 3, IoU đạt 0.920. |

## Kết quả quan sát

Thay đổi tham số `overlap` (số pixel vùng cắt kéo dài qua khớp) và quan sát tư thế gốc cùng tư thế gập khuỷu 90°. IoU dùng riêng alpha > 128 của hai lớp tay từ x = 240 px. Cách đo trước đây dùng cả vùng nhân vật nên lẫn mép quần.

| overlap (px) | Sai khác tư thế gốc (mức xám/pixel) | Pixel hở nền tại khuỷu (bán kính 8 px) | IoU của tay với hình đáp án |
| --- | --- | --- | --- |
| 0 | 0.0008 | 0 | 0.902 |
| 3 | 0.0009 | 0 | 0.920 |
| 6 | 0.0011 | 0 | 0.915 |
| 10 | 0.0009 | 0 | 0.870 |

![Khuỷu gập 90 độ](khuyu_gap_90_do.png)

> Dữ liệu là nhân vật mẫu vẽ bằng code và nhiễu mô phỏng, chưa phải hình vẽ tay hay webcam thật.
