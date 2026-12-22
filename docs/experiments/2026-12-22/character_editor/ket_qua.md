# Lưu nhân vật và điều khiển bằng webcam

Ngày 22/12/2026, kiểm tra CN01, CN03, CN04, CN05 và CN06 trên Windows bằng Python 3.12, PyGame với SDL giả lập và ảnh mẫu Mochi. Xem [mục 4.3](../../../report/Report.md) và [kiểm thử giao diện](../../../../tests/stage/test_navigation.py).

Chạy `python -m tools.experiments.screenshots` để chụp giao diện và `python -m pytest -q` để kiểm tra các luồng xử lý. Sau khi bổ sung phông riêng, máy có cả hai trọng số đạt 146 ca. Bản sao không có mô hình đạt 143 ca và bỏ qua 3 ca cần trọng số.

Khi chuyển đầu ra của `python main.py --sample --auto 1 --mode preview` sang một tiến trình khác với `PYTHONIOENCODING=cp1252`, chương trình đã tạo ảnh nhưng thoát với mã 2 khi in tiếng Việt. Sau khi chuyển đầu ra này sang UTF-8, [ca kiểm tra dòng lệnh](../../../../tests/stage/test_cli.py) đọc được chữ “ảnh” và nhận mã thoát 0.

| Thao tác | Kết quả quan sát |
| --- | --- |
| Chỉnh cổ tay, dùng Ctrl+S rồi bấm Lưu | Hai tệp độc lập trong thư mục thử. |
| Về trang chủ, nhấn L hoặc thả tệp đã lưu | Mở lại đúng khớp đã sửa. Tệp lỗi, ảnh lỗi và khớp ngoài khung bị từ chối. |
| Lưu một nhân vật đã sửa mặt nạ và chọn phông hoàng hôn | Mở lại giữ đúng mặt nạ và phông. Không bật webcam khi mở. |
| Ẩn cổ tay hoặc đưa cổ tay ra ngoài khung | Tay mất dữ liệu bị bỏ qua khi xét chạm. Điểm gối và cổ chân còn hợp lệ vẫn điều khiển chân. |
| Mô phỏng mất kết nối rồi chọn lại webcam | Giải phóng nguồn lỗi, chuyển về chuột và mở được nguồn thay thế. |

![Mở lại nhân vật từ màn hình đầu](welcome.png)

![Nút Thêm ảnh, Lưu và ảnh camera mô phỏng](webcam_simulated.png)

Khung xem trước sử dụng ảnh và mốc mô phỏng. Trong một lần kiểm tra riêng, mô hình MediaPipe thật đã đọc hai khung trống 320 × 240 px và trả về tập mốc rỗng. Chưa đo chuyển động người thật, độ trễ camera hoặc chất lượng tách nền ảnh giấy thật.

<a id="phong-rieng"></a>

## Thêm phông riêng vào sân khấu

Ngày 22/12/2026, kiểm tra bổ sung CN06 trên Windows, Python 3.12, OpenCV và PyGame với SDL giả lập. Đối chiếu Chương 6 trang 8 về thay đổi tỉ lệ và [mục 4.3](../../../report/Report.md) về giao diện. Mục tiêu là giữ hình dạng của vùng giữa ảnh và mở lại phông mà không phụ thuộc vào tệp gốc.

![Nút Thêm ảnh nằm cạnh Phông nền, nút Lưu nằm cạnh Sửa khớp](stage.png)

| Dữ liệu và thao tác | Kết quả quan sát |
| --- | --- |
| [Ảnh dọc 800 × 1200 và ảnh ngang 1600 × 600](../../../../tests/rendering/test_backgrounds.py) có ô đánh dấu màu | Vùng 800 × 600 ở giữa trùng từng pixel với vùng tham chiếu. Nội dung tệp nguồn giữ nguyên. |
| PNG có alpha, JPG, BMP và WebP | Vùng trong suốt hiện trắng, giữ đúng thứ tự màu. PNG trong suốt hoàn toàn bị từ chối. |
| [Bấm Thêm ảnh, nhấn B, kéo thả, quay lại sửa khớp](../../../../tests/stage/test_navigation.py) | Danh sách giữ hai phông riêng khi một ảnh được thả hai lần. Chọn lại được ảnh đầu tiên. Hủy chọn và thả tệp rỗng giữ nguyên phông và lượt chơi. |
| [Lưu và mở nhân vật](../../../../tests/character/test_storage.py) sau khi xóa bản sao ảnh nguồn trong thư mục thử | Phông khôi phục khớp từng pixel. Chọn phông có sẵn trước khi lưu thì tệp không chứa ảnh phông riêng. |
| [Xuất ảnh khi ẩn đầu ra](../../../../tests/stage/test_cli.py) với `cp1252` | Trước khi sửa, thiết bị NUL báo `isatty()` là đúng và chương trình thoát với mã 2 khi in tiếng Việt. Sau khi đặt UTF-8 cho đầu ra trên Windows, chương trình trả mã 0 và ảnh xuất có đúng màu phông. |
| Chạy bản EXE giải nén trong thư mục có dấu với phông 700 × 1100 px màu BGR (132, 173, 128) | Sau khi xóa ảnh thử và mở lại tệp nhân vật, cả ba chế độ đều xuất được ảnh 800 × 600 khi ẩn đầu ra. Ở khung thứ hai, tỉ lệ pixel trùng màu phông là 87,38% khi xem thử, 86,90% khi đập chuột và 87,23% khi né vật cản. Phần còn lại gồm nhân vật và hình trò chơi. |

Chạy `python -m pytest -q tests/rendering/test_backgrounds.py tests/stage/test_navigation.py tests/character/test_storage.py tests/stage/test_cli.py` để tái hiện. Kiểm thử nút chọn ảnh thay hộp thoại hệ điều hành bằng đường dẫn thử. Chưa kiểm tra thủ công hộp thoại trên máy người dùng.
