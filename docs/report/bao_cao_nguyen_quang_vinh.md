# SketchMotion · Từ khớp trên hình vẽ đến chuyển động của người chơi

**Nguyễn Quang Vinh · MSSV 24110385 · Nhóm 6**

[Phân công CN01, CN02, CN06, CN08](../../tasks/01_Nguyen_Quang_Vinh.md) · [Tra cứu tệp nguồn](#ma-nguon) · [Tài nguyên và kết quả xuất](#du-lieu) · [Cách chạy hai mô hình](#chay-thu)

## Mô hình nào lấy khớp nào?

| Đối chiếu | Khớp của nhân vật trong ảnh | Khớp của người trước webcam |
| --- | --- | --- |
| Mô hình | [RTMPose-M của OpenMMLab](https://github.com/open-mmlab/mmpose/blob/main/configs/body_2d_keypoint/rtmpose/README.md), bản Body7 dùng SimCC | [MediaPipe Pose Landmarker Lite của Google](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker), bản float16 v1 |
| Tệp trên máy | `assets/models/rtmpose-m.onnx` | `assets/models/pose_landmarker_lite.task` |
| Đoạn mã chạy mô hình | [`estimate_joints()`](../../src/rigging/pose_model.py) gọi ONNX Runtime trên CPU | [`PoseTracker.read()`](../../src/motion/tracking.py) gọi `detect_for_video()` cho một người |
| Khi chạy | Khi xác nhận mặt nạ của ảnh mới hoặc sau khi sửa mặt nạ | Mỗi lần đọc khung hình khi chọn **Webcam** trên sân khấu |
| Kết quả | 17 mốc dự đoán → chọn 12 mốc cơ thể → tính thêm 3 điểm để dựng 15 khớp, 10 xương | 33 mốc cơ thể → chọn tối đa 17 mốc để vẽ lên video, trong đó 8 mốc điều khiển nhân vật |

**RTMPose xác định vị trí khớp và chiều dài các đoạn trên hình vẽ. MediaPipe cho biết người chơi đang cử động thế nào.** Ví dụ, khi người chơi giơ cẳng tay phải, chương trình lấy hướng từ khuỷu đến cổ tay người chơi, rồi xoay cẳng tay của nhân vật quanh khuỷu của chính nhân vật. Nhờ vậy, cánh tay ngắn của Mochi vẫn giữ đúng chiều dài khi người chơi đứng gần camera.

[Trình tải mô hình](../../tools/download_models.py) tải trọng số đã huấn luyện sẵn, kiểm tra SHA-256 rồi lưu vào `assets/models/`. Với RTMPose, nó lấy `end2end.onnx` từ gói ZIP của OpenMMLab. Với MediaPipe, nó lấy trực tiếp tệp `.task` từ Google. Git bỏ qua thư mục này. Cả hai mô hình chạy trên máy và không cần gửi hình vẽ hay video đi.

### 1. Từ ảnh vẽ đến 15 khớp

1. [`prepare_image()`](../../src/preprocessing/pipeline.py) giữ tỷ lệ ảnh trên khung 400 × 500 px và tạo mặt nạ. Mặt nạ là ảnh một kênh, 0 là nền và 255 là vùng giữ lại. Khi người dùng tô sửa, [`Project.detect()`](../../src/app/character_setup.py) nhận mặt nạ mới cùng ảnh màu.
2. Trong [`pose_model.py`](../../src/rigging/pose_model.py), `_pose_inputs()` đặt phần nền ngoài mặt nạ thành màu trắng. Với tranh đầu lớn, hàm thử thu nhỏ phần đầu trên bản dùng để phân tích. `_predict()` đưa vùng nhân vật về ảnh RGB rộng 192 px, cao 256 px. Đầu vào ONNX có dạng `[1, 3, 256, 192]`.
3. RTMPose cho hai dãy điểm số theo trục x và y của mỗi mốc. Mã lấy vị trí có điểm cao nhất trên từng trục, chia cho 2 rồi đảo phép co giãn và dịch ảnh. Kết quả trở về tọa độ pixel trên khung 400 × 500.
4. `_assemble()` lấy hai **vai, khuỷu tay, cổ tay, hông, gối và cổ chân**. Từ 12 mốc này và mặt nạ, hàm tính thêm tâm hông, cổ và đỉnh đầu. [`BONE_TABLE`](../../src/rigging/skeleton.py) nối chúng thành thân, đầu, bốn đoạn tay và bốn đoạn chân. Sau khi người dùng kéo chỉnh, [`App.update_mask()`](../../src/app/stage.py) tạo các lớp ảnh theo khớp đã xác nhận.

**Vì sao nút Tự nhận khớp có thể cho kết quả khác nhau?** Xem tên phương pháp trên màn hình Khung xương hoặc trường `joint_estimation.method` trong `character_transform.json`.

| Tên hiện ra | Chương trình đã làm gì? |
| --- | --- |
| `RTMPose` | Mô hình đã đưa ra tư thế hợp lệ. Điểm dưới 0,32 hoặc được dời về điểm gần nhất trên mặt nạ được đánh dấu để kiểm tra. |
| `Mặt nạ` | Khi thiếu mô hình hoặc dự đoán không đạt, [`suggest_joints()`](../../src/rigging/auto_joints.py) tìm dải tay, thân và khe chân theo hình dạng. Cách này hợp với hình chính diện dang tay. |
| `Khung mẫu` | Khi không suy ra được khớp từ mặt nạ, chương trình đặt `REST_JOINTS` vào hộp bao nhân vật để người dùng kéo sửa. |
| `Mochi` | Chọn **Dùng mẫu Mochi** hoặc `--sample` sẽ đọc `MOCHI_JOINTS` từ [`samples.py`](../../src/samples.py). Muốn kiểm tra RTMPose trên cùng hình, hãy mở [`mochi.png`](../../assets/samples/characters/mochi.png) bằng **Mở hình vẽ**. |

Các ngưỡng thử nghiệm nằm trong `_assemble()`. Chương trình loại một dự đoán nếu điểm trung bình của 12 mốc dưới 0,24, một trong bốn mốc vai và hông dưới 0,15 hoặc hình học cơ thể không hợp lệ. Mặt nạ trống cần được tô lại trước khi nhận khớp.

### 2. Từ webcam đến góc xoay của nhân vật

[`PoseTracker.read()`](../../src/motion/tracking.py) lấy ảnh BGR từ OpenCV, đổi sang RGB cho MediaPipe rồi lật gương cả ảnh hiển thị lẫn tọa độ ngang `u = 1 − x`. [`WebcamSource.get()`](../../src/app/control_sources.py) dùng kết quả của cùng một khung hình theo hai cách.

| Đích sử dụng | Mốc được lấy từ MediaPipe | Xử lý |
| --- | --- | --- |
| [Xương ở góc trên bên phải](../../src/ui/webcam.py) | 8 mốc điều khiển cùng mũi (0), ngón trỏ (19–20), gối (25–26), cổ chân (27–28) và mũi chân (31–32) | Giữ điểm trong khung có `visibility ≥ 0,5`. Tính thêm cổ từ hai vai. Nối hai đầu mút khi cả hai còn thấy rõ. Không làm mượt các điểm hiển thị để xương bám sát video. |
| [Chuyển động trên sân khấu](../../src/motion/mapping.py) | Vai (11–12), khuỷu (13–14), cổ tay (15–16) và hông (23–24) | Làm mượt với hệ số 0,5. Quy đổi chênh lệch tọa độ theo chiều rộng và chiều cao khung hình trước khi tính góc tay, độ nghiêng thân và độ dịch ngang của hông. |

**Vì sao thấy xương chân trên webcam nhưng nhân vật chưa bước theo?** Gối và cổ chân hiện chỉ dùng để vẽ khung xem trước. Bộ điều khiển truyền góc tay, góc thân và vị trí hông cho nhân vật. Chân đi theo chuyển động của thân, chưa có phép ánh xạ riêng cho từng đầu gối.

Nếu mất cổ tay, chương trình có thể giữ góc cũ tối đa 10 khung hình để hình vẽ đỡ giật. Tay thiếu dữ liệu bị loại ngay khỏi `valid_hands` nên không ghi điểm đập chuột. Khi người dùng đổi nguồn hoặc rời sân khấu, ứng dụng đóng bộ đọc camera.

### 3. Hai luồng gặp nhau ở đâu?

Trong [`playback.py`](../../src/ui/playback.py), mỗi lượt cập nhật gọi `app.step(*src.get(app, t, mouse, keys))`. Có thể lần theo một lần giơ tay phải như sau.

| Bước | Tệp và hàm | Dữ liệu truyền tiếp |
| --- | --- | --- |
| 1 | [`tracking.py`](../../src/motion/tracking.py) · `PoseTracker.read` | Vai phải (12), khuỷu phải (14), cổ tay phải (16) của người chơi sau lật gương. |
| 2 | [`mapping.py`](../../src/motion/mapping.py) · `landmarks_to_angles` | Hướng vai → khuỷu thành `upper_arm_r`, hướng khuỷu → cổ tay thành `forearm_r`. |
| 3 | [`skeleton.py`](../../src/rigging/skeleton.py) · `Skeleton.pose` | Dùng chiều dài xương của hình vẽ và góc mới để tính vị trí khớp trên sân khấu 800 × 600 px. |
| 4 | [`layers.py`](../../src/compositing/layers.py) · `render_character` | Xoay các ảnh con gốc quanh điểm neo, ghép lên nền, trả về khung BGR và mặt nạ alpha cùng thời điểm. |
| 5 | [`stage.py`](../../src/app/stage.py) · `App.step` | Đập chuột xét đầu bàn tay hợp lệ. Né vật cản xét vùng alpha của nhân vật vừa ghép. |

Trong dữ liệu nhân vật, `_l` và `_r` chỉ bên trái và phải **của ảnh ở tư thế gốc**. Khi nhìn nhân vật chính diện, tay trái của nhân vật nằm bên phải ảnh. Ở chế độ gương, tay phải của người chơi điều khiển phía `_r` trên màn hình.

<a id="ma-nguon"></a>

## Tra cứu theo thư mục và tệp

Vinh phụ trách nhập ảnh, tách nền, giao diện PyGame và trò né vật cản. Phần tích hợp nối các chức năng này với cây xương, theo dõi tư thế và ghép ảnh của nhóm. Cột **Thay đổi** đối chiếu với [bản gốc của nhóm](https://github.com/ungvantri/sketch-motion-2d/tree/e9f10bacb89bf050fc14d3060f2d36245525398f). Các đường dẫn trong bảng dùng [cấu trúc hiện tại](../../README.md#thu-muc).

[Khởi động](#tep-1) · [src/preprocessing](#tep-2) · [src/rigging](#tep-3) · [src/motion](#tep-4) · [Ghép ảnh và trò chơi](#tep-5) · [src/ui](#tep-6) · [tools](#tep-7)

<a id="tep-1"></a>

### Khởi động và điều phối

| Tệp | Thay đổi | Trách nhiệm |
| --- | --- | --- |
| [`SketchMotion.cmd`](../../SketchMotion.cmd) | Thêm mới | Gọi Python trong `.venv` nếu có. Nhận đường dẫn ảnh khi thả tệp lên biểu tượng. |
| [`requirements.txt`](../../requirements.txt) | Cập nhật | Khai báo NumPy, OpenCV, PyGame, pytest, ONNX Runtime và MediaPipe. Trọng số được tải riêng. |
| [`main.py`](../../main.py) | Cập nhật | Đọc tham số khởi chạy, chuyển giữa trình sửa và sân khấu. `_play_project()` xuất dữ liệu và tạo nguồn điều khiển. |
| [`run_demo.py`](../../run_demo.py) | Cập nhật | Chạy ví dụ với `REST_JOINTS`, ghép sáu hình minh họa vào `outputs/previews/demo.png`. |
| [`src/app/character_setup.py`](../../src/app/character_setup.py) | Tách từ `main.py` | `Project` giữ ảnh, mặt nạ, khớp và lựa chọn sân khấu. `open_character()` mở ảnh, `edit_character()` điều phối chỉnh sửa và `detect()` nhận khớp. |
| [`src/app/stage.py`](../../src/app/stage.py) | Cập nhật | `App` giữ bộ xương và các lớp ảnh. `step()` cập nhật tư thế, ghép cảnh và tính điểm. `run_headless()` chạy khi không mở cửa sổ. |
| [`src/app/control_sources.py`](../../src/app/control_sources.py) | Cập nhật | `MouseSource`, `PresetSource`, `WebcamSource` và `BotSource` cùng trả góc xương, vị trí hông và tập tay hợp lệ. |
| [`src/samples.py`](../../src/samples.py) | Cập nhật | Chứa khớp và lớp ảnh Mochi, hình người áo trắng, mặt nạ chuẩn và dữ liệu mô phỏng dùng trong kiểm thử. |
| [`src/paths.py`](../../src/paths.py) | Cập nhật | Dùng chung đường dẫn mô hình, ảnh Mochi, hình trò chơi, giao diện và thư mục thực nghiệm. Tạo thư mục dữ liệu cá nhân và kết quả chạy. |

<a id="tep-2"></a>

### [`src/preprocessing/`](../../src/preprocessing/) · Nhập ảnh và tách nền

| Tệp | Thay đổi | Trách nhiệm |
| --- | --- | --- |
| [`image_input.py`](../../src/preprocessing/image_input.py) | Cập nhật | `load_image()` đọc ảnh BGR hoặc BGRA, hỗ trợ đường dẫn tiếng Việt. `save_image()` ghi ảnh ra đĩa. |
| [`normalize.py`](../../src/preprocessing/normalize.py) | Cập nhật | Đổi kích thước giữ tỷ lệ, đổi ngược tọa độ, hiệu chỉnh độ sáng và lọc nhiễu có bảo vệ nét mảnh. |
| [`foreground.py`](../../src/preprocessing/foreground.py) | Cập nhật | Dùng alpha PNG nếu có vùng trong suốt. Với nền giấy, dùng Otsu, phép đóng và tô từ viền. `make_rgba()` kết hợp mặt nạ với alpha gốc. |
| [`pipeline.py`](../../src/preprocessing/pipeline.py) | Thêm mới | `PreparedImage` giữ riêng ảnh nguồn, ảnh làm việc, ảnh lọc và mặt nạ. `export()` ghi bốn ảnh và hai tệp JSON. |

<a id="tep-3"></a>

### [`src/rigging/`](../../src/rigging/) · Dựng xương cho nhân vật

| Tệp | Thay đổi | Trách nhiệm |
| --- | --- | --- |
| [`pose_model.py`](../../src/rigging/pose_model.py) | Thêm mới | Nạp RTMPose, chuẩn hóa đầu vào, giải mã SimCC, kiểm tra tư thế và trả `JointEstimate` gồm khớp, phương pháp, ghi chú và điểm cần kiểm tra. |
| [`auto_joints.py`](../../src/rigging/auto_joints.py) | Cập nhật | Ước lượng 15 khớp bằng hình học mặt nạ. Kiểm tra khe chân và độ rộng thân trước khi chấp nhận. |
| [`skeleton.py`](../../src/rigging/skeleton.py) | Dùng lại | `BONE_TABLE` khai báo 10 xương theo quan hệ cha con. `Skeleton.pose()` cập nhật vị trí và góc lệch so với tư thế gốc. |
| [`parts.py`](../../src/rigging/parts.py) | Cập nhật | `cut_parts()` tách ảnh RGBA thành các lớp BGRA, gán chi tiết còn sót cho xương gần nhất và lưu điểm neo cục bộ. |

<a id="tep-4"></a>

### [`src/motion/`](../../src/motion/) · Thu nhận và ánh xạ chuyển động

| Tệp | Thay đổi | Trách nhiệm |
| --- | --- | --- |
| [`tracking.py`](../../src/motion/tracking.py) | Cập nhật | Mở webcam, chạy MediaPipe, chọn mốc theo `LANDMARKS` và `PREVIEW_LANDMARKS`. `Smoother` lọc dao động và đánh dấu dữ liệu thiếu. |
| [`mapping.py`](../../src/motion/mapping.py) | Dùng lại | Đổi điểm mốc thành góc tay và thân. `RootTracker` dịch hông, `AngleHolder` giữ góc khi mất dấu, `hand_tip()` tính điểm chạm. |
| [`kinematics.py`](../../src/motion/kinematics.py) | Cập nhật | Tính góc từ vectơ pixel, động học thuận và động học nghịch hai đoạn tay. Xử lý trường hợp kéo hai khớp trùng nhau. |
| [`actions.py`](../../src/motion/actions.py) | Dùng lại | Sinh động tác vẫy tay, gập khuỷu và đọc chuỗi góc theo thời gian từ JSON. |

<a id="tep-5"></a>

### [`src/`](../../src/) · Biến đổi, ghép lớp và trò chơi

| Tệp | Thay đổi | Trách nhiệm |
| --- | --- | --- |
| [`warping/affine.py`](../../src/warping/affine.py) | Cập nhật | Tính ma trận quanh điểm neo, nhân màu với alpha trước khi nội suy và giới hạn vùng xử lý bằng `warp_part_roi()`. |
| [`warping/resampling.py`](../../src/warping/resampling.py) | Cập nhật | Bản NumPy để đối chiếu ánh xạ ngược và nội suy song tuyến tính, kể cả ở sát biên. Sân khấu dùng OpenCV trong `affine.py`. |
| [`compositing/joints.py`](../../src/compositing/joints.py) | Dùng lại | Tạo mặt nạ có hai đầu tròn và biên mềm quanh đoạn xương khi cắt ảnh con. |
| [`compositing/layers.py`](../../src/compositing/layers.py) | Cập nhật | Quy định thứ tự lớp, hòa trộn alpha, tạo mặt nạ tổng và hộp bao nhân vật. |
| [`games/obstacle_course.py`](../../src/games/obstacle_course.py) | Cập nhật | Sinh và di chuyển vật cản. Xét vùng giao có alpha trên 10/255, phân biệt va chạm với né thành công và tránh đếm lặp. |
| [`games/whack_a_mole.py`](../../src/games/whack_a_mole.py) | Dùng lại | Quản lý vị trí mục tiêu, kiểm tra điểm chạm hợp lệ, cộng điểm và đổi mục tiêu. |

<a id="tep-6"></a>

### [`src/ui/`](../../src/ui/) · Giao diện PyGame

| Tệp | Thay đổi | Trách nhiệm |
| --- | --- | --- |
| [`studio.py`](../../src/ui/studio.py) | Thêm mới | Cửa sổ, bố cục, phông chữ, biểu tượng, vùng bấm, phím tắt và quy đổi con trỏ sau khi đổi kích thước. |
| [`screens.py`](../../src/ui/screens.py) | Cập nhật | Các bước chọn và vẽ nhân vật, sửa mặt nạ, hiển thị phương pháp nhận khớp và xác nhận các điểm đã kéo. |
| [`editor.py`](../../src/ui/editor.py) | Cập nhật | `View` đổi tọa độ. `DrawingCanvas`, `MaskEditor` và `JointEditor` xử lý nét vẽ, mặt nạ và thao tác kéo khớp. |
| [`playback.py`](../../src/ui/playback.py) | Thêm mới | Vòng lặp sân khấu. Đổi nguồn, đổi trò, đổi phông, tạm dừng, về trang chủ và chuyển sang chuột khi mở webcam thất bại. |
| [`webcam.py`](../../src/ui/webcam.py) | Thêm mới | `draw_preview()` đặt video ở góc trên bên phải. `_overlay()` vẽ xương và khớp trên ảnh thu nhỏ. Muốn đổi màu hoặc kích thước khung camera, sửa tại đây. |
| [`display.py`](../../src/ui/display.py) | Cập nhật | Đổi ảnh BGR từ OpenCV sang bề mặt PyGame, hiển thị khung hình và đóng cửa sổ. |
| [`scenery.py`](../../src/ui/scenery.py) | Thêm mới | Nạp phông nền và hình mục tiêu, vật cản. Cắt phần nằm ngoài sân khấu trước khi ghép. |

<a id="tep-7"></a>

### [`tools/`](../../tools/) · Tải mô hình, tạo tài nguyên và đo kết quả

| Tệp | Thay đổi | Trách nhiệm |
| --- | --- | --- |
| [`download_models.py`](../../tools/download_models.py) | Thêm mới | Lưu URL RTMPose và mã SHA-256 của cả hai mô hình. URL MediaPipe lấy từ `MODEL_URL` trong `src/motion/tracking.py`. |
| [`make_samples.py`](../../tools/make_samples.py) | Cập nhật | Tạo ảnh giấy, ảnh nhân vật, mặt nạ, khớp mẫu và chuỗi vẫy tay trong `assets/samples/`. |
| [`make_art.py`](../../tools/make_art.py) | Thêm mới | Dùng `resvg-py` để dựng PNG từ hình vector. Các PNG đã có sẵn khi chạy ứng dụng. |
| [`art/mochi.py`](../../tools/art/mochi.py) | Thêm mới | Vẽ từng lớp cơ thể Mochi và tư thế chạy dùng trên màn hình chào. |
| [`art/sketchbook.py`](../../tools/art/sketchbook.py) | Thêm mới | Tạo logo, bìa chọn nhân vật và phong cảnh nền. |
| [`art/ui_icons.py`](../../tools/art/ui_icons.py) | Thêm mới | Khai báo nét vẽ SVG cho các biểu tượng trong giao diện. |
| [`capture_studio.py`](../../tools/capture_studio.py) | Thêm mới | Chụp màn hình PyGame vào `outputs/studio/`. `simulated_camera()` dựng ảnh xem trước bằng mốc giả lập. |
| [`run_experiments.py`](../../tools/run_experiments.py) | Cập nhật | Đo tách nền, biến đổi, ghép ảnh, làm mượt, hiệu năng và trò chơi. Ghi kết quả vào `docs/experiments/`. |
| [`run_mask_and_collision_checks.py`](../../tools/run_mask_and_collision_checks.py) | Thêm mới | Tái hiện KT01 về áo trắng, KT02 về sửa đầu ngón tay và KT08 về né vật cản. |

<a id="du-lieu"></a>

## Tài nguyên, kết quả xuất và kiểm thử

| Thư mục | Dữ liệu và nơi sử dụng |
| --- | --- |
| [`assets/ui/`](../../assets/ui/) | `cover.png`, `mark.png`, `underline.png`, [`icons/`](../../assets/ui/icons/) và [`fonts/`](../../assets/ui/fonts/) phục vụ giao diện. |
| [`assets/backgrounds/`](../../assets/backgrounds/) · [`assets/games/`](../../assets/games/) | Ba phông là `valley.png`, `sunset.png`, `galaxy.png`. [`whack_a_mole/`](../../assets/games/whack_a_mole/) chứa `mole.png`. [`obstacle_course/`](../../assets/games/obstacle_course/) chứa `box.png` và `hit.png` cho hai trạng thái vật cản. |
| [`assets/samples/characters/`](../../assets/samples/characters/) | [`mochi.png`](../../assets/samples/characters/mochi.png) là ảnh phẳng. [`mochi_layers.png`](../../assets/samples/characters/mochi_layers.png) chứa 10 lớp cho chế độ mẫu khi chưa sửa mặt nạ. |
| [`assets/samples/`](../../assets/samples/) | [`drawings/`](../../assets/samples/drawings/) chứa ảnh người áo trắng và ảnh giấy mô phỏng. [`characters/`](../../assets/samples/characters/) chứa mặt nạ, RGBA, khớp và phép đổi tọa độ mẫu. [`motions/wave_right_arm.json`](../../assets/samples/motions/wave_right_arm.json) chứa chuỗi góc vẫy tay. |
| `assets/models/` · `assets/private/` · `outputs/` | Lần lượt lưu trọng số, ảnh cá nhân và kết quả chạy cục bộ. [`.gitignore`](../../.gitignore) loại các thư mục này khỏi Git. |
| [`tasks/`](../../tasks/) · [`docs/report/`](./) | Checklist của từng thành viên và báo cáo. [`Report.md`](Report.md) là bản nguồn của nhóm. [`Report.docx`](Report.docx) là bản Word gốc. |
| [`docs/experiments/`](../experiments/) | Mỗi thư mục ghi lần chạy, tham số, ảnh và kết quả. [KT01, KT02 và KT08](../experiments/2026-12-20/mask_and_collision/ket_qua.md) kiểm tra tách nền, sửa ngón tay và né vật cản. [Ảnh giao diện](../experiments/2026-12-20/editor_and_webcam/ket_qua.md) dùng webcam mô phỏng. |

### Khi cần tìm ca kiểm thử

[`tests/unit/`](../../tests/unit/) kiểm tra từng phép tính hoặc luật chơi. [`tests/integration/`](../../tests/integration/) kiểm tra dữ liệu đi qua nhiều tệp. Kiểm thử lấy mẫu trực tiếp từ [`src/samples.py`](../../src/samples.py). [`src/app/__init__.py`](../../src/app/__init__.py) cho phép nhập `App` từ `src.app`. Các thư mục còn lại được Python nhận diện mà không cần tệp khởi tạo. Xem thêm [danh sách KT01–KT08](../../tests/README.md).

| Nội dung cần kiểm tra | Tệp kiểm thử |
| --- | --- |
| Đọc ảnh, giữ alpha, tách áo trắng và sửa mặt nạ ở tỷ lệ thu nhỏ | [test_preprocessing.py](../../tests/unit/test_preprocessing.py), [test_foreground.py](../../tests/unit/test_foreground.py), [test_mask_editing.py](../../tests/integration/test_mask_editing.py) |
| Gợi ý khớp bằng hình học, giải mã RTMPose, đổi điểm neo và ghép tư thế gốc | [test_auto_joints.py](../../tests/unit/test_auto_joints.py), [test_pose_model.py](../../tests/integration/test_pose_model.py), [test_joint_update.py](../../tests/integration/test_joint_update.py), [test_rest_pose.py](../../tests/integration/test_rest_pose.py) |
| Webcam lật gương, điểm bị che, cách đổi mốc thành góc | [test_webcam_preview.py](../../tests/integration/test_webcam_preview.py), [test_missing_wrist.py](../../tests/integration/test_missing_wrist.py), [test_mapping.py](../../tests/unit/test_mapping.py) |
| Chiều dài xương, góc xoay và nội suy ảnh | [test_kinematics.py](../../tests/unit/test_kinematics.py), [test_warping.py](../../tests/unit/test_warping.py) |
| Công cụ vẽ, xử lý con trỏ, đổi màn hình và về trang chủ | [test_editors.py](../../tests/unit/test_editors.py), [test_screens.py](../../tests/integration/test_screens.py), [test_studio.py](../../tests/integration/test_studio.py) |
| Khởi chạy, chế độ tự động và xuất nhân vật | [test_cli.py](../../tests/integration/test_cli.py) |
| Vòng lặp ứng dụng, tính điểm và va chạm | [test_app.py](../../tests/integration/test_app.py), [test_obstacle_course.py](../../tests/unit/test_obstacle_course.py), [test_whack_a_mole.py](../../tests/unit/test_whack_a_mole.py), [test_obstacle_collisions.py](../../tests/integration/test_obstacle_collisions.py) |

<a id="chay-thu"></a>

## Cách chạy và xác định mô hình thực sự đã dùng

Chạy từ thư mục có `main.py` trong môi trường Python của dự án. Lệnh tải bỏ qua các tệp đã có đúng mã SHA-256.

```bash
python -m pip install -r requirements.txt
python -m tools.download_models
python main.py --image assets/samples/characters/mochi.png --mode preview --auto 1 --export outputs/thu_khop --save outputs/thu_khop/frames
```

Lệnh cuối chạy một khung hình và ghi kết quả vào `outputs/thu_khop/`. Chọn thư mục khác nếu muốn giữ kết quả lần trước.

| Tệp | Cách đọc |
| --- | --- |
| `character_original.png` · `character_cleaned.png` | Ảnh đã giải mã ở cỡ gốc và ảnh dùng để phân tích trên khung làm việc. |
| `character_mask.png` · `character_rgba.png` | Mặt nạ nhị phân và ảnh màu có độ trong suốt sau khi áp mặt nạ. |
| `character_joints.json` | Tọa độ 15 khớp theo pixel ảnh làm việc. Gốc trên trái, x sang phải, y xuống dưới. |
| `character_transform.json` | `scale`, `dx`, `dy` đổi tọa độ nguồn sang ảnh làm việc. `joint_estimation` ghi phương pháp, các điểm cần kiểm tra ban đầu và những khớp đã kéo sửa. |

Khi chạy lệnh trên với `assets/samples/characters/mochi.png`, chương trình đã ghi kết quả sau vào trường `joint_estimation` của `character_transform.json`.

```json
{
  "method": "RTMPose",
  "initial_uncertain": ["elbow_l", "elbow_r", "wrist_l", "wrist_r"],
  "edited": []
}
```

Hai khuỷu và hai cổ tay cần người dùng xem lại. Chạy lại với `--sample` thay cho `--image assets/samples/characters/mochi.png` cho kết quả `Mochi`. Dùng `--image assets/samples/drawings/sample_character.png` cho kết quả `Mặt nạ` trên máy kiểm tra.

**Thử riêng webcam** bằng `python main.py --sample --source webcam`. Mẫu này có sẵn khớp nên có thể kiểm tra riêng chuyển động từ MediaPipe. Để dùng cả hai mô hình, chạy `python main.py --image assets/samples/characters/mochi.png --source webcam`, kiểm tra khớp trên ảnh rồi xác nhận để vào sân khấu. Chọn **Chuột** để đóng camera. Nếu thiếu tệp `.task`, tùy chọn Webcam có thể ẩn. Nếu yêu cầu mở webcam nhưng khởi tạo thất bại, ứng dụng báo lỗi và chuyển về chuột.

**Mức kiểm chứng.** Đã đối chiếu SHA-256 của cả hai tệp, chạy ONNX trên CPU và chạy MediaPipe với bộ đọc thay thế cung cấp hình người vẽ bằng mã. MediaPipe đọc được khung hình nhưng không phát hiện người trên hình vẽ đó. [Kiểm thử lớp xương trên video](../../tests/integration/test_webcam_preview.py) dùng mốc giả lập. Chưa đo độ chính xác trên người thật qua webcam hoặc ảnh chụp giấy thật. Chạy `python -m pytest tests -q` để kiểm tra lại bộ mã.
