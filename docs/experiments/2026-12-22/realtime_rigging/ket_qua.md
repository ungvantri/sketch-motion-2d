# Tách tay chân và thời gian dựng hình

KT03, KT04, KT05, KT06 và KT07 · 22/12/2026 · Windows x64, Python 3.12.10, NumPy 2.5.4, OpenCV 5.1.0, PyGame 2.6.1. Đối chiếu bản trong máy ngay trước khi sửa với bản sau sửa trên cùng máy. Vinh phụ trách đầu vào, Trí phụ trách phân vùng và ghép lớp, Huân phụ trách tư thế và nội suy. Các phép thử dưới đây được chạy tự động.

## Hiện tượng và cách thử

Mở [Mochi PNG](../../../../assets/characters/mochi.png) bằng **Mở hình vẽ** để đi qua RTMPose và bộ cắt tự động. Nút **Dùng mẫu Mochi** dùng mười lớp vẽ riêng nên không tái hiện lỗi trên ảnh nguyên vẹn. Khi giơ tay phải và xoay đùi, bản cũ kéo theo một mảng má và gấu áo. Mục tiêu là giữ mặt và thân áo tại chỗ, giữ được bàn tay và chân, không làm mất alpha gốc.

![Cùng tư thế với ảnh PNG nhập từ ngoài](so_sanh.png)

Hai ảnh dùng cùng khớp tự nhận và gốc sân khấu. Góc tuyệt đối theo thứ tự trái, phải của ảnh là 90°, −64° cho cánh tay trên, 72°, −100° cho cẳng tay, 113°, 70° cho đùi và 102°, 125° cho cẳng chân. Số đo theo trục x sang phải, y hướng xuống. Ảnh dưới tách riêng nhóm tay và phần trên của chân. Hai hàng đầu là Mochi, hai hàng dưới là mẫu áo trắng.

![So sánh các lớp trước khi xoay](lop_cat.png)

## Đếm điểm phân sai

| Vùng cần giữ trên thân hoặc đầu | Trước | Sau |
| --- | ---: | ---: |
| Áo trắng lọt vào tay | 638 | 0 |
| Áo trắng lọt vào chân | 816 | 0 |
| Đầu và thân Mochi lọt vào tay | 1.204 | 15 |
| Đầu và thân Mochi lọt vào chân, gồm cả nét viền | 1.696 | 290 |
| Trong hàng trên, điểm có kênh đỏ lớn hơn 110 | 914 | 1 |

Với [ảnh dựng](../../../../tools/sample_drawings.py), dùng `draw_character()` và `REST_JOINTS`. Đếm điểm trắng tuyệt đối thuộc mặt nạ nhân vật. Với Mochi, đặt [các lớp gốc](../../../../assets/characters/mochi_layers.png) lên ảnh 400 × 500 theo `DRAW_ORDER`, lấy lớp trên cùng làm nhãn đối chiếu. Đếm giao giữa đầu hoặc thân đối chiếu với hợp các lớp tay hoặc chân tự cắt. Cả hai phía dùng alpha từ 128 trở lên. Ngưỡng đỏ chỉ dùng để phân tích lỗi gấu áo sau khi chạy. Thuật toán cắt không biết màu áo Mochi.

Để kiểm tra việc giảm sai do cắt hụt, số điểm tay đối chiếu còn trong tay tăng từ 10.585 lên 10.597 trên 10.887. Số điểm chân còn trong chân tăng từ 13.187 lên 13.776 trên 13.776. Hai tỷ lệ này đo theo nhóm chi, không phân biệt trái và phải. Hai bên có thể cùng chứa một ít điểm tại khớp. Tám trường hợp của `tools.experiments.pose_models.drawings()` đều tạo đủ mười lớp. Số lớp không bảo đảm mỗi đường cắt đúng.

## Thời gian xử lý

Đơn vị là mili giây mỗi khung, ghi trung vị và phân vị 95. Giá trị thấp hơn nghĩa là tốn ít thời gian hơn. Mục tiêu là chừa thời gian cho giao diện trong chu kỳ 33,3 ms ở 30 FPS. Không quy đổi những số này thành FPS webcam.

| Phép đo | Trước, trung vị / P95 | Sau, trung vị / P95 |
| --- | ---: | ---: |
| Dựng mẫu áo trắng | 11,82 / 17,36 | 2,00 / 3,10 |
| Dựng Mochi nhập PNG | 21,60 / 29,86 | 2,36 / 3,77 |
| Dựng Mochi có sẵn | 17,02 / 21,83 | 2,65 / 4,42 |
| Vòng giao diện 1200 × 768 | 26,25 / 31,29 | 6,29 / 7,58 |
| Vòng giao diện 1500 × 960 | 30,62 / 36,52 | 9,89 / 12,39 |

