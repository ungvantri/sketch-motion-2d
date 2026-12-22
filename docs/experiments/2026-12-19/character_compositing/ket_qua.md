# KT03 và KT06: Ghép lại tư thế gốc và gập khuỷu

| Nội dung | Ghi nhận |
| --- | --- |
| Ca kiểm tra | KT03 và KT06, kiểm thử tự động bằng `tools/run_experiments.py`, ngày 2026-12-19 |
| Dữ liệu đầu vào | Nhân vật mẫu, 10 ảnh con, gập cẳng tay phải lên 90° |
| Môi trường | Python 3.12.3, NumPy 2.5.4, OpenCV 5.0.0; CPU: Intel(R) Xeon(R) Processor @ 2.10GHz; 1 luồng; hệ điều hành Linux |
| Cách tái hiện | `python -m tools.experiments.benchmark` |
| Kết quả mong đợi | Tư thế gốc khớp ảnh toàn thân; gập khuỷu không để hở nền ở khớp. |
| Kết luận | Không đo được pixel hở nền tại khuỷu ở cả bốn giá trị overlap (chỉ đo ở góc gập 90°, một khớp). Sai khác ở tư thế gốc giảm khi overlap tăng (5.21 ở overlap 0 so với 0.0009 ở overlap 10) vì biên cắt mờ của hai ảnh con chồng lên nhau tạo vệt mờ khi overlap nhỏ. Ngược lại, hình dạng tay sau khi gập khớp đáp án nhất ở overlap 3 (IoU 0.875) vì overlap lớn để lại đoạn thừa phía sau khuỷu. Chọn overlap = 3 là thỏa hiệp: sai khác tư thế gốc 1.77 mức xám (dưới ngưỡng 3 của test). |

## Kết quả quan sát

Thay đổi tham số `overlap` (số pixel vùng cắt kéo dài qua khớp) và quan sát tư thế gốc cùng tư thế gập khuỷu 90°.

| overlap (px) | Sai khác tư thế gốc (mức xám/pixel) | Pixel hở nền tại khuỷu (vùng 17x17) | IoU của tay với hình đáp án |
| --- | --- | --- | --- |
| 0 | 5.21 | 0 | 0.815 |
| 3 | 1.77 | 0 | 0.875 |
| 6 | 0.29 | 0 | 0.773 |
| 10 | 0.00 | 0 | 0.730 |

![Khuỷu gập 90 độ](khuyu_gap_90_do.png)

> Dữ liệu là nhân vật mẫu vẽ bằng code và nhiễu mô phỏng, chưa phải hình vẽ tay hay webcam thật.
