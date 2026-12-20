# Nhật ký dọn SketchMotion · 21/12/2026

Đợt dọn này thực hiện trên nhánh cục bộ `refactor/project-structure`. Đường dẫn tính từ [thư mục gốc](../../README.md#thu-muc). Các tệp được đổi tên hoặc chuyển chỗ được liệt kê riêng ở cuối.

| Nhóm | Số tệp đã bỏ khỏi thư mục làm việc |
| --- | ---: |
| Mã không còn cần, tệp giữ chỗ, tài nguyên và bản xuất tài liệu | 30 |
| Kết quả thử và công cụ tạm trong `outputs/` | 112 |
| Bộ nhớ đệm Python, pytest và Ruff | 125 |
| **Tổng** | **267** |

## 1. Mã nguồn và tài nguyên

| Đường dẫn trước khi dọn | Nội dung và công dụng | Lý do bỏ |
| --- | --- | --- |
| `src/__init__.py`, `tests/__init__.py`, `tools/art/__init__.py` | Ba lời giới thiệu chung cho mã nguồn, kiểm thử và công cụ vẽ. | Không có lệnh khởi tạo hoặc khai báo dùng chung. |
| `src/compositing/`, `src/games/`, `src/motion/`, `src/preprocessing/`, `src/rigging/`, `src/ui/`, `src/warping/` | Mỗi thư mục có một `__init__.py` chỉ mô tả công việc của mô-đun. | Bỏ bảy tệp mô tả. Mã xử lý vẫn ở các thư mục này. Phân công nằm trong [tasks](../../tasks/README.md). |
| `tests/unit/__init__.py`, `tests/integration/__init__.py` | Mô tả hai nhóm kiểm thử. | [Hướng dẫn kiểm thử](../../tests/README.md) đã giải thích mục đích từng nhóm. |
| `tests/helpers.py` | Nhập lại ảnh mẫu và tọa độ khớp để các bài kiểm thử dùng tên cũ. | Bốn tệp kiểm thử nay nhập trực tiếp từ [src/samples.py](../../src/samples.py). |
| `assets/ui/fonts/Nunito-550.ttf`, `Nunito-750.ttf`, `Nunito-950.ttf`, `OFL.txt` | Ba độ đậm và giấy phép đi kèm phông Nunito. | [Giao diện](../../src/ui/studio.py) dùng Be Vietnam Pro. Giữ đủ phông đang dùng và [giấy phép tương ứng](../../assets/ui/fonts/OFL-BeVietnamPro.txt). |
| `assets/ui/icons/chevron.png`, `enter.png`, `info.png`, `spark.png`, `upload.png` | Năm biểu tượng mũi tên, Enter, thông tin, trang trí và tải lên. | Không có màn hình nào gọi chúng. Đã bỏ năm nét vẽ tương ứng khỏi [trình tạo biểu tượng](../../tools/art/ui_icons.py) để tránh tạo lại. |
| `docs/report/report_md.docx` | Bản xuất từ Markdown trước khi cập nhật nội dung. | Đã cũ. Giữ [bản nguồn](Report.md) và [bản Word gốc](Report.docx). Bản xuất cũ còn trong lịch sử Git ở commit `3049e8f`. |

**Giữ [src/app/__init__.py](../../src/app/__init__.py)** vì tệp này xuất `App`, các chế độ, kích thước sân khấu và hai hàm chạy. Các tệp khác dùng được `from src.app import App` nhờ phần mã này.

### Tệp giữ chỗ

Đã bỏ bảy tệp `.gitkeep` ở các thư mục đã có dữ liệu.

| Thư mục | Dữ liệu đã có |
| --- | --- |
| `assets/backgrounds/` | Phông sân khấu |
| `assets/games/obstacle_course/`, `assets/games/whack_a_mole/` | Hình vật cản, trạng thái va chạm và mục tiêu |
| `assets/samples/characters/`, `assets/samples/drawings/`, `assets/samples/motions/` | Nhân vật, ảnh đầu vào và động tác mẫu |
| `assets/models/` | Hai trọng số tải riêng trên máy. [Trình tải](../../tools/download_models.py) tự tạo thư mục khi cần. |

Đã đặt `.gitkeep` vào bốn thư mục trống là `assets/private/`, `outputs/frames/`, `outputs/masks/` và `outputs/previews/`. [Quy tắc Git](../../.gitignore) chỉ cho phép theo dõi tệp giữ chỗ trong bốn thư mục này. Dữ liệu cá nhân và kết quả chạy vẫn ở máy.

## 2. Kết quả tạm trên máy

Đã chuyển các mục dưới đây vào Thùng rác của Windows. Các đường dẫn trong bảng tính từ `outputs/`.

| Mục | Số tệp | Nội dung, công dụng và lý do bỏ |
| --- | ---: | --- |
| `anh_thu/`, `check_oip/`, `png/` | 18 | Mỗi lần xuất gồm ảnh đã giải mã, ảnh lọc, mặt nạ, RGBA, khớp và phép đổi tọa độ. Đã đối chiếu ảnh đầu vào với ảnh còn trên máy. Đây là các lần thử xuất tự động. |
| `oip/` | 6 | Ảnh thử nhận khớp và dựng sân khấu từ WebP. Ảnh nguồn vẫn còn. |
| `previews/`, `sampletest/`, `thu_game/` | 33 | Ảnh ghép demo và các khung hình chạy thử chế độ xem, đập chuột và né vật cản. Tạo lại được từ `run_demo.py` và `main.py --auto`. Đã tạo lại thư mục `previews/` trống. |
| `studio/` | 7 | Bảy ảnh giao diện trùng từng byte với [bộ minh chứng đã lưu](../experiments/2026-12-20/editor_and_webcam/). |
| `doc-tools/` | 20 | Tệp chạy, mã thư viện và thông tin cài đặt tạm của pypandoc để thử xuất Word. Ứng dụng không dùng bộ cài này. |
| `altmask.png`, `cover_preview.png`, `draw.png`, `help.png`, `kit-t.png`, `kit.png`, `marm.png`, `mask2.png`, `oarm.png`, `opreview.png`, `otest.png`, `paint.png`, `preview_joint.png`, `preview_mask.png`, `rig2.png`, `scaled-welcome.png`, `stage.png`, `start.png`, `valley.png` | 19 | Ảnh trung gian dùng để so bố cục, tách nền, vẽ tay và kiểm tra khớp. Ứng dụng nạp tài nguyên từ `assets/`. |
| `check_test.txt`, `experiment_log.txt`, `mediapipe_log.txt`, `mediapipe_preview_test.txt`, `ui-tests.txt`, `webcam_preview_runtime.txt` | 6 | Đầu ra cũ của kiểm thử và nhật ký chạy MediaPipe. [Kết quả thực nghiệm](../experiments/README.md) đã được lưu riêng. |
| `rework_screens.py`, `rework_studio.py`, `Nunito.ttf` | 3 | Hai chương trình dùng một lần để sửa giao diện và phông thử. Không cần chạy lại để sử dụng giao diện hiện tại. |

**Giữ `outputs/drag_test/`** vì tệp tọa độ có chỉnh sửa thủ công ở cổ tay. Giữ cả ảnh nguồn trên máy, môi trường Python, mô hình, bản clone độc lập và lịch sử Git.

## 3. Bộ nhớ đệm

| Thư mục | Số tệp | Nội dung và công dụng |
| --- | ---: | --- |
| `__pycache__/` ở gốc và trong `src/`, `tests/`, `tools/` | 93 | Mã Python biên dịch sẵn, gồm cả bản của các mô-đun đã đổi tên. |
| `.pytest_cache/` | 5 | Danh sách ca kiểm thử và kết quả lỗi lần trước. |
| `.ruff_cache/` | 27 | Kết quả phân tích mã của Ruff. |

Các công cụ có thể tạo lại những thư mục này khi chạy. Git bỏ qua chúng.

## 4. Các chức năng đã chuyển chỗ

| Tên cũ | Vị trí hiện tại |
| --- | --- |
| `src/app.py`, `src/sources.py` và phần chuẩn bị ảnh trong `main.py` | [Sân khấu](../../src/app/stage.py), [nguồn điều khiển](../../src/app/control_sources.py), [chuẩn bị nhân vật](../../src/app/character_setup.py) |
| `tests/integration/test_vinh.py` | Giữ đủ 11 hàm kiểm thử trong [mặt nạ](../../tests/integration/test_mask_editing.py), [va chạm](../../tests/integration/test_obstacle_collisions.py), [màn hình](../../tests/integration/test_screens.py), [điều khiển sân khấu](../../tests/integration/test_studio.py) và [tham số khởi chạy](../../tests/integration/test_cli.py). |
| `tools/run_vinh_experiments.py` | [Kiểm tra mặt nạ và va chạm](../../tools/run_mask_and_collision_checks.py). Chạy `python -m tools.run_mask_and_collision_checks`. |
| Các thư mục minh chứng đặt theo người thực hiện hoặc mã ca | [Nhóm theo ngày và chức năng](../experiments/README.md). Giữ mã KT01–KT08 trong tài liệu để đối chiếu. |
| Hình trò chơi, ảnh Mochi và mã sinh hình | [Tài nguyên trò chơi](../../assets/games/), [nhân vật mẫu](../../assets/samples/characters/), [mã vẽ](../../tools/art/). |

## 5. Xác minh

Trên máy có đủ mô hình, 104/104 kiểm thử đạt. Trong bản sao không có trọng số, 103 kiểm thử đạt và một ca tự bỏ qua vì cần RTMPose. Đã chạy lại ba chế độ sân khấu, công cụ sinh ảnh, chụp giao diện và hai lệnh thực nghiệm trong bản sao tạm.
