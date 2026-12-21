# Lưu nhân vật và điều khiển bằng webcam

Ngày 22/12/2026, kiểm tra CN01, CN03, CN04, CN05 và CN06 trên Windows bằng Python 3.12, PyGame với SDL giả lập và ảnh mẫu Mochi. Xem [mục 4.3](../../../report/Report.md) và [kiểm thử giao diện](../../../../tests/stage/test_navigation.py).

Chạy `python -m tools.experiments.screenshots` để chụp giao diện, và `python -m pytest -q` để kiểm tra các luồng xử lý. Kết quả trên máy có cả hai trọng số là 123 ca đạt. Bản sao không có mô hình đạt 122 ca và bỏ qua ca chạy RTMPose thật.

| Thao tác | Kết quả quan sát |
| --- | --- |
| Chỉnh cổ tay, dùng Ctrl+S rồi bấm Lưu | Hai tệp độc lập trong thư mục thử. |
| Về trang chủ, nhấn L hoặc thả tệp đã lưu | Mở lại đúng khớp đã sửa. Tệp lỗi, ảnh lỗi và khớp ngoài khung bị từ chối. |
| Lưu một nhân vật đã sửa mặt nạ và chọn phông hoàng hôn | Mở lại giữ đúng mặt nạ và phông. Không bật webcam khi mở. |
| Ẩn cổ tay hoặc đưa cổ tay ra ngoài khung | Tay mất dữ liệu bị bỏ qua khi xét chạm. Điểm gối và cổ chân còn hợp lệ vẫn điều khiển chân. |
| Mô phỏng mất kết nối rồi chọn lại webcam | Giải phóng nguồn lỗi, chuyển về chuột và mở được nguồn thay thế. |

![Mở lại nhân vật từ màn hình đầu](welcome.png)

![Nút lưu và ảnh camera mô phỏng](webcam_simulated.png)

Khung xem trước sử dụng ảnh và mốc mô phỏng. Trong một lần kiểm tra riêng, mô hình MediaPipe thật đã đọc hai khung trống 320 × 240 px và trả về tập mốc rỗng. Chưa đo chuyển động người thật, độ trễ camera hoặc chất lượng tách nền ảnh giấy thật.