Ba hàng đầu đo `StageSession.step` ở chế độ xem thử 800 × 600. Tạo sẵn 180 tư thế `dance` với mốc thời gian cách nhau 1/30 giây, chạy nóng 15 khung, đo lại toàn bộ 180 khung. Không tính mở tệp, nhận khớp, cắt lớp, giao diện hay ghi MP4. Có thể chạy lại hàng thứ hai từ thư mục gốc bằng đoạn sau.

```python
from time import perf_counter
import numpy as np
from src.character.project import open_character
from src.motion.presets import PresetSource
from src.paths import MOCHI_IMAGE
from src.stage.session import StageSession

p = open_character(MOCHI_IMAGE, auto=True)
app = StageSession(p.prepared.drawing, p.joints, p.prepared.mask)
preset = PresetSource(app, selected="dance")
poses = [preset.get(app, i / 30, None, None) for i in range(180)]
for pose in poses[:15]:
    app.step(*pose)
ms = []
for pose in poses:
    start = perf_counter()
    app.step(*pose)
    ms.append((perf_counter() - start) * 1000)
print(np.percentile(ms, [50, 95]))
```

Hai hàng cuối đo riêng 90 vòng `run_app` sau 5 lượt khởi động. Dùng trình điều khiển SDL giả lập, tắt chờ `Clock.tick`, cung cấp ảnh đen 640 × 480 và điểm từ `MOCHI_JOINTS` chuẩn hóa theo 400 × 500 với độ tin cậy 0,9. Đo từ lần đọc sự kiện tới lần kế tiếp, gồm vẽ khung xương, giao diện và đổi cỡ cửa sổ. Không tính camera vật lý, suy luận hoặc thời gian màn hình thật hiển thị.

## Kiểm tra webcam không dùng thiết bị

- Giữ khung 1 trong bộ nhận dạng rồi đưa vào khung 2 và 3. Trong lúc chờ, vòng vẽ vẫn đọc được trạng thái chờ. Bộ nhận dạng xử lý 1 rồi 3. Mốc trả về khớp ảnh 3. Khi mẫu quá 200 ms, dữ liệu tay và hông hết hiệu lực.
- Thay `VideoCapture` bằng nguồn phát ảnh đen 640 × 480 mỗi 1/30 giây, nạp MediaPipe Pose Landmarker Lite thật, nhận đủ 30 kết quả không có người và trả thiết bị giả lập đúng một lần. Chưa đo độ trễ từ cử động đến màn hình hoặc thử che cổ tay thật.
- [Kiểm thử luồng và bộ lọc](../../../../tests/motion/test_realtime.py) và [kiểm thử màu, alpha](../../../../tests/rigging/test_clothing.py) đều đạt. Toàn bộ dự án đạt 174 ca khi có mô hình, 171 đạt và 3 bỏ qua khi bỏ cả hai trọng số.

## Bản Windows

Đóng gói lại `outputs/release/SketchMotion-Windows.zip`, giải nén vào đường dẫn tiếng Việt và chạy EXE trên `assets/characters/mochi.png` với `--preset dance --speed 1.5 --auto 60 --video` cùng đường dẫn MP4. Đọc lại đủ 60 khung, 800 × 600, 30 FPS. Video đối chiếu hai bản trong `outputs/videos/Mochi-so-sanh-tach-chi.mp4` đã được giải mã đủ 180 khung ở 30 FPS. Các tệp trong `outputs` chỉ lưu tại máy.

## Phạm vi áp dụng

Chương 4 trang 31–35 về biên và thành phần liên thông, Chương 5 trang 56–57 về phân vùng, Chương 6 trang 8 về biến đổi hình học và Chương 7 trang 70–74 về CNN. Cách tìm đường cắt bằng quy hoạch động, các hệ số phạt, lọc thích ứng và thời hạn mẫu là lựa chọn dùng thử của dự án.

Với ảnh một lớp, khi tay che má hoặc ép sát hông, vùng bị che thiếu dữ liệu thật. Có thể còn viền hoặc khe hở ở tư thế gập mạnh. Mẫu thử đã được dùng để hiệu chỉnh, chưa có bộ tranh độc lập. Nên ưu tiên ảnh chính diện, tách hai tay khỏi thân và kiểm tra khớp trước khi phát.
