# Để Mochi làm theo người trong video

Ngày 22/12/2026 · KT04, KT05 và kiểm tra tích hợp · Phần nhận tư thế và ánh xạ của Nguyễn Minh Huân. Chạy tự động trên Windows 11, Python 3.12.10, OpenCV 5.1.0, MediaPipe Pose Landmarker Lite, nhánh `refactor/character-motion-stage`.

![Mochi giơ tay, cạnh khung xem trước có xương](san_khau.png)

Ảnh góc phải lấy từ [The 6-Minute Sweat Workout — Jumping Jacks](https://commons.wikimedia.org/wiki/File:The_6-Minute_Sweat_Workout._Jumping_Jacks-NeN8c-94EOo.webm) của ExperienceLifeMag, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Ứng dụng thu nhỏ và vẽ các khớp lên khung xem trước. Xem [nguồn và cách chuyển định dạng](../../../../test-app/README.md).

## Tái hiện

1. Mở Mochi, vào **Sân khấu**, bấm `O` hoặc **Mở video**. Chọn [jumping-jacks.mp4](../../../../test-app/jumping-jacks.mp4). Có thể thả tệp trực tiếp. Quan sát tay khi người trong clip giơ cao và hạ xuống, chân khi bật nhảy, đồng hồ khi dừng bằng `Space`.
2. Thử **Đổi video** rồi hủy. Thả tệp MP4 hỏng. Nguồn hiện tại cần được giữ lại. Chọn **Chuột** hoặc `Tab` để kết thúc phát video. Thử `V` khi đang phát để kiểm tra 2.5D.
3. Từ thư mục gốc, chạy các lệnh dưới đây. Đặt tên đầu ra mới nếu đã xuất lần trước.

```powershell
.\.venv\Scripts\python.exe -m pytest tests/motion/test_video.py tests/stage/test_recording.py -q
.\.venv\Scripts\python.exe main.py --sample --motion-video test-app/jumping-jacks.mp4 --video outputs/videos/mochi-nhay.mp4
```

## Dữ liệu và phép đo

[VideoSource](../../../../src/motion/video.py) nhận MP4 H.264 960 × 540, 180 khung, 24.000/1.001 hình/giây. Giảm cạnh dài xuống 720 px trước khi suy luận, giữ chiều hình. Dùng mốc có cả độ hiện diện và độ nhìn thấy từ 0,5, nằm trong khung. [Lớp ánh xạ](../../../../src/motion/pose_mapping.py) dùng lọc mũ thích ứng từ 0,5 tới 0,9 và giữ góc cũ tối đa 10 lần cập nhật khi mất dấu. Bỏ qua tay thiếu mốc khi xét chạm. Khung nguồn lặp chỉ được lọc một lần.

Đối chiếu [bài giảng](../../../report/Report.md#bai-giang) Chương 1 trang 13–15 về kênh màu, Chương 6 trang 7–8 về dịch và xoay và Chương 7 trang 4, 70–74 về nhận dạng. Các tham số trên là lựa chọn của ứng dụng.

| Ca kiểm tra | Tiêu chí và kết quả |
| --- | --- |
| Clip thật và mô hình cục bộ | Đếm 12 điểm vai, khuỷu, cổ tay, hông, gối và cổ chân hai bên trong `preview_points`. Đủ 12 mốc ở 225/225 khung sân khấu của lượt đầu, gồm các khung lặp. Cả hai tay đủ dữ liệu. Gốc hông thay đổi từ y ≈ 405 đến 443 px. Alpha không chạm biên trên hoặc dưới ở lượt thử 2D. |
| Đổi tốc độ khung hình | Hai tệp thử 6 khung, 15 và 60 hình/giây. Sáu lượt lấy mẫu đầu ở 30 hình/giây lần lượt đọc chỉ số 0, 0, 1, 1, 2, 2 và 0, 2, 4, 0, 2, 4. Lượt sau bắt đầu lại từ đầu. Nhãn trái phải và mốc thời gian được kiểm tra riêng. |
| Mất dấu, tạm dừng, tệp hỏng | [Kiểm thử nguồn](../../../../tests/motion/test_video.py) dùng điểm giả lập để xác nhận ngừng chấm tay đã mất dấu. [Kiểm thử giao diện](../../../../tests/stage/test_recording.py) kiểm tra hủy hộp thoại, thay tệp, giữ tư thế khi dừng và đóng bộ đọc. 20 ca trong hai tệp đều đạt. |
| Xuất và đóng gói | Giải nén ZIP vào đường dẫn có dấu. Chạy EXE với clip mẫu đi kèm rồi giải mã kết quả bằng OpenCV. Cả EXE và Python xuất 225 khung 800 × 600 px, 30 hình/giây. Độ lệch tuyệt đối lớn nhất khi so từng kênh BGR giữa hai bản là 0. |
| Toàn bộ ứng dụng | 248 ca đạt khi có ba trọng số, Ruff không báo lỗi. Bản sao bỏ trọng số đạt 243 ca và bỏ qua 5 ca cần mô hình. |

## Giới hạn

Một người chính diện, toàn thân là trường hợp đã thử. Mô hình lấy một người, có thể nhầm bên khi quay lưng hoặc mất tay khi bị che. Chênh lệch tỷ lệ đầu và tay khiến bàn tay Mochi có thể chỉ lên ngang mắt dù tay người ở trên đầu. Số mốc đủ tin cậy không đánh giá độ chính xác giải phẫu. Video có FPS thay đổi có thể lệch nhịp do phép lấy mẫu dùng FPS trung bình. Không phát hoặc sao chép âm thanh. Không mở webcam vật lý trong phép thử này.
