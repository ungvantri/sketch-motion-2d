# Kiểm tra toàn ứng dụng sau khi sửa đường cắt và webcam

Ngày 22/12/2026, kiểm tra tự động trên Windows 11 x64, Python 3.12.10, OpenCV 5.1.0, PyGame 2.6.1 và NumPy 2.5.4. Phạm vi gồm KT01–KT08 trong [danh sách kiểm tra](../../../../tests/README.md). Dùng dữ liệu mẫu tại máy. So sánh với bản cục bộ ngay trước lần kiểm tra này.

## Những lỗi tái hiện được

| Thao tác | Trước khi sửa | Kết quả chạy lại |
| --- | --- | --- |
| Nhập Mochi bằng PNG, giữ phím phải hoặc trái | Giới hạn hông cố định 60 px khiến tai, má và chân trượt ra ngoài. Khi sang phải, 313 điểm ảnh khác 0 nằm ở cột cuối. | Tính giới hạn theo hai mép mặt nạ và vị trí hông. Cột cuối còn 0 điểm ảnh nhân vật. Chuột và webcam dùng chung giới hạn trước khi tính tư thế. |
| Chạy Bật nhảy, Nhảy dang chân và Nhún theo nhịp | Đế giày chạm hoặc vượt đáy cảnh khi co gối. | Tính cả hai cổ chân và chừa 24 px dưới mặt nạ gốc. Không còn khung chạm bốn mép trong phép thử bên dưới. |
| Giữ cọ, mở F1, nhả chuột rồi đóng F1 và rê sang bên | Trình sửa vẽ tiếp dù đã nhả chuột. Ở cùng đường rê 165 px, số cột bị tác động là 173 khi vẽ và 158 khi tô mặt nạ. | Chỉ còn dấu chấm lúc bấm, rộng 9 và 13 cột. Thử thêm khi cửa sổ mất tiêu điểm và khi không nhận được sự kiện nhả. |
| Nhấn M rồi Esc trong cùng lượt đọc sự kiện | Ứng dụng đóng vì kiểm tra trạng thái nút của khung trước. | Đóng danh sách, tiếp tục dùng sân khấu và về trang chủ được. |
| Giả lập ổ đĩa báo lỗi khi kết thúc MP4 bằng Home, Backspace hoặc Esc | Lỗi truyền ra khỏi vòng giao diện. | Báo lỗi lưu, giữ sân khấu, vẫn đổi được trò chơi và về trang chủ. Video lỗi không được tính là đã lưu. |
| Thay tệp động tác phụ trong thư mục thử bằng JSON hỏng, FPS bằng 0, danh sách rỗng, thiếu góc hoặc góc NaN | Có thể thoát chương trình lúc mở hoặc khi phát bài. | Kiểm tra trước khi dùng. Bỏ bài lỗi, các bài khác vẫn chạy. Nếu yêu cầu đích danh `--preset file`, báo rõ tên tệp và dừng lệnh. |

![So sánh mép bên khi đi ngang và đế giày lúc lấy đà](bien_san_khau.png)

## Phép đo tư thế và ảnh

1. Lấy tám đầu vào từ [drawings()](../../../../tools/experiments/pose_models.py) gồm áo trắng, hai ảnh giấy mô phỏng, Mochi PNG và bốn tư thế biến đổi. Gọi `estimate_joints` và tạo `StageSession` cho từng ảnh, không dùng cờ nhân vật mẫu.
2. Lưu từng nhân vật vào thư mục tạm, mở lại rồi kiểm tra tọa độ và RGBA. Cả tám đều khớp. Ghép tư thế ban đầu lên nền BGR (73, 73, 73) ở kích thước 400 × 500 rồi so với ảnh toàn thân. Alpha giống từng điểm, sai khác màu tối đa 1 mức trên thang 255.
3. Dùng `PresetSource` kèm `wave_right_arm.json`. Với mỗi lựa chọn trong `choices`, lấy 24 thời điểm `i / 8` giây, i từ 0 đến 23. Gọi `StageSession.step` trên cảnh 800 × 600. Đếm khung có hộp bao alpha trên 10/255 chạm ít nhất một mép.
4. Tổng cộng 8 × 13 × 24 = 2.496 khung, gồm 12 động tác và lựa chọn phát lần lượt. Trước sửa có 84 khung chạm biên, sau sửa có 0. Đo thêm một chu kỳ 45 khung của từng bài dễ cắt giày trong [kiểm thử động tác](../../../../tests/motion/test_presets.py). Kết quả chỉ áp dụng với các ảnh và thời điểm đã thử.

