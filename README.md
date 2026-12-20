# SketchMotion

**Đồ án Xử lý ảnh số, Nhóm 6**  
Ứng dụng xử lý ảnh số trong hoạt họa hình vẽ 2D theo chuyển động người dùng thời gian thực.

Ứng dụng đã chạy được từ đầu đến cuối: vẽ hoặc nạp nhân vật, tách nền, gợi ý khớp, dựng xương, điều khiển bằng chuột, động tác mẫu hoặc webcam, và hai trò chơi. 46 kiểm thử tự động đạt. **Chưa kiểm chứng**: đọc webcam bằng MediaPipe (chưa chạy với webcam và mô hình thật) và hình vẽ tay thật. Các thực nghiệm trong báo cáo dùng nhân vật mẫu và dữ liệu mô phỏng, cần chạy lại trên máy của nhóm.

## Chạy thử

```bash
pip install -r requirements.txt
python -m tools.make_samples                 # tạo dữ liệu mẫu trong assets/samples/
python main.py --sample                      # nhân vật mẫu, điều khiển bằng chuột
python main.py                               # vẽ nhân vật -> sửa mặt nạ -> chỉnh khớp -> chơi
python main.py --image anh.jpg --photo       # ảnh chụp hình vẽ có bóng đổ
python main.py --sample --auto 600 --mode whack   # chạy không cửa sổ với người chơi tự động
python -m pytest tests                       # chạy toàn bộ kiểm thử
python -m tools.run_experiments              # đo lại các thực nghiệm, ghi vào docs/experiments/
```

Khi chơi: phím `1`/`2`/`3` đổi chế độ (xem thử, đập chuột, vượt chướng ngại vật), `TAB` đổi nguồn điều khiển, mũi tên trái/phải dịch nhân vật, `Esc` thoát.

**Dùng webcam:** tải tệp `pose_landmarker_lite.task` từ [trang tài liệu MediaPipe](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker/python) (mục Models) và đặt vào `assets/models/`, rồi chạy `python main.py --source webcam`. Thiếu webcam, thư viện hoặc mô hình thì chương trình báo lý do và dùng chuột.

## Bắt đầu

1. Nếu máy có bộ hướng dẫn cục bộ, đọc `support/agent.md` rồi `support/TAI_LIEU.md` trước khi làm việc. Git không phân phối các tệp này.
2. Mở thư mục gốc của dự án trong VS Code. Trên máy mới, chạy `python -m src.paths` tại đây để tạo các thư mục cục bộ. Có thể chạy lại mà vẫn giữ các tệp đã có.
3. Mở checklist của mình và đối chiếu với [yêu cầu chức năng](docs/report/Report.md#bang-11) cùng [dữ liệu cần bàn giao](docs/report/Report.md#bang-32).
4. Chọn [ca kiểm tra](tests/README.md) trước khi triển khai. Khi có kết quả, ghi lại theo [mẫu thực nghiệm](docs/experiments/README.md).

## Phân công

| Thành viên và checklist | Kỹ thuật xử lý ảnh | Phần ứng dụng |
| --- | --- | --- |
| [Nguyễn Quang Vinh](tasks/01_Nguyen_Quang_Vinh.md) · 24110385 | Chuẩn hóa, khử nhiễu, tách nền, tạo mặt nạ | Nhập ảnh, giao diện PyGame, vượt chướng ngại vật |
| [Nguyễn Minh Huân](tasks/02_Nguyen_Minh_Huan.md) · 24110220 | Biến đổi affine, ánh xạ ngược, nội suy màu và alpha | Webcam, động tác có sẵn, ánh xạ chuyển động |
| [Ung Văn Trí](tasks/03_Ung_Van_Tri.md) · 24110361 | Phân vùng bộ phận, ghép lớp, hòa trộn alpha, làm mềm biên | Dựng xương 2D, đập chuột |

## Vị trí làm việc

| Thư mục | Tệp cần triển khai | Phụ trách |
| --- | --- | --- |
| [src/preprocessing/](src/preprocessing/) | [Nhập ảnh](src/preprocessing/image_input.py), [chuẩn hóa](src/preprocessing/normalize.py), [tách nền](src/preprocessing/foreground.py) | Vinh |
| [src/rigging/](src/rigging/) | [Phân vùng bộ phận](src/rigging/parts.py), [dựng xương](src/rigging/skeleton.py) | Trí |
| [src/motion/](src/motion/) | [Webcam](src/motion/tracking.py), [động tác mẫu](src/motion/actions.py), [động học thuận](src/motion/kinematics.py) | Huân |
| [src/warping/](src/warping/) | [Biến đổi affine](src/warping/affine.py), [nội suy ảnh](src/warping/resampling.py) | Huân |
| [src/compositing/](src/compositing/) | [Biên khớp](src/compositing/joints.py), [ghép lớp](src/compositing/layers.py) | Trí |
| [src/ui/](src/ui/) | [Vùng vẽ và hiệu chỉnh](src/ui/editor.py), [hiển thị PyGame](src/ui/display.py), [màn hình chỉnh sửa](src/ui/screens.py) | Vinh |
| [src/games/](src/games/) | [Vượt chướng ngại vật](src/games/obstacle_course.py) | Vinh |
| [src/games/](src/games/) | [Đập chuột](src/games/whack_a_mole.py) | Trí |
| [src/](src/) | [Ứng dụng](src/app.py), [nguồn điều khiển](src/sources.py), [nhân vật mẫu](src/samples.py), [gợi ý khớp](src/rigging/auto_joints.py), [ánh xạ webcam](src/motion/mapping.py), [màn hình chỉnh sửa](src/ui/screens.py) | Cả nhóm |
| [tools/](tools/) | [Tạo dữ liệu mẫu](tools/make_samples.py), [chạy thực nghiệm](tools/run_experiments.py) | Cả nhóm |

## Dữ liệu và kết quả

Dùng các đường dẫn trong [src/paths.py](src/paths.py) để mở dữ liệu độc lập với thư mục đang chạy Python.

| Vị trí | Dữ liệu |
| --- | --- |
| [drawings/](assets/samples/drawings/) | Hình vẽ đầu vào dùng chung |
| [characters/](assets/samples/characters/) | Nhân vật mẫu đã tách nền, bộ phận, mặt nạ và thông tin khớp |
| [motions/](assets/samples/motions/) | Chuỗi tư thế mẫu để kiểm tra khi chưa bật webcam |
| [backgrounds/](assets/backgrounds/) và [games/](assets/games/) | Nền ảo và tài nguyên riêng của từng trò chơi |
| `assets/models/` | Tệp mô hình MediaPipe tải riêng, Git bỏ qua |
| `assets/private/` | Ảnh và video cá nhân, chỉ lưu trên máy |
| `outputs/masks/`, `outputs/frames/`, `outputs/previews/` | Mặt nạ, khung hình và bản xem thử tạm thời, được Git bỏ qua |
| [docs/experiments/](docs/experiments/) | Minh chứng đã chọn và ghi chép từng lần thử |

## Báo cáo

- [Report.md](docs/report/Report.md) là bản nguồn để cập nhật nội dung.
- [Report_from_md.docx](docs/report/Report_from_md.docx) là bản Word xuất từ Markdown.
- [Report.docx](docs/report/Report.docx) là bản Word gốc cần giữ nguyên.
