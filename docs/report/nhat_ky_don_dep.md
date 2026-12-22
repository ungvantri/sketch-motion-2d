# Nhật ký dọn SketchMotion

## Lần đầu · 21/12/2026

Đợt dọn đầu thực hiện trên nhánh cục bộ `refactor/project-structure`. Đường dẫn tính từ [thư mục gốc](../../README.md#thu-muc). Các tệp được đổi tên hoặc chuyển chỗ được liệt kê riêng ở cuối.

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
| `tests/helpers.py` | Nhập lại ảnh mẫu và tọa độ khớp để các bài kiểm thử dùng tên cũ. | Dữ liệu thử hiện ở [tools/sample_drawings.py](../../tools/sample_drawings.py) và [mask_pose.py](../../src/rigging/mask_pose.py). |
| `assets/ui/fonts/Nunito-550.ttf`, `Nunito-750.ttf`, `Nunito-950.ttf`, `OFL.txt` | Ba độ đậm và giấy phép đi kèm phông Nunito. | [Giao diện](../../src/ui/studio.py) dùng Be Vietnam Pro. Giữ đủ phông đang dùng và [giấy phép tương ứng](../../assets/ui/fonts/OFL-BeVietnamPro.txt). |
| `assets/ui/icons/chevron.png`, `enter.png`, `info.png`, `spark.png`, `upload.png` | Năm biểu tượng mũi tên, Enter, thông tin, trang trí và tải lên. | Không có màn hình nào gọi chúng. Đã bỏ năm nét vẽ tương ứng khỏi [trình tạo biểu tượng](../../tools/art/ui_icons.py) để tránh tạo lại. |
| `docs/report/report_md.docx` | Bản xuất từ Markdown trước khi cập nhật nội dung. | Đã cũ. Giữ [bản nguồn](Report.md) và [bản Word gốc](Report.docx). Bản xuất cũ còn trong lịch sử Git ở commit `3049e8f`. |

Lần đầu giữ `src/app/__init__.py` vì tệp này xuất `App`, các chế độ và hai hàm chạy. Đợt tổ chức theo nghiệp vụ đã chuyển sang nhập trực tiếp từng hàm và bỏ tệp này.

### Tệp giữ chỗ

Đã bỏ bảy tệp `.gitkeep` ở các thư mục đã có dữ liệu.

| Thư mục | Dữ liệu đã có |
| --- | --- |
| `assets/backgrounds/` | Phông sân khấu |
| `assets/games/obstacle_course/`, `assets/games/whack_a_mole/` | Hình vật cản, trạng thái va chạm và mục tiêu |
| `assets/samples/characters/`, `assets/samples/drawings/`, `assets/samples/motions/` | Nhân vật, ảnh đầu vào và động tác mẫu |
| `assets/models/` | Hai trọng số tải riêng trên máy. [Trình tải](../../tools/download_models.py) tự tạo thư mục khi cần. |

Đã đặt `.gitkeep` vào bốn thư mục trống là `assets/private/`, `outputs/frames/`, `outputs/masks/` và `outputs/previews/`. Quy tắc này đã được cập nhật ở lần thứ hai. Dữ liệu cá nhân và kết quả chạy vẫn ở máy.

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

**Đã giữ `outputs/drag_test/`** vì tệp tọa độ có chỉnh sửa thủ công ở cổ tay. Lần đầu cũng giữ ảnh nguồn trên máy, môi trường Python, mô hình, bản clone độc lập và lịch sử Git.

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
| `src/app.py`, `src/sources.py` và phần chuẩn bị ảnh trong `main.py` | [Sân khấu](../../src/stage/session.py), [nguồn điều khiển](../../src/motion/), [chuẩn bị nhân vật](../../src/character/project.py) |
| `tests/integration/test_vinh.py` | Giữ đủ 11 hàm kiểm thử trong [mặt nạ](../../tests/editor/test_mask_editing.py), [va chạm](../../tests/games/test_obstacle_collisions.py), [màn hình](../../tests/editor/test_character_screens.py), [điều khiển sân khấu](../../tests/stage/test_navigation.py) và [tham số khởi chạy](../../tests/stage/test_cli.py). |
| `tools/run_vinh_experiments.py` | [Kiểm tra mặt nạ và va chạm](../../tools/experiments/mask_and_collision.py). Chạy `python -m tools.experiments.mask_and_collision`. |
| Các thư mục minh chứng đặt theo người thực hiện hoặc mã ca | [Nhóm theo ngày và chức năng](../experiments/README.md). Giữ mã KT01–KT08 trong tài liệu để đối chiếu. |
| Hình trò chơi, ảnh Mochi và mã sinh hình | [Tài nguyên trò chơi](../../assets/games/), [nhân vật mẫu](../../assets/characters/), [mã vẽ](../../tools/art/). |

## 5. Xác minh

Trên máy có đủ mô hình, 104/104 kiểm thử đạt. Trong bản sao không có trọng số, 103 kiểm thử đạt và một ca tự bỏ qua vì cần RTMPose. Đã chạy lại ba chế độ sân khấu, công cụ sinh ảnh, chụp giao diện và hai lệnh thực nghiệm trong bản sao tạm.


## Lần thứ hai · Tổ chức theo nghiệp vụ

Mốc trước khi đổi là `5d662eb`. [Sơ đồ hiện tại](../../README.md#thu-muc) và [bảng tra từng tệp](bao_cao_nguyen_quang_vinh.md#ma-nguon) dùng các đường dẫn mới.

### Những mục đã đưa ra khỏi thư mục làm việc

| Mục cũ | Nội dung và tác dụng | Cách xử lý |
| --- | --- | --- |
| `sketch-motion-2d/` trên máy | Bản clone riêng ở commit đầu `e9f10ba`, có cả `.git/`, mã, tài nguyên, tài liệu và kiểm thử. Khi mở VS Code sẽ thấy hai cây mã. | Chuyển nguyên bản sang thư mục cùng cấp `sketch-motion-2d-backup-e9f10ba/`. Đủ 137 tệp kể cả dữ liệu Git. Đã kiểm tra `git fsck` và trạng thái sạch. Bản này vốn không thuộc Git của dự án chính. |
| Ảnh tham khảo ở thư mục gốc | Ảnh WebP cá nhân trên máy, không được ứng dụng tham chiếu. | Chuyển vào `assets/private/`, giữ nguyên ảnh và loại khỏi Git. |
| `assets/private/.gitkeep` | Từng giữ thư mục dành cho ảnh riêng trên Git. | Bỏ vì thư mục đã có dữ liệu cục bộ. [src/paths.py](../../src/paths.py) tạo thư mục khi chạy trên máy mới. Giữ ba tệp giữ chỗ ở các thư mục kết quả trống. |
| `src/app/__init__.py` | Nhập lại các tên đã có trong mô-đun chạy sân khấu. | Bỏ khi các bên gọi trực tiếp [session](../../src/stage/session.py), [playback](../../src/stage/playback.py) và [headless](../../src/stage/headless.py). |
| `make_background()` trong `src/samples.py` | Tạo nền chuyển sắc đơn giản bằng NumPy. | Không còn nơi gọi. Sân khấu dùng [các phông PNG](../../assets/backgrounds/). |
| `run_drawing_screen()` và `run_input_screen()` | Hai hàm chỉ chuyển tiếp kết quả từ màn hình chọn ảnh và bỏ bớt thông tin nguồn. | Dùng trực tiếp [choose_character()](../../src/editor/character_input.py) và kiểm tra cả loại nguồn ảnh. |

### Chức năng đã chuyển

| Vị trí cũ | Vị trí hiện tại |
| --- | --- |
| `src/preprocessing/`, `src/app/character_setup.py` | [character/](../../src/character/) chuẩn bị dữ liệu. [editor/workflow.py](../../src/editor/workflow.py) chuyển màn hình. |
| `src/ui/screens.py`, `src/ui/editor.py` | [editor/](../../src/editor/) chia thành chọn ảnh, sửa mặt nạ, kéo khớp, vùng vẽ và công cụ chung. |
| `src/rigging/pose_model.py`, `auto_joints.py`, `parts.py`, `src/compositing/joints.py` | [rigging/](../../src/rigging/) chứa riêng nhận khớp ảnh, nhận khớp từ mặt nạ, cây xương và cắt bộ phận. |
| `src/app/control_sources.py`, `src/motion/` | [motion/](../../src/motion/) tách chuột, mẫu và webcam. Người chơi tự động nằm trong [games/](../../src/games/autoplayer.py). |
| `src/warping/`, `src/compositing/layers.py`, `src/ui/scenery.py` | [rendering/](../../src/rendering/) xử lý xoay, nội suy, ghép ảnh và phông. |
| `src/app/stage.py`, `src/ui/playback.py` và `src/ui/webcam.py` | [stage/](../../src/stage/) chạy từng khung, cửa sổ, webcam xem trước và chế độ tự động. [games/](../../src/games/) giữ luật điểm và lịch sinh vật cản. |
| `src/samples.py`, `assets/samples/characters/`, `assets/samples/motions/` | [Mochi](../../src/character/mochi.py), [nhân vật](../../assets/characters/), [động tác](../../assets/motions/), [ảnh mô phỏng](../../tools/sample_drawings.py) và [kết quả đối chiếu](../../assets/samples/expected/). |
| `run_demo.py`, `tools/make_art.py`, các công cụ chụp và đo ở gốc `tools/` | [Demo](../../tools/demo.py), [tạo tài nguyên](../../tools/art/generate.py), [thực nghiệm](../../tools/experiments/). Lệnh mới ở [README](../../README.md#chay-thu). |
| `tests/unit/`, `tests/integration/` | [tests/](../../tests/README.md) nhóm theo nghiệp vụ. Giữ các ca cũ và bổ sung kiểm tra khởi chạy, đổi chế độ, đặt lại lượt và chấm điểm hai tay. |

### Kiểm tra sau khi chuyển

- Môi trường có đủ hai mô hình chạy đạt 108 kiểm thử. Bản thử không có trọng số đạt 107, bỏ qua một ca chạy RTMPose.
- Đối chiếu với `5d662eb` trên cùng máy, 36 tệp PNG và JSON trùng từng byte. Các lượt chạy gồm xem thử, đập chuột, né vật cản, nhận khớp Mochi qua RTMPose và xử lý ảnh giấy mô phỏng.
- Chạy công cụ tạo ảnh mẫu, chụp giao diện, dựng lại tài nguyên, đo mặt nạ, va chạm và thực nghiệm tổng hợp trong thư mục tạm. Không ghi đè số liệu lịch sử.
- Chưa kiểm tra webcam vật lý hoặc ảnh giấy thật trong lần này.


## Lần thứ ba · 22/12/2026

| Mục đã dọn | Nội dung và tác dụng cũ | Lý do và phần thay thế |
| --- | --- | --- |
| `outputs/frames/.gitkeep`, `outputs/masks/.gitkeep` và hai thư mục chứa chúng | Giữ hai thư mục rỗng dự kiến lưu khung hình và mặt nạ. | Không có luồng nào ghi vào hai đường dẫn này. Bỏ cả hằng số và quy tắc tạo thư mục. `--save` và `--export` tự tạo đường dẫn đích. `outputs/previews/.gitkeep` vẫn giữ thư mục xem trước trống. |
| `clamp()` trong `src/motion/kinematics.py` | Hàm giới hạn giá trị giữa hai biên. | Không có nơi gọi. Phép giới hạn góc được thực hiện tại [pose_mapping.py](../../src/motion/pose_mapping.py). |
| `hand_tip()` trong `src/games/whack_a_mole.py` | Ước lượng đầu ngón bằng cách cộng 15 px từ cổ tay. | [hand_contact()](../../src/games/whack_a_mole.py) xét pixel trên vùng tay sau biến đổi. Không còn chấm điểm ở phần đã xóa. |
| `docs/experiments/2026-12-19/arm_rotation/xoay_lien_tiep.png` | So sánh ảnh xoay từ bản gốc với xoay lặp. | Hai tệp có cùng SHA-256. [Ghi chép ngày 19](../experiments/2026-12-19/arm_rotation/ket_qua.md) nay dùng chung [ảnh ngày 20](../experiments/2026-12-20/arm_rotation/xoay_lien_tiep.png). |
| `outputs/studio/` sinh tạm để kiểm tra | Bảy ảnh màn hình chạy thử. | Chọn hai ảnh mới cho [minh chứng lưu nhân vật](../experiments/2026-12-22/character_editor/ket_qua.md). Dọn năm ảnh tạm còn lại gồm vùng vẽ, mặt nạ, khung xương, sân khấu và tạm dừng. |
| `outputs/previews/preview_0000.png`, `preview_0003.png`, `preview_0006.png`, `preview_0009.png` | Bốn khung hình mẫu khi thử lệnh khởi động trong PowerShell. | Chuyển sang thư mục tạm `%TEMP%\sketchmotion-preview-20261222-001214` sau khi kiểm tra. |
| Các quy tắc cục bộ cũ trong `.git/info/exclude` | Ẩn bản clone cũ, ảnh tham khảo ở gốc và hướng dẫn nội bộ. | Bản clone và ảnh tham khảo đã chuyển chỗ. Các quy tắc cho hướng dẫn vẫn có trong `.gitignore`. |

Giữ bộ mô hình đã xác minh, `outputs/drag_test/`, bản Word gốc, thư viện trong môi trường Python và cấu hình công cụ trên máy. Khi kiểm tra lần cuối, `assets/private/` đang trống nên đặt lại `.gitkeep`. Git bỏ qua các tệp riêng trong đó và mọi bản lưu `.sketchmotion`. [Kết quả kiểm tra](../experiments/2026-12-22/character_editor/ket_qua.md) và [kết quả trò chơi](../experiments/2026-12-22/gameplay/ket_qua.md) được ghi riêng theo ngày.
