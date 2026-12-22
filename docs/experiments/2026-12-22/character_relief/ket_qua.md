# KT03, KT04, KT06–KT08. Bề mặt nhân vật 2.5D

Ngày 22/12/2026. [Bản thử trước](../mask_and_depth/ket_qua.md) đặt các lớp lên mặt phẳng nghiêng. Khi xoay ±18°, khuôn mặt, áo và tay trông gần như phẳng. Ca kiểm tra cũ xác nhận khớp bám đúng ảnh nhưng chưa kiểm tra nhân vật có cạnh bên hay ánh sáng thay đổi trên bề mặt.

![Cùng tư thế của Mochi, bên trái 2D và bên phải 2.5D ở góc −34°](so_sanh.png)

## Cách tái hiện

1. Chạy `python main.py --sample --preset wave`. Bấm phím cách để dừng. Bật, tắt bằng `V` để đối chiếu cùng tư thế, bấm `A` hoặc `D` để đổi góc, `0` để tự xoay khi tiếp tục.
2. Quan sát cạnh tai, má, tay áo, giày và bóng bàn tay trên mặt. Bóng đổ phải di chuyển cùng bộ phận, giữ nguyên alpha vùng tương tác. Cạnh bên phải xuất hiện ở phía đối diện khi đảo góc máy.
3. Chạy `python -m pytest tests/rendering/test_perspective.py -q` để thử chiếu khớp, chạm đích và kiểm tra độ nổi. Chạy `python main.py --sample --depth --preset dance --auto 240 --video outputs/videos/thu-be-mat.mp4` để xuất một cảnh 8 giây với tên tệp chưa sử dụng.

## Cách dựng

[Chương 2 tr. 65–68, 72–76](../../../report/Report.md#bai-giang) về lọc không gian, Chương 4 tr. 24, 31–35 về hình thái học và đường bao, Chương 6 tr. 7–8 về tọa độ và phép xoay hỗ trợ phần xử lý ảnh. Mô hình bề mặt và các hệ số dưới đây là tham số thử nghiệm của ứng dụng.

- [Relief](../../../../src/rendering/relief.py) lấy miền alpha > 64 để đo khoảng cách L2 tới nền. Với bán kính nội tiếp lớn nhất `r` tính bằng px, chọn độ dày `min(41, 0,68r)`. Cạnh bên được dựng theo độ dày chiếu lên màn hình. Phần phủ tăng thêm tham gia xét va chạm, bóng đổ chỉ thay đổi màu.
- [Bộ ghép ảnh](../../../../src/rendering/compositor.py) dùng bề mặt cong và đạo hàm Sobel để tính sáng theo hướng nhìn. Độ cao dùng cho dịch họa tiết được giới hạn theo khoảng cách đến mép. Mặt trước giữ nguyên alpha gốc trên lưới ảnh con. Khi sửa mặt nạ, các bản đồ được tạo lại.
- Góc tự động ±34° với chu kỳ 8 giây. Góc thủ công giới hạn ±42°. Màu và độ dày cạnh được suy ra từ ảnh chính diện. Góc lớn có thể làm nét mảnh hoặc râu trông dày hơn thực tế. Hệ thống chưa dựng hình học mặt sau.

## Kết quả

Kiểm tra hai nhân vật theo [cách lấy mẫu trước](../mask_and_depth/ket_qua.md). Mỗi nhân vật chạy 12 lựa chọn chuyển động, 80 khung mỗi lựa chọn, lấy tư thế tại `k/30` giây và góc máy tại `k/10` giây. Đo riêng `StageSession.step` bằng `time.perf_counter`. Số đo không gồm webcam, giao diện hay mã hóa video.

| Nhân vật | Khung | Ô 7 × 7 quanh khớp không có alpha dương | Khung chạm mép | Trung vị | Phân vị 95 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Mochi | 960 | 0 | 0 | 13,32 ms | 17,24 ms |
| Hình người mẫu | 960 | 0 | 0 | 8,28 ms | 10,18 ms |

- Ở ±42°, mặt thử hình vuông 80 px có bề rộng sau đắp cạnh ít nhất 95 px. Một vạch giữa mặt thử trên ảnh đầu dịch trên 12 px giữa −34° và +34°. Tắt 2.5D trả về khung 2D ban đầu ở cùng tư thế.
- Kiểm tra điểm tiếp xúc thật trong bán kính mục tiêu. Khi xoay nhiều, đầu tay có thể chỉ chạm mép vòng tròn. Với `BotSource`, seed 0, Mochi và hình người lần lượt chạm 62 và 48 mục tiêu trong 300 khung. Sau 600 khung né vật cản, hai nhân vật lần lượt né 5 và 8 vật, va chạm 2 và 0 lần.
- Đã đọc đủ 240 khung clip so sánh 1080 × 660 ở 30 khung/giây. Hai cột nhận cùng bộ góc và vị trí hông. Bản Windows giải nén xuất được video 800 × 600, 60 khung ở 30 khung/giây. Kiểm tra giao diện bằng nguồn webcam giả lập, không bật camera thật.
- Toàn bộ 220 ca đạt khi có trọng số. Bản không có trọng số đạt 217 ca, bỏ qua 3 ca phụ thuộc mô hình. Ruff không báo lỗi.
