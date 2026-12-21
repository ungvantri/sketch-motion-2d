# Lưu nhân vật và điều khiển bằng webcam

Ngày 22/12/2026, kiểm tra CN01, CN03, CN04, CN05 và CN06 trên Windows bằng Python 3.12, PyGame với SDL giả lập và ảnh mẫu Mochi. Xem [mục 4.3](../../../report/Report.md) và [kiểm thử giao diện](../../../../tests/stage/test_navigation.py).

Chạy `python -m tools.experiments.screenshots` để chụp giao diện và `python -m pytest -q` để kiểm tra các luồng xử lý. Máy có cả hai trọng số đạt 124 ca. Bản sao không có mô hình đạt 123 ca và bỏ qua ca chạy RTMPose thật.

Khi chuyển đầu ra của `python main.py --sample --auto 1 --mode preview` sang một tiến trình khác với `PYTHONIOENCODING=cp1252`, chương trình đã tạo ảnh nhưng thoát với mã 2 khi in tiếng Việt. Sau khi chuyển đầu ra này sang UTF-8, [ca kiểm tra dòng lệnh](../../../../tests/stage/test_cli.py) đọc được chữ “ảnh” và nhận mã thoát 0.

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
