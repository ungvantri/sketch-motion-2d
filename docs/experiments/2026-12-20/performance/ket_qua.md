# HIỆU NĂNG: Thời gian xử lý từng khâu

| Nội dung | Ghi nhận |
| --- | --- |
| Ca kiểm tra | HIỆU NĂNG, kiểm thử tự động bằng `tools/run_experiments.py`, ngày 2026-12-20 |
| Dữ liệu đầu vào | Nhân vật mẫu, cảnh 800x600 |
| Môi trường | Python 3.12.10, NumPy 2.5.4, OpenCV 5.0.0; CPU: Intel64 Family 6 Model 151 Stepping 2, GenuineIntel; 12 luồng; hệ điều hành Windows |
| Cách tái hiện | `python -m tools.experiments.benchmark` |
| Kết quả mong đợi | Phần xử lý ảnh đủ nhanh để đạt trên 20 khung/giây. |
| Kết luận | Đạt cho phần xử lý ảnh. Tốc độ toàn hệ thống còn phụ thuộc mô hình nhận diện tư thế và webcam, chưa đo được. |

## Kết quả quan sát

| Khâu | Thời gian (ms) | Ghi chú |
| --- | --- | --- |
| Một khung hình hoạt họa (phân tích tư thế, biến dạng 10 ảnh con, ghép lớp, game), cảnh 800x600 | 8.1 | tương đương 124 khung/giây (chưa tính thu webcam, nhận diện tư thế và hiển thị) |
| Cách cũ: biến dạng và trộn trên toàn khung 800x600 | 353.3 | chậm hơn 44 lần |
| Tách nền (tạo mặt nạ) ảnh 400x500 | 0.9 | chạy một lần khi nạp nhân vật |
| Cắt 10 ảnh con | 14.8 | chạy một lần |
| Gợi ý khớp tự động | 2.0 | chạy một lần |

> Dữ liệu là nhân vật mẫu vẽ bằng code và nhiễu mô phỏng, chưa phải hình vẽ tay hay webcam thật.
