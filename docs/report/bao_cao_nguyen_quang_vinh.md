# SketchMotion · Báo cáo phần việc của Nguyễn Quang Vinh

**Nguyễn Quang Vinh · 24110385 · Nhóm 6 · 20/12/2026**

Đồ án Xử lý ảnh số · GVHD PGS.TS. Hoàng Văn Dũng

Nhánh `feat/character-editor-and-motion-tracking` cho phép người dùng đưa hình vẽ lên sân khấu, chỉnh lại những vùng tách nền sai và điều khiển nhân vật để né vật cản. Người dùng có thể quay lại sửa khớp hoặc về trang chủ ngay trong lúc chơi.

[Thay đổi mã nguồn so với bản gốc](https://github.com/ungvantri/sketch-motion-2d/compare/e9f10bacb89bf050fc14d3060f2d36245525398f...b95ebefaec4256e1cb91949e33ba20f95960f5ab) · [Phân công và checklist](../../tasks/01_Nguyen_Quang_Vinh.md) · [Báo cáo đồ án](Report.md)

## Phần việc phụ trách

| Yêu cầu | Kết quả thực hiện | Mã nguồn |
| --- | --- | --- |
| CN01 · Nhập hình vẽ | Cho phép vẽ trực tiếp, mở hoặc kéo thả ảnh. Giữ tỷ lệ trên khung 400 × 500 px và lưu độ dời để quy đổi vị trí con trỏ về đúng điểm ảnh. | [Nhập ảnh](../../src/preprocessing/image_input.py) · [Chuẩn hóa](../../src/preprocessing/normalize.py) |
| CN02 · Tách nền | Hiệu chỉnh ánh sáng, lọc nhiễu và bảo vệ nét mảnh. Dùng ngưỡng Otsu, phép đóng và tô vùng từ viền để tách nền giấy. Cho phép tô, xóa mặt nạ và giữ độ trong suốt gốc của PNG. | [Tách nền](../../src/preprocessing/foreground.py) · [Xử lý và xuất ảnh](../../src/preprocessing/pipeline.py) |
| CN06 · Hiển thị | Tổ chức bốn bước Nhân vật → Tách nền → Khung xương → Sân khấu. Thêm phông cảnh, phím tắt, tạm dừng, sửa khớp và nút Trang chủ. | [Giao diện](../../src/ui/studio.py) · [Sân khấu](../../src/ui/playback.py) |
| CN08 · Né vật cản | Đối chiếu vật cản với phần nhân vật có alpha trên 10/255 ở cùng khung hình. Mỗi vật chỉ ghi một lần va chạm hoặc một điểm né thành công. | [Luật chơi](../../src/games/obstacle_course.py) · [Kiểm thử](../../tests/integration/test_vinh.py) |

## Tích hợp với phần dựng xương và chuyển động

- **Ảnh tĩnh.** [RTMPose-M](../../src/rigging/pose_model.py) chạy trên CPU để gợi ý 15 khớp cho 10 xương. Người dùng kéo sửa những điểm chưa chính xác. Khi thiếu mô hình hoặc độ tin cậy thấp, ứng dụng gợi ý theo mặt nạ hoặc khung mẫu.
- **Webcam.** [Khung xem trước](../../src/ui/webcam.py) ở góc trên bên phải hiển thị ảnh lật gương và xương cùng thời điểm. Khi một điểm bị che, ứng dụng bỏ qua các đoạn xương cần điểm đó. Chuyển sang Chuột hoặc Mẫu sẽ tắt camera.
- **Ảnh chuyển động.** Cập nhật [cách chia bộ phận](../../src/rigging/parts.py) để hạn chế sót nét sau khi hạ tay. [Phép biến đổi affine](../../src/warping/affine.py) nội suy màu đã nhân alpha để giảm lem màu ở đường viền.

| Chỉnh khớp trên nhân vật mẫu | Xem trước webcam với ảnh và khớp mô phỏng |
| --- | --- |
| ![Khớp của Mochi](../experiments/2026-12-20_UI_nguyen-quang-vinh/skeleton.png) | ![Vị trí khung webcam và xương](../experiments/2026-12-20_UI_nguyen-quang-vinh/webcam_simulated.png) |

## Kết quả kiểm tra

Ba ca dưới đây dùng [ảnh mẫu và thao tác mô phỏng](../experiments/2026-12-20_KT01_KT02_KT08_nguyen-quang-vinh/ket_qua.md).

| Ca | Kết quả quan sát |
| --- | --- |
| [KT01 · Áo trắng trên giấy có bóng](../experiments/2026-12-20_KT01_KT02_KT08_nguyen-quang-vinh/nen_toi_bong.png) | Độ trùng khớp giữa mặt nạ và mẫu chuẩn (IoU) tăng từ 0,2980 lên 0,9681 sau tiền xử lý. Cả 7.168 điểm ảnh áo giữ đúng màu và 700 điểm ảnh khe chân hiện đúng nền. |
| [KT02 · Tô lại đầu ngón tay](../experiments/2026-12-20_KT01_KT02_KT08_nguyen-quang-vinh/ngon_tay.png) | Khi thu nhỏ còn 50%, nét tô khôi phục đúng điểm (376, 186). Sau khi gập tay 90°, điểm này chuyển đến (292, 102), giữ màu gốc và vị trí cũ trong suốt. |
| [KT08 · Tránh cùng một vật cản](../experiments/2026-12-20_KT01_KT02_KT08_nguyen-quang-vinh/va_cham_va_ne.png) | Đứng yên ghi đúng một va chạm. Dịch nhân vật sang phải 160 px ghi một điểm né và không có va chạm. |

Trên Windows với Python 3.12 và đủ trọng số, **103/103 kiểm thử đạt**. Với bản xuất trực tiếp từ commit `b95ebef` chưa có trọng số, 102 kiểm thử đạt và một ca tự bỏ qua vì cần chạy RTMPose thật. Bản này cũng chạy được 110 khung trò né vật cản với Mochi.

**Giới hạn.** Chưa đo độ trễ trên webcam thật, độ chính xác khớp trên tập tranh có nhãn hoặc chất lượng tách nền trên ảnh chụp giấy thật. Ngưỡng alpha và luật tính điểm đang dùng để thử nghiệm, cần nhóm xác nhận.

## Cách kiểm tra lại

Chạy từ thư mục gốc dự án trong môi trường Python đã kích hoạt.

```bash
python -m pip install -r requirements.txt
python -m tools.download_models
python -m pytest tests -q
python main.py --sample --mode obstacle
```

Dùng phím trái và phải để né. Chọn **Webcam** để kiểm tra khung xương, nhấn **Space** để tạm dừng rồi chọn **Trang chủ**. Để thử nhận khớp từ ảnh riêng, chọn **Mở hình vẽ** và **Tự nhận khớp**.

[Quy ước bàn giao ảnh, mặt nạ, khớp và tọa độ](../../README.md#ban-giao) · [Ảnh chụp từng màn hình](../experiments/2026-12-20_UI_nguyen-quang-vinh/ket_qua.md) · [Cách chạy lại ba thực nghiệm](../../tools/run_vinh_experiments.py)