## Kiểm tra giao diện và trò chơi

Dùng trình điều khiển cửa sổ Windows với cửa sổ ẩn, sự kiện bàn phím và chuột mô phỏng. Mở tệp rỗng, ảnh trong suốt, ảnh hợp lệ, chỉnh mặt nạ và khớp, đổi ba phông riêng, lưu, quay, tạm dừng, về sửa khớp, về trang chủ, mở bản lưu, thử ảnh giấy và vẽ trực tiếp. Chuyển cửa sổ từ 1200 × 768 sang 918 × 510. Khôi phục đủ 15 khớp và phông 800 × 600. Đọc lại 5 khung MP4 ở 30 FPS đúng với số bước quay. Nguồn webcam giả lập được tạo và đóng đúng một lần.

Với `BotSource` và hạt giống 0, cả sáu lượt đều kết thúc. Bắt đầu lại đặt điểm về 0 và giữ kỷ lục riêng của trò chơi.

| Nhân vật | Đập chuột sau 1.350 bước | Né vật cản |
| --- | ---: | --- |
| Mochi có lớp vẽ sẵn | 1.104 điểm | Né 23, hết 3 mạng |
| Mochi nhập PNG | 1.263 điểm | Né 6, hết 3 mạng |
| Áo trắng | 948 điểm | Né đủ 25, còn 3 mạng |

Điểm của bot kiểm tra điều kiện kết thúc và cách cập nhật điểm. Hai cách nạp Mochi cho xương và mặt nạ khác nhau nên đường né của bot cũng khác. Chưa đánh giá độ khó với người chơi.

## Tái hiện và giới hạn

Kết quả có đủ hai trọng số là 194 ca đạt. Ở bản sao bỏ cả hai trọng số, 191 ca đạt, 2 ca RTMPose và 1 ca MediaPipe được bỏ qua. Ruff và `pip check` không báo lỗi.

Đã tạo lại `outputs/release/SketchMotion-Windows.zip`. Quá trình đóng gói kiểm tra cả hai mô hình và ba chế độ sân khấu. Sau khi giải nén vào thư mục tiếng Việt, chạy EXE với PNG Mochi, bài `dance`, tốc độ 1,5× và `--auto 60`. Đọc lại đủ 60 khung MP4 kích thước 800 × 600 ở 30 FPS. Bản ZIP không chứa ảnh cá nhân trong `assets/private`, video hay tệp nhân vật của người dùng.

- Chạy `python -m pytest tests -q -p no:cacheprovider` và `python -m ruff check main.py src tests tools`. Các ca mới nằm ở [trình sửa](../../../../tests/editor/test_character_screens.py), [giới hạn di chuyển](../../../../tests/stage/test_session.py), [động tác](../../../../tests/motion/test_presets.py), [dòng lệnh](../../../../tests/stage/test_cli.py) và [video](../../../../tests/stage/test_recording.py).
- Đối chiếu Chương 1 trang 13–15 về kênh ảnh, Chương 4 trang 31–35 về đường bao, Chương 5 trang 56–57 về phân vùng và Chương 6 trang 7–8 về diện tích, dịch chuyển và xoay. Với KT05, Chương 7 trang 70–74 là cơ sở nhận dạng. Các khoảng đệm là tham số thử của dự án.
- Đã dùng mô hình MediaPipe trên khung trống và dữ liệu mô phỏng cho giao diện. Chưa bật webcam vật lý, chưa dùng ảnh giấy thật hay nghe thử âm thanh trên loa.
