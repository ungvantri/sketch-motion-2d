# SketchMotion

[Chạy thử](#chay-thu) · [Sơ đồ thư mục](#thu-muc) · [Tìm tệp cần sửa](#tim-tep) · [Báo cáo kỹ thuật](docs/report/bao_cao_nguyen_quang_vinh.md#ma-nguon)

**Đồ án Xử lý ảnh số, Nhóm 6**  
Ứng dụng xử lý ảnh số trong hoạt họa hình vẽ 2D theo chuyển động người dùng thời gian thực.

SketchMotion cho phép vẽ hoặc mở nhân vật, sửa mặt nạ, kéo khớp, xem chuyển động và chơi hai trò bằng chuột, động tác mẫu hoặc webcam. [Kết quả kiểm thử](docs/experiments/ket_qua_tong_hop.json) và [minh chứng tách nền, sửa mặt nạ và né vật cản](docs/experiments/2026-12-20/mask_and_collision/ket_qua.md) dùng ảnh mẫu, ảnh giấy mô phỏng và sự kiện PyGame tự động. **Chưa kiểm chứng với webcam và ảnh giấy thật.**

![Màn hình chọn nhân vật](docs/experiments/2026-12-20/editor_and_webcam/welcome.png)

**Trên Windows**, nhấp đúp [SketchMotion.cmd](SketchMotion.cmd) để mở ứng dụng bằng Python trong `.venv` nếu có. Có thể thả một tệp ảnh trực tiếp lên biểu tượng này. Xem [ảnh các bước và kết quả kiểm tra](docs/experiments/2026-12-20/editor_and_webcam/ket_qua.md).

<a id="chay-thu"></a>

## Chạy thử

```bash
python -m pip install -r requirements.txt
python -m tools.download_models             # tải một lần, kiểm tra SHA-256 nếu đã có
python -m tools.make_samples                 # tạo dữ liệu mẫu trong assets/samples/
python main.py --sample                      # mở thẳng sân khấu với Mochi
python main.py                               # vẽ nhân vật -> sửa mặt nạ -> chỉnh khớp -> chơi
python main.py --image anh.jpg --photo       # ảnh chụp hình vẽ có bóng đổ
python main.py --sample --mode obstacle      # né bằng phím trái và phải
python main.py --image assets/samples/drawings/sample_paper_photo.jpg --photo --export outputs/nhan_vat
python main.py --sample --auto 600 --mode whack   # chạy không cửa sổ với người chơi tự động
python -m pytest tests                       # chạy toàn bộ kiểm thử
python -m tools.capture_studio               # chụp các màn hình vào outputs/studio/
python -m tools.run_experiments              # đo lại các thực nghiệm, ghi vào docs/experiments/
python -m tools.run_mask_and_collision_checks  # kiểm tra mặt nạ và va chạm
```

Trên Windows, nếu dùng môi trường ảo đã cài trong thư mục dự án, thay `python` bằng `.\.venv\Scripts\python.exe`.

| Màn hình | Thao tác |
| --- | --- |
| Nhân vật | Chọn **Vẽ trực tiếp**, **Mở hình vẽ** (`O`), **Mở ảnh chụp bản vẽ** (`P`) hoặc **Dùng mẫu Mochi** (`M`). Bạn cũng có thể bấm lên hình mèo Mochi để mở mẫu. Có thể kéo ảnh vào cửa sổ. Hộp chọn tệp cần Tk. |
| Vẽ | Chọn một trong 12 màu, kéo thanh cỡ cọ hoặc lăn chuột. Chuột phải tẩy nhanh. `Z` và `Y` hoàn tác và làm lại. `C` xóa bản vẽ. |
| Tách nền | Tô hoặc xóa mặt nạ. Dùng `Tab` so sánh với ảnh gốc và ảnh sau lọc nếu có. `-` và `+` thay đổi tỷ lệ xem. Bấm **Tự nhận khớp** để phân tích ảnh. |
| Khung xương | Xem phương pháp đã dùng, rê chuột xem tên khớp. Kiểm tra các điểm cam và kéo để chỉnh. `R` đặt lại, `H` ẩn hoặc hiện xương. |
| Sân khấu | `1` xem thử, `2` đập chuột, `3` né vật cản. `Tab` đổi nguồn. Khi dùng chuột, phím trái và phải dịch nhân vật. Chọn phông thung lũng ban ngày, hoàng hôn hoặc đêm trăng. `Space` tạm dừng hoặc tiếp tục. **Sửa khớp** giữ ảnh, mặt nạ và lựa chọn sân khấu, lượt chơi bắt đầu lại. |

Dùng `Enter` để sang bước tiếp theo, `Backspace` để quay lại, `F1` để xem trợ giúp và `Esc` để thoát. Bấm **Trang chủ**, logo SketchMotion hoặc phím `Home` để quay về màn hình chọn nhân vật. Khi [tạm dừng](docs/experiments/2026-12-20/editor_and_webcam/paused.png), chọn **Trang chủ** để kết thúc lượt chơi hoặc **Tiếp tục** để chơi tiếp. Về trang chủ từ sân khấu sẽ bỏ các chỉnh sửa chưa xuất.

[Vùng vẽ](docs/experiments/2026-12-20/editor_and_webcam/drawing.png) · [Tách nền](docs/experiments/2026-12-20/editor_and_webcam/mask.png) · [Sửa khớp](docs/experiments/2026-12-20/editor_and_webcam/skeleton.png) · [Sân khấu](docs/experiments/2026-12-20/editor_and_webcam/stage.png)

## Nhận khớp trên máy

[Tra cứu từng thư mục và tệp nguồn](docs/report/bao_cao_nguyen_quang_vinh.md#ma-nguon) · [Thử mô hình và đọc kết quả JSON](docs/report/bao_cao_nguyen_quang_vinh.md#chay-thu)

| Muốn kiểm tra | Tệp mô hình | Mã xử lý |
| --- | --- | --- |
| Khớp trên hình vẽ | `assets/models/rtmpose-m.onnx` | [RTMPose-M](src/rigging/pose_model.py) lấy 12 trong 17 mốc. Ứng dụng tính thêm 3 điểm để tạo 15 khớp và [10 xương](src/rigging/skeleton.py). |
| Tư thế người qua webcam | `assets/models/pose_landmarker_lite.task` | [MediaPipe Pose Landmarker Lite](src/motion/tracking.py) trả 33 mốc. [WebcamSource](src/app/control_sources.py) chọn tối đa 17 mốc để [vẽ lên video](src/ui/webcam.py), trong đó 8 mốc dùng để [điều khiển tay, thân và hông](src/motion/mapping.py). |

- **Ảnh tĩnh** dùng [RTMPose-M](https://github.com/open-mmlab/mmpose/blob/main/configs/body_2d_keypoint/rtmpose/README.md) qua ONNX Runtime trên CPU. Nên chọn ảnh một nhân vật toàn thân, tương phản với nền. Hệ thống lấy 12 điểm tay và chân, tính thêm hông giữa, cổ và đỉnh đầu cho 10 xương. Xem [mã nhận diện](src/rigging/pose_model.py).
- **Khi khó nhận diện**, ứng dụng hiển thị nguồn **Mặt nạ** hoặc **Khung mẫu** để người dùng chỉnh tay. Mochi dùng bộ khớp và các lớp vẽ sẵn. Muốn thử mô hình trên hình riêng, chọn **Mở hình vẽ**.
- **Webcam** dùng [MediaPipe Pose Landmarker Lite](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker/python). Chọn nguồn Webcam hoặc chạy `python main.py --sample --source webcam`. Camera chỉ mở khi chọn nguồn này. [Góc trên bên phải](docs/experiments/2026-12-20/editor_and_webcam/webcam_simulated.png) hiển thị ảnh lật gương và xương theo tư thế của bạn. Nếu chưa rõ tư thế, hãy lùi lại để camera thấy đủ tay chân. Phím cách dừng cả chuyển động lẫn hình xem trước. Đổi sang Chuột hoặc Mẫu để tắt camera. Nếu mở thất bại, ứng dụng thông báo và chuyển về chuột.
- [Trình tải mô hình](tools/download_models.py) lấy trọng số từ OpenMMLab và Google, lưu trong `assets/models/`. Sau khi tải, cả hai nhánh chạy tại máy, không gửi ảnh đi. Dựng lại minh họa chỉ cần cài thêm `resvg-py` rồi chạy `python -m tools.make_art`. Phông [Be Vietnam Pro](https://fonts.google.com/specimen/Be+Vietnam+Pro) kèm [giấy phép OFL](assets/ui/fonts/OFL-BeVietnamPro.txt).

**Luật thử nghiệm CN08.** Vật cản màu cam 60 × 60 px xuất hiện mỗi 50 khung và rơi 5 px/khung. Chạm vùng alpha lớn hơn 10/255 làm vật đổi đỏ và ghi một va chạm. Vật qua đáy nhân vật mà chưa chạm được cộng một điểm. Cùng một vật không ghi điểm hai lần. Nhóm cần xác nhận luật và ngưỡng trước khi chốt.

<a id="ban-giao"></a>

## Dữ liệu nhân vật sau khi xuất

Chạy `python main.py --export outputs/nhan_vat` để lưu sau khi xác nhận khớp. Với `--auto` hoặc `--sample`, dữ liệu được lưu ngay sau khi gợi ý khớp. Dùng thư mục riêng cho từng lần xuất vì tên tệp cố định. `--save` chỉ định nơi lưu khung hình tự động.

| Tệp hoặc thuộc tính | Quy ước |
| --- | --- |
| `character_original.png`, `character_cleaned.png` | Ảnh nguồn đã giải mã ở kích thước gốc và ảnh phân tích trên khung 400 × 500 px. Tệp nguồn trên đĩa giữ nguyên. |
| [Mặt nạ mẫu](assets/samples/characters/sample_character_mask.png) | `character_mask.png` có dạng (500, 400) uint8. 0 là nền, 255 là vùng giữ lại. |
| [RGBA mẫu](assets/samples/characters/sample_character_rgba.png) | `character_rgba.png` lưu ảnh màu với alpha đã nhân mặt nạ. `PreparedImage.rgba` và `cut_parts` dùng RGBA uint8 (500, 400, 4). OpenCV đọc PNG thành BGRA với `IMREAD_UNCHANGED`. |
| [Phép đổi mẫu](assets/samples/characters/sample_character_transform.json) | `character_transform.json` lưu kích thước theo thứ tự rộng, cao, vùng nội dung (x, y, rộng, cao), hệ số s và độ dời dx, dy. Từ nguồn đến ảnh làm việc dùng (s·x + dx, s·y + dy). Lề không nhận nét tô. Khi xuất qua main.py, `joint_estimation` ghi nguồn gợi ý, khớp ban đầu cần kiểm tra và khớp đã sửa. |
| [Khớp mẫu](assets/samples/characters/sample_character_joints.json) | `character_joints.json` chứa 15 cặp (x, y) theo pixel ảnh làm việc. Nhìn chính diện, bên trái cơ thể nằm bên phải ảnh (khóa cũ `_r`), bên phải cơ thể ở bên trái ảnh (`_l`). Tệp phép đổi ghi rõ ánh xạ này. |
| `App.step` | Cảnh 800 × 600 px, gốc trên trái, x sang phải, y xuống. Khung BGR uint8, `last_alpha`, `last_box`, `joints` và điểm cùng lượt. Hộp bao là `None` khi không có vùng hợp lệ. Khớp webcam thiếu dùng `None`, không gán (0, 0). |

Sửa mặt nạ trước khi dựng xương sẽ cập nhật gợi ý khớp. Khi tích hợp sau khi dựng xương, gọi `app.update_mask(mask)` để cắt lại ảnh con từ màu gốc. [Quy trình](src/preprocessing/pipeline.py) giữ ảnh nguồn độc lập với ảnh dùng để tách nền.

<a id="thu-muc"></a>

## Sơ đồ thư mục

Mở thư mục có `main.py` và `SketchMotion.cmd`. Nếu mới đọc mã, hãy bắt đầu ở [main.py](main.py), sau đó xem [cách chuẩn bị nhân vật](src/app/character_setup.py) và [cách vẽ một khung hình](src/app/stage.py).

```text
SketchMotion/
├── main.py                Chạy ứng dụng và chọn chế độ
├── SketchMotion.cmd        Mở trên Windows, có thể thả ảnh vào đây
├── run_demo.py             Xuất ảnh minh họa các bước xử lý
├── requirements.txt        Thư viện Python cần cài
├── src/                    Mã chạy ứng dụng
│   ├── app/                Chuẩn bị nhân vật, chọn nguồn, chạy sân khấu
│   ├── preprocessing/      Đọc ảnh, lọc nhiễu, tách nền
│   ├── rigging/            Tìm khớp trên hình vẽ và chia bộ phận
│   ├── motion/             Theo dõi người, tính góc và phát động tác
│   ├── warping/            Xoay, dịch và nội suy từng bộ phận
│   ├── compositing/        Làm mềm viền và ghép các lớp ảnh
│   ├── ui/                 Màn hình, nút bấm, khung webcam
│   ├── games/              Luật chơi, va chạm và điểm số
│   ├── paths.py            Đường dẫn đến tài nguyên và kết quả
│   └── samples.py          Nạp Mochi và tạo hình mẫu để thử
├── assets/                 Tệp được ứng dụng đọc khi chạy
│   ├── samples/            Hình vẽ, nhân vật và động tác mẫu
│   ├── models/             Hai mô hình tải riêng trên máy
│   ├── ui/                 Bìa, logo, phông chữ và biểu tượng
│   ├── backgrounds/        Phông nền sân khấu
│   ├── games/              Hình của từng trò chơi
│   └── private/            Ảnh và video cá nhân trên máy
├── tools/                  Lệnh tải mô hình, tạo mẫu, đo kết quả
│   └── art/                Mã vẽ Mochi, phong cảnh và biểu tượng
├── tests/                  Kiểm thử từng phần và kiểm thử tích hợp
├── pytest.ini              Giới hạn phạm vi tìm kiểm thử trong tests/
├── tasks/                  Phân công của từng thành viên
├── docs/
│   ├── report/             Báo cáo nhóm và báo cáo cá nhân
│   └── experiments/        Minh chứng theo ngày rồi theo ca kiểm tra
└── outputs/                Ảnh và dữ liệu tạm khi chạy trên máy
```

Ví dụ, muốn đổi **hình vật cản**, mở [ảnh trong assets/games](assets/games/obstacle_course/). Muốn đổi **cách tính va chạm**, mở [mã trong src/games](src/games/obstacle_course.py). Muốn xem **kết quả né thử**, mở [minh chứng KT08](docs/experiments/2026-12-20/mask_and_collision/ket_qua.md).

## Bắt đầu làm việc

1. Nếu máy có bộ hướng dẫn cục bộ, đọc `support/agent.md` rồi `support/TAI_LIEU.md` trước khi làm việc. Git không phân phối các tệp này.
2. Mở thư mục gốc của dự án trong VS Code. Trên máy mới, chạy `python -m src.paths` tại đây để tạo các thư mục cục bộ. Có thể chạy lại mà vẫn giữ các tệp đã có.
3. Mở checklist của mình và đối chiếu với [yêu cầu chức năng](docs/report/Report.md#bang-11) cùng [dữ liệu cần bàn giao](docs/report/Report.md#bang-32).
4. Chọn [ca kiểm tra](tests/README.md) trước khi triển khai. Khi có kết quả, ghi lại theo [mẫu thực nghiệm](docs/experiments/README.md).

Xem [phân công theo thành viên, mã nguồn và ca kiểm tra](tasks/README.md).

<a id="tim-tep"></a>

## Muốn sửa gì thì mở tệp nào?

| Việc cần làm | Tệp nên mở trước |
| --- | --- |
| Đổi thứ tự các bước chọn ảnh, tách nền và kéo khớp | [src/app/character_setup.py](src/app/character_setup.py) |
| Đổi cách chọn chuột, động tác mẫu hoặc webcam | [src/app/control_sources.py](src/app/control_sources.py) |
| Xem cách ghép khung hình với trò chơi | [src/app/stage.py](src/app/stage.py) · `App.step()` |
| Sửa khớp trên ảnh vẽ | [RTMPose](src/rigging/pose_model.py) · [gợi ý từ mặt nạ](src/rigging/auto_joints.py) |
| Sửa cách nhận tư thế người và ánh xạ sang nhân vật | [MediaPipe](src/motion/tracking.py) · [đổi mốc thành góc](src/motion/mapping.py) |
| Đổi vị trí khung camera hoặc màu khớp | [src/ui/webcam.py](src/ui/webcam.py) |
| Thay ảnh mẫu, biểu tượng hay phông nền | [Đường dẫn tài nguyên](src/paths.py) · [mã vẽ](tools/art/) · [tạo lại PNG](tools/make_art.py) |

## Dữ liệu và kết quả

Dùng các đường dẫn trong [src/paths.py](src/paths.py) để mở dữ liệu độc lập với thư mục đang chạy Python.

| Vị trí | Dữ liệu |
| --- | --- |
| [drawings/](assets/samples/drawings/) | Hình vẽ đầu vào dùng chung |
| [characters/](assets/samples/characters/) | Nhân vật mẫu đã tách nền, bộ phận, mặt nạ và thông tin khớp |
| [motions/](assets/samples/motions/) | Chuỗi tư thế mẫu để kiểm tra khi chưa bật webcam |
| [backgrounds/](assets/backgrounds/) và [games/](assets/games/) | Nền ảo và tài nguyên riêng của từng trò chơi |
| `assets/models/` | Trọng số RTMPose-M và MediaPipe Lite tải riêng, Git bỏ qua |
| `assets/private/` | Ảnh và video cá nhân, chỉ lưu trên máy |
| `outputs/masks/`, `outputs/frames/`, `outputs/previews/` | Mặt nạ, khung hình và bản xem thử tạm thời, được Git bỏ qua |
| [docs/experiments/](docs/experiments/) | Minh chứng đã chọn và ghi chép từng lần thử |

## Báo cáo

- [Báo cáo kỹ thuật về nhận khớp và cấu trúc mã nguồn](docs/report/bao_cao_nguyen_quang_vinh.md) giải thích hai mô hình, luồng từ khớp đến chuyển động và vai trò của từng tệp nguồn.
- [Report.md](docs/report/Report.md) là bản nguồn để cập nhật nội dung.
- [Nhật ký dọn dự án](docs/report/nhat_ky_don_dep.md) ghi các tệp đã xóa và lý do.
- [Report.docx](docs/report/Report.docx) là bản Word gốc cần giữ nguyên.
