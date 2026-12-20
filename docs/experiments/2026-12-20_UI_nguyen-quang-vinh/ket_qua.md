# Giao diện và khung xương tự động

Ngày 20/12/2026, kiểm tra tự động trên máy phát triển cho phần giao diện của Nguyễn Quang Vinh và nhánh tích hợp khung xương. Đối chiếu [mục 4.2.5 và 4.3 trong báo cáo](../../report/Report.md), CN01, CN02, CN03, CN06, CN08 và KT02, KT03, KT08. Bản nguồn Markdown không có số trang cố định.

## Điều kiện và thao tác

- Windows, Python 3.12.10, NumPy 2.5.4, OpenCV 5.1.0, PyGame 2.6.1, ONNX Runtime 1.32.0, MediaPipe 1.5.0. Mô hình ảnh tĩnh chạy CPU. Cửa sổ dùng SDL giả lập.
- Nhân vật mèo Mochi dạng PNG trong suốt 400 × 500 px, nhân vật áo trắng dùng trong KT01, một ảnh minh họa WebP vuông 474 × 474 px trên máy. Ảnh WebP và kết quả riêng được giữ cục bộ. Ảnh minh chứng webcam dùng hình vẽ và tọa độ mô phỏng. Không thu hình từ camera cá nhân.
- Chạy `python -m tools.download_models`, `python -m pytest tests -q` và `python -m tools.capture_studio`. Lệnh cuối ghi bảy ảnh vào `outputs/studio/`. Để thử ảnh riêng, chạy `python main.py --image anh.webp --export outputs/nhan_vat`. Trong bước tách nền, chọn **Tự nhận khớp**. Kéo một khớp, xác nhận, thử các chế độ và quay lại bằng **Sửa khớp**.
- Giao diện thiết kế 1.200 × 768 px. Vùng làm việc 400 × 500 px, tỷ lệ xem ban đầu 114%, sân khấu 800 × 600 px. Ảnh sân khấu dưới đây đặt sẵn ba vật cản để kiểm tra bố cục. Điểm của trò chơi được kiểm tra riêng trong KT08.

## Bản cập nhật giao diện

Minh họa [mèo Mochi](../../../tools/mochi.py) có một dáng chạy dùng cho [bìa sổ](../../../tools/sketchbook.py) và mười lớp vẽ riêng cho sân khấu. Phông Be Vietnam Pro hiển thị tiếng Việt. Màu cam đỏ đánh dấu thao tác chính. Vùng làm việc nằm giữa phần bên trái, bảng công cụ nằm bên phải. Cảnh thung lũng ban ngày mở mặc định.

## Kết quả

| Tiêu chí | Quan sát |
| --- | --- |
| Nhận đúng nút và giữ bản vẽ khi quay lại | Ca kiểm thử thu cửa sổ còn 600 × 480 px vẫn chọn được Mochi. Khi trở về từ mặt nạ, nét màu đã vẽ vẫn còn. |
| Nút nhập và vùng tương tác | Nút mở hình vẽ và nút mở ảnh chụp chuyển đúng cờ xử lý ảnh giấy. Bấm minh họa trên bìa mở được mẫu. Điểm chuột (524, 400) trên cửa sổ 1.200 × 768 được đổi thành (500, 300) trên sân khấu. Nhấp để đóng trợ giúp không đổi trò chơi. |
| Nhận khớp từ ảnh tĩnh | Mô hình RTMPose-M đã chạy với ảnh WebP. Hệ thống lấy 12 điểm chi và tính thêm 3 điểm trục thân, trả 15 điểm cho 10 xương. Cổ tay bên trái ảnh được đánh dấu cần kiểm tra. Chưa có tọa độ chuẩn để đo sai số trên ảnh này. |
| Giảm nhầm lẫn giữa đầu lớn và hai tay dang ngang | Kiểm tra giả lập ban đầu thất bại do hàng rộng nhất nằm trên dải tay. Sau khi xét trung vị bề rộng ở 30% đầu chiều cao, ca này qua. Ảnh WebP vẫn nhận được 15 điểm. |
| Cho chỉnh khi mô hình không nhận rõ | Ảnh áo trắng đơn giản dùng gợi ý theo mặt nạ. Ca thiếu tệp trọng số và ca độ tin cậy thấp đều trả khung có thể kéo sửa. |
| Không để lại găng ở vị trí cũ | Ban đầu găng tay bị gán nhầm vào lớp đầu khi hạ tay. Đã thu hẹp vùng giữ đầu ở gần vai và kiểm tra lại trên PNG phẳng. Với Mochi dùng các lớp vẽ riêng, mặt nạ tư thế gốc trùng miền alpha dương của ảnh nguồn. Sửa mặt nạ chuyển sang cắt lại từ ảnh. Với Mochi mới, ca hạ tay đo dải ngang qua vai để không tính nhầm râu mèo là phần tay bị sót. |
| Quay về màn hình chọn nhân vật | Thử nút Trang chủ khi đang chơi và khi tạm dừng, logo và phím Home. Ở cửa sổ 1.500 × 960 px, chọn Tiếp tục, tạm dừng lại rồi chọn Trang chủ. Màn hình chọn nhân vật mở lại và nhận mẫu mới trong cùng phiên. |
| Đổi chế độ và quay lại chỉnh khớp | Đã thử luồng ảnh WebP từ tách nền qua nhận khớp, xem thử, hai trò chơi rồi quay lại và xác nhận. Tệp phép đổi ghi phương pháp ban đầu, điểm cần xem lại và khớp thay đổi. |
| Xem trước webcam | Vùng 264 × 166 px bên phải giữ tỷ lệ ảnh và hiển thị mốc cùng khung. Các ca 640 × 480, 1.280 × 720 và 360 × 640 đều đúng vị trí, màu và không đè lên sân khấu. Khi mất mốc, đoạn xương tương ứng biến mất. Đổi nguồn giải phóng bộ đọc. |
| Thử nhận diện trên người | Đọc [pose.jpg](https://storage.googleapis.com/mediapipe-assets/pose.jpg) 1.000 × 667 px vào bộ nhớ và cấp ảnh đó ba lần cho MediaPipe Lite qua bộ đọc giả lập. Cả ba lần đều tìm được đủ 17 mốc dùng cho hình xem trước, hai tay hợp lệ. Kiểm tra ảnh lật gương và màu đường xương cùng điểm khớp trên bề mặt PyGame. Đây là phép thử ảnh tĩnh, chưa đánh giá chuyển động từ camera thật. |
| Kiểm tra webcam | Đã nạp MediaPipe Lite ở chế độ VIDEO, đưa vào một khung hình tổng hợp 400 × 500 px qua bộ đọc giả lập và kiểm tra giải phóng bộ đọc. Chưa đo với camera thật. |

**Kết luận.** 103 kiểm thử qua trên môi trường có đủ trọng số. Đã kiểm tra tệp khởi động Windows với và không có đối số ảnh. Chưa đủ dữ liệu để kết luận độ chính xác trên các loại tranh vẽ tay, ảnh chụp giấy thật hoặc độ trễ webcam.

## Ảnh chụp với Mochi

![Chọn nhân vật](welcome.png)

![Bảng vẽ](drawing.png)

![Sửa mặt nạ](mask.png)

![Khớp có sẵn của nhân vật mẫu](skeleton.png)

![Sân khấu và vật cản](stage.png)

![Tạm dừng và trở về trang chủ](paused.png)

![Khung xem trước và xương với ảnh, mốc mô phỏng](webcam_simulated.png)
