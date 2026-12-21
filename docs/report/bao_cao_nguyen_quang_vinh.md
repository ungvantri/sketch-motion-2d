# SketchMotion · Từ khớp trên hình vẽ đến chuyển động của người chơi

**Nguyễn Quang Vinh · MSSV 24110385 · Nhóm 6**

[Phân công CN01, CN02, CN06, CN08](../../tasks/01_Nguyen_Quang_Vinh.md) · [Tra cứu tệp nguồn](#ma-nguon) · [Tài nguyên và kết quả xuất](#du-lieu) · [Cách chạy hai mô hình](#chay-thu)

## Mô hình nào lấy khớp nào?

| Đối chiếu | Khớp của nhân vật trong ảnh | Khớp của người trước webcam |
| --- | --- | --- |
| Mô hình | [RTMPose-M của OpenMMLab](https://github.com/open-mmlab/mmpose/blob/main/configs/body_2d_keypoint/rtmpose/README.md), bản Body7 dùng SimCC | [MediaPipe Pose Landmarker Lite của Google](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker), bản float16 v1 |
| Tệp trên máy | `assets/models/rtmpose-m.onnx` | `assets/models/pose_landmarker_lite.task` |
| Đoạn mã chạy mô hình | [`estimate_joints()`](../../src/rigging/image_pose.py) gọi ONNX Runtime trên CPU | [`PoseTracker.read()`](../../src/motion/webcam_tracking.py) gọi `detect_for_video()` cho một người |
| Khi chạy | Khi xác nhận mặt nạ của ảnh mới hoặc sau khi sửa mặt nạ | Mỗi lần đọc khung hình khi chọn **Webcam** trên sân khấu |
| Kết quả | 17 mốc dự đoán → chọn 12 mốc cơ thể → tính thêm 3 điểm để dựng 15 khớp, 10 xương | 33 mốc cơ thể → chọn tối đa 17 mốc để vẽ lên video, trong đó 12 mốc điều khiển nhân vật |

**RTMPose xác định vị trí khớp và chiều dài các đoạn trên hình vẽ. MediaPipe cho biết người chơi đang cử động thế nào.** Ví dụ, khi người chơi giơ cẳng tay phải, chương trình lấy hướng từ khuỷu đến cổ tay người chơi, rồi xoay cẳng tay của nhân vật quanh khuỷu của chính nhân vật. Nhờ vậy, cánh tay ngắn của Mochi vẫn giữ đúng chiều dài khi người chơi đứng gần camera.

[Trình tải mô hình](../../tools/download_models.py) tải trọng số đã huấn luyện sẵn, kiểm tra SHA-256 rồi lưu vào `assets/models/`. Với RTMPose, nó lấy `end2end.onnx` từ gói ZIP của OpenMMLab. Với MediaPipe, nó lấy trực tiếp tệp `.task` từ Google. Git bỏ qua thư mục này. Cả hai mô hình chạy trên máy và không cần gửi hình vẽ hay video đi.

### 1. Từ ảnh vẽ đến 15 khớp

1. [`prepare_image()`](../../src/character/preparation.py) giữ tỷ lệ ảnh trên khung 400 × 500 px và tạo mặt nạ. Mặt nạ là ảnh một kênh, 0 là nền và 255 là vùng giữ lại. Khi người dùng tô sửa, [`Project.detect()`](../../src/character/project.py) nhận mặt nạ mới cùng ảnh màu.
2. Trong [`image_pose.py`](../../src/rigging/image_pose.py), `_pose_inputs()` đặt phần nền ngoài mặt nạ thành màu trắng. Với tranh đầu lớn, hàm thử thu nhỏ phần đầu trên bản dùng để phân tích. `_predict()` đưa vùng nhân vật về ảnh RGB rộng 192 px, cao 256 px. Đầu vào ONNX có dạng `[1, 3, 256, 192]`.
3. RTMPose cho hai dãy điểm số theo trục x và y của mỗi mốc. Mã lấy vị trí có điểm cao nhất trên từng trục, chia cho 2 rồi đảo phép co giãn và dịch ảnh. Kết quả trở về tọa độ pixel trên khung 400 × 500.
4. `_assemble()` lấy hai **vai, khuỷu tay, cổ tay, hông, gối và cổ chân**. Từ 12 mốc này và mặt nạ, hàm tính thêm tâm hông, cổ và đỉnh đầu. [`BONE_TABLE`](../../src/rigging/skeleton.py) nối chúng thành thân, đầu, bốn đoạn tay và bốn đoạn chân. Sau khi người dùng kéo chỉnh, [`StageSession.update_mask()`](../../src/stage/session.py) tạo các lớp ảnh theo khớp đã xác nhận.

**Vì sao nút Tự nhận khớp có thể cho kết quả khác nhau?** Xem tên phương pháp trên màn hình Khung xương hoặc trường `joint_estimation.method` trong `character_transform.json`.

| Tên hiện ra | Chương trình đã làm gì? |
| --- | --- |
| `RTMPose` | Mô hình đã đưa ra tư thế hợp lệ. Điểm dưới 0,32 hoặc được dời về điểm gần nhất trên mặt nạ được đánh dấu để kiểm tra. |
| `Mặt nạ` | Khi thiếu mô hình hoặc dự đoán không đạt, [`suggest_joints()`](../../src/rigging/mask_pose.py) tìm dải tay, thân và khe chân theo hình dạng. Cách này hợp với hình chính diện dang tay. |
| `Khung mẫu` | Khi không suy ra được khớp từ mặt nạ, chương trình đặt `REST_JOINTS` vào hộp bao nhân vật để người dùng kéo sửa. |
| `Mochi` | Chọn **Dùng mẫu Mochi** hoặc `--sample` sẽ đọc `MOCHI_JOINTS` từ [`mochi.py`](../../src/character/mochi.py). Muốn kiểm tra RTMPose trên cùng hình, hãy mở [`mochi.png`](../../assets/characters/mochi.png) bằng **Mở hình vẽ**. |

Các ngưỡng thử nghiệm nằm trong `_assemble()`. Chương trình loại một dự đoán nếu điểm trung bình của 12 mốc dưới 0,24, một trong bốn mốc vai và hông dưới 0,15 hoặc hình học cơ thể không hợp lệ. Mặt nạ trống cần được tô lại trước khi nhận khớp.

### 2. Từ webcam đến góc xoay của nhân vật

[`PoseTracker.read()`](../../src/motion/webcam_tracking.py) lấy ảnh BGR từ OpenCV, đổi sang RGB cho MediaPipe rồi lật gương cả ảnh hiển thị lẫn tọa độ ngang `u = 1 − x`. [`WebcamSource.get()`](../../src/motion/webcam.py) dùng kết quả của cùng một khung hình theo hai cách.

| Đích sử dụng | Mốc được lấy từ MediaPipe | Xử lý |
| --- | --- | --- |
| [Xương ở góc trên bên phải](../../src/stage/webcam_preview.py) | 12 mốc điều khiển cùng mũi (0), ngón trỏ (19–20) và mũi chân (31–32) | Giữ điểm trong khung có `visibility ≥ 0,5`. Tính thêm cổ từ hai vai. Nối hai đầu mút khi cả hai còn thấy rõ. Không làm mượt các điểm hiển thị để xương bám sát video. |
| [Chuyển động trên sân khấu](../../src/motion/pose_mapping.py) | Vai (11–12), khuỷu (13–14), cổ tay (15–16), hông (23–24), gối (25–26) và cổ chân (27–28) | Làm mượt với hệ số 0,5. Quy đổi chênh lệch tọa độ theo chiều rộng và chiều cao khung hình trước khi tính góc tay và chân, độ nghiêng thân và độ dịch ngang của hông. |

**Chân nhân vật chuyển động thế nào?** Hướng từ hông đến gối điều khiển đùi. Hướng từ gối đến cổ chân điều khiển cẳng chân. Chương trình giữ chiều dài xương của nhân vật. Khi một khớp bị che, chỉ các đoạn thiếu đầu mút mới cần giữ góc tạm thời.

Nếu mất cổ tay, chương trình có thể giữ góc cũ tối đa 10 khung hình để hình vẽ đỡ giật. Tay thiếu dữ liệu bị loại ngay khỏi `valid_hands` nên không ghi điểm đập chuột. Khi người dùng đổi nguồn hoặc rời sân khấu, ứng dụng đóng bộ đọc camera.

### 3. Hai luồng gặp nhau ở đâu?

Trong [`playback.py`](../../src/stage/playback.py), mỗi lượt cập nhật gọi `app.step(*src.get(app, t, mouse, keys))`. Có thể lần theo một lần giơ tay phải như sau.

| Bước | Tệp và hàm | Dữ liệu truyền tiếp |
| --- | --- | --- |
| 1 | [`webcam_tracking.py`](../../src/motion/webcam_tracking.py) · `PoseTracker.read` | Vai phải (12), khuỷu phải (14), cổ tay phải (16) của người chơi sau lật gương. |
| 2 | [`pose_mapping.py`](../../src/motion/pose_mapping.py) · `landmarks_to_angles` | Hướng vai → khuỷu thành `upper_arm_r`, hướng khuỷu → cổ tay thành `forearm_r`. |
| 3 | [`skeleton.py`](../../src/rigging/skeleton.py) · `Skeleton.pose` | Dùng chiều dài xương của hình vẽ và góc mới để tính vị trí khớp trên sân khấu 800 × 600 px. |
| 4 | [`compositor.py`](../../src/rendering/compositor.py) · `render_character` | Xoay các ảnh con gốc quanh điểm neo, ghép lên nền, trả về khung BGR và mặt nạ alpha cùng thời điểm. |
| 5 | [`session.py`](../../src/stage/session.py) · `StageSession.step` | Đập chuột xét đầu bàn tay hợp lệ. Né vật cản xét vùng alpha của nhân vật vừa ghép. |

Trong dữ liệu nhân vật, `_l` và `_r` chỉ bên trái và phải **của ảnh ở tư thế gốc**. Khi nhìn nhân vật chính diện, tay trái của nhân vật nằm bên phải ảnh. Ở chế độ gương, tay phải của người chơi điều khiển phía `_r` trên màn hình.

<a id="ma-nguon"></a>

## Tra cứu theo thư mục và tệp

Phần của Nguyễn Quang Vinh gồm nhập ảnh, tách nền, giao diện PyGame và trò né vật cản. [Bảng phân công](../../tasks/README.md) ghi rõ phần tích hợp với Huân và Trí. [Nhật ký dọn dự án](nhat_ky_don_dep.md) đối chiếu các tên cũ với vị trí hiện nay.

[Khởi động](#tep-1) · [Nhân vật](#tep-2) · [Trình sửa](#trinh-sua) · [Khung xương](#tep-3) · [Chuyển động](#tep-4) · [Dựng hình](#tep-5) · [Trò chơi](#tro-choi) · [Sân khấu](#san-khau) · [PyGame](#tep-6) · [Công cụ](#tep-7)

<a id="tep-1"></a>

### Khởi động

| Tệp | Trách nhiệm |
| --- | --- |
| [`SketchMotion.cmd`](../../SketchMotion.cmd) | Gọi Python trong `.venv` nếu có. Nhận đường dẫn ảnh khi thả tệp lên biểu tượng. |
| [`requirements.txt`](../../requirements.txt) | Khai báo NumPy, OpenCV, PyGame, pytest, ONNX Runtime và MediaPipe. Trọng số được tải riêng. |
| [`main.py`](../../main.py) | Đọc tham số khởi chạy, chuyển giữa trình sửa và sân khấu. `_play_project()` xuất dữ liệu và tạo nguồn điều khiển. |
| [`src/paths.py`](../../src/paths.py) | Dùng chung đường dẫn mô hình, ảnh Mochi, hình trò chơi, giao diện và thư mục thực nghiệm. Tạo thư mục dữ liệu cá nhân và kết quả chạy. |

<a id="tep-2"></a>

### Chuẩn bị nhân vật

| Tệp | Trách nhiệm |
| --- | --- |
| [`src/character/project.py`](../../src/character/project.py) | `Project` giữ ảnh, mặt nạ, các khớp đã chỉnh và lựa chọn sân khấu. `detect()` chọn dữ liệu Mochi hoặc ước lượng từ ảnh người dùng. |
| [`src/character/image_io.py`](../../src/character/image_io.py) | `load_image()` đọc ảnh BGR hoặc BGRA, hỗ trợ đường dẫn tiếng Việt. `save_image()` ghi ảnh ra đĩa. |
| [`src/character/image_filters.py`](../../src/character/image_filters.py) | Đổi kích thước giữ tỷ lệ, đổi ngược tọa độ, hiệu chỉnh độ sáng và lọc nhiễu có bảo vệ nét mảnh. |
| [`src/character/background_removal.py`](../../src/character/background_removal.py) | Dùng alpha PNG nếu có vùng trong suốt. Với nền giấy, dùng Otsu, phép đóng và tô từ viền. `make_rgba()` kết hợp mặt nạ với alpha gốc. |
| [`src/character/preparation.py`](../../src/character/preparation.py) | `PreparedImage` giữ riêng ảnh nguồn, ảnh làm việc, ảnh lọc và mặt nạ. `export()` ghi bốn ảnh và hai tệp JSON. |
| [`src/character/storage.py`](../../src/character/storage.py) | `save_character()` tạo bản lưu riêng từ ảnh, mặt nạ, khớp và phông. `load_character()` kiểm tra kích thước ảnh, tọa độ và định dạng khi mở lại. |
| [`src/character/mochi.py`](../../src/character/mochi.py) | Đọc ảnh mẫu, 15 khớp chuẩn và 10 lớp vẽ sẵn. `mochi_parts()` tính lại điểm neo theo khớp đã sửa. |

<a id="trinh-sua"></a>

### Các bước chỉnh sửa

| Tệp | Trách nhiệm |
| --- | --- |
| [`src/editor/workflow.py`](../../src/editor/workflow.py) | Điều hướng giữa các bước, giữ bản vẽ khi quay lại và chạy nhận diện khi mặt nạ thay đổi. |
| [`src/editor/character_input.py`](../../src/editor/character_input.py) | Chọn tệp, thả ảnh, mở mẫu hoặc vẽ trực tiếp bằng chuột. |
| [`src/editor/mask_editor.py`](../../src/editor/mask_editor.py) | Xem ảnh gốc và sau lọc, thu phóng, tô hoặc xóa mặt nạ. |
| [`src/editor/joint_editor.py`](../../src/editor/joint_editor.py) | Vẽ cây xương, đánh dấu khớp chưa chắc chắn, kéo chỉnh, đặt lại và kiểm tra khớp trùng. |
| [`src/editor/canvas.py`](../../src/editor/canvas.py) | Đổi tọa độ giữa màn hình và ảnh, giới hạn nét cọ và xác định khớp được kéo. Có thể kiểm thử mà không mở PyGame. |
| [`src/editor/controls.py`](../../src/editor/controls.py) | Dùng chung vùng giấy, ảnh xem trước, cọ, hoàn tác và làm lại giữa các màn hình. |

<a id="tep-3"></a>

### Dựng xương và chia bộ phận

| Tệp | Trách nhiệm |
| --- | --- |
| [`src/rigging/image_pose.py`](../../src/rigging/image_pose.py) | Nạp RTMPose, chuẩn hóa đầu vào, giải mã SimCC, kiểm tra tư thế và trả `JointEstimate` gồm khớp, phương pháp, ghi chú và điểm cần kiểm tra. |
| [`src/rigging/mask_pose.py`](../../src/rigging/mask_pose.py) | Ước lượng 15 khớp bằng hình học mặt nạ. Kiểm tra khe chân và độ rộng thân trước khi chấp nhận. |
| [`src/rigging/skeleton.py`](../../src/rigging/skeleton.py) | `BONE_TABLE` khai báo 10 xương theo quan hệ cha con. `Skeleton.pose()` cập nhật vị trí và góc lệch so với tư thế gốc. |
| [`src/rigging/part_masks.py`](../../src/rigging/part_masks.py) | Tạo mặt nạ có hai đầu tròn và biên mềm quanh đoạn xương khi cắt ảnh con. |
| [`src/rigging/body_parts.py`](../../src/rigging/body_parts.py) | `cut_parts()` tách ảnh RGBA thành các lớp BGRA, gán chi tiết còn sót cho xương gần nhất và lưu điểm neo cục bộ. |

<a id="tep-4"></a>

### Nguồn điều khiển và chuyển động

| Tệp | Trách nhiệm |
| --- | --- |
| [`src/motion/mouse.py`](../../src/motion/mouse.py) | Xác định tay điều khiển theo con trỏ, giải động học nghịch hai đoạn và dịch hông bằng phím mũi tên. |
| [`src/motion/presets.py`](../../src/motion/presets.py) | Sinh động tác vẫy tay, gập khuỷu và đọc chuỗi góc theo thời gian từ JSON. |
| [`src/motion/webcam_tracking.py`](../../src/motion/webcam_tracking.py) | Mở webcam, chạy MediaPipe, chọn mốc theo `LANDMARKS` và `PREVIEW_LANDMARKS`. `Smoother` lọc dao động và đánh dấu dữ liệu thiếu. |
| [`src/motion/webcam.py`](../../src/motion/webcam.py) | `WebcamSource.get()` phân tách mốc để vẽ lên video và mốc được làm mượt để tính góc. Đóng camera khi rời nguồn. |
| [`src/motion/pose_mapping.py`](../../src/motion/pose_mapping.py) | Đổi điểm mốc thành góc tay, chân và thân. `RootTracker` dịch hông, `AngleHolder` giữ góc khi mất dấu. |
| [`src/motion/kinematics.py`](../../src/motion/kinematics.py) | Tính góc từ vectơ pixel, động học thuận và động học nghịch hai đoạn tay. Xử lý trường hợp kéo hai khớp trùng nhau. |

<a id="tep-5"></a>

### Biến đổi và ghép hình

| Tệp | Trách nhiệm |
| --- | --- |
| [`src/rendering/affine.py`](../../src/rendering/affine.py) | Tính ma trận quanh điểm neo, nhân màu với alpha trước khi nội suy và giới hạn vùng xử lý bằng `warp_part_roi()`. |
| [`src/rendering/interpolation.py`](../../src/rendering/interpolation.py) | Bản NumPy để đối chiếu ánh xạ ngược và nội suy song tuyến tính, kể cả ở sát biên. Sân khấu dùng OpenCV trong `affine.py`. |
| [`src/rendering/compositor.py`](../../src/rendering/compositor.py) | Quy định thứ tự lớp, hòa trộn alpha, tạo mặt nạ tổng và hộp bao nhân vật. |
| [`src/rendering/scenery.py`](../../src/rendering/scenery.py) | Nạp phông và hình trò chơi, vẽ mục tiêu hoặc vật cản trong giới hạn khung hình. |

<a id="tro-choi"></a>

### Trò chơi

| Tệp | Trách nhiệm |
| --- | --- |
| [`src/games/obstacle_course.py`](../../src/games/obstacle_course.py) | Sinh và di chuyển vật cản. Xét vùng giao có alpha trên 10/255, phân biệt va chạm với né thành công và tránh đếm lặp. |
| [`src/games/whack_a_mole.py`](../../src/games/whack_a_mole.py) | Chọn vùng sinh mục tiêu theo tầm với, xét vùng bàn tay còn thấy trên lớp cẳng tay bằng `hand_contact()` và chỉ ghi một lần chạm mỗi khung. |
| [`src/games/autoplayer.py`](../../src/games/autoplayer.py) | Điều khiển tay với tốc độ giới hạn hoặc chọn đường né vật cản cho các lần chạy tự động. |

<a id="san-khau"></a>

### Sân khấu

| Tệp | Trách nhiệm |
| --- | --- |
| [`src/stage/session.py`](../../src/stage/session.py) | `StageSession.step()` tính khớp, ghép nhân vật, lưu alpha và hộp bao rồi chuyển cùng dữ liệu sang trò chơi. |
| [`src/stage/playback.py`](../../src/stage/playback.py) | Vòng lặp PyGame nhận sự kiện, chuyển nguồn, đổi phông, tạm dừng và trả quyền điều khiển cho trình sửa. |
| [`src/stage/webcam_preview.py`](../../src/stage/webcam_preview.py) | Hiển thị video lật gương, các khớp đủ độ tin cậy và trạng thái theo dõi ở góc trên bên phải. |
| [`src/stage/headless.py`](../../src/stage/headless.py) | `run_headless()` phát số khung chỉ định với nguồn mẫu hoặc tự chơi, lưu ảnh khi cần. |

<a id="tep-6"></a>

### Giao diện PyGame dùng chung

| Tệp | Trách nhiệm |
| --- | --- |
| [`src/ui/studio.py`](../../src/ui/studio.py) | Tạo cửa sổ, xử lý tỷ lệ và sự kiện, vẽ nút, chữ, biểu tượng, thanh bước và trợ giúp. |
| [`src/ui/display.py`](../../src/ui/display.py) | Đổi ảnh BGR sang bề mặt PyGame, hiển thị điểm và giải phóng tài nguyên cửa sổ. |

<a id="tep-7"></a>

### Công cụ trong tools/

| Tệp | Trách nhiệm |
| --- | --- |
| [`download_models.py`](../../tools/download_models.py) | Tải tệp mô hình từ OpenMMLab và Google, kiểm tra SHA-256 rồi lưu trong `assets/models/`. |
| [`demo.py`](../../tools/demo.py) | Chạy ví dụ với `REST_JOINTS`, ghép sáu hình minh họa vào `outputs/previews/demo.png`. |
| [`sample_drawings.py`](../../tools/sample_drawings.py) | Sinh hình người áo trắng, mặt nạ chuẩn và ảnh giấy có bóng, nhiễu cho kiểm thử. |
| [`make_samples.py`](../../tools/make_samples.py) | Tạo ảnh giấy, ảnh nhân vật, mặt nạ, khớp mẫu và chuỗi vẫy tay trong `assets/samples/`. |
| [`art/generate.py`](../../tools/art/generate.py) | Dùng `resvg-py` để dựng PNG từ hình vector. Các PNG đã có sẵn khi chạy ứng dụng. |
| [`art/mochi.py`](../../tools/art/mochi.py) | Vẽ từng lớp cơ thể Mochi và tư thế chạy dùng trên màn hình chào. |
| [`art/sketchbook.py`](../../tools/art/sketchbook.py) | Tạo logo, bìa chọn nhân vật và phong cảnh nền. |
| [`art/ui_icons.py`](../../tools/art/ui_icons.py) | Khai báo nét vẽ SVG cho các biểu tượng trong giao diện. |
| [`experiments/screenshots.py`](../../tools/experiments/screenshots.py) | Chụp màn hình PyGame vào `outputs/studio/`. `simulated_camera()` dựng ảnh xem trước bằng mốc giả lập. |
| [`experiments/benchmark.py`](../../tools/experiments/benchmark.py) | Đo tách nền, biến đổi, ghép ảnh, làm mượt, hiệu năng và trò chơi. Ghi kết quả vào `docs/experiments/`. |
| [`experiments/mask_and_collision.py`](../../tools/experiments/mask_and_collision.py) | Tái hiện KT01 về áo trắng, KT02 về sửa đầu ngón tay và KT08 về né vật cản. |

<a id="du-lieu"></a>

## Tài nguyên, kết quả xuất và kiểm thử

| Thư mục | Dữ liệu và nơi sử dụng |
| --- | --- |
| [`assets/ui/`](../../assets/ui/) | `cover.png`, `mark.png`, `underline.png`, [`icons/`](../../assets/ui/icons/) và [`fonts/`](../../assets/ui/fonts/) phục vụ giao diện. |
| [`assets/backgrounds/`](../../assets/backgrounds/) · [`assets/games/`](../../assets/games/) | Ba phông là `valley.png`, `sunset.png`, `galaxy.png`. [`whack_a_mole/`](../../assets/games/whack_a_mole/) chứa `mole.png`. [`obstacle_course/`](../../assets/games/obstacle_course/) chứa `box.png` và `hit.png` cho hai trạng thái vật cản. |
| [`assets/characters/`](../../assets/characters/) | [`mochi.png`](../../assets/characters/mochi.png) là ảnh phẳng. [`mochi_layers.png`](../../assets/characters/mochi_layers.png) chứa 10 lớp cho chế độ mẫu khi chưa sửa mặt nạ. |
| [`assets/samples/`](../../assets/samples/) · [`assets/motions/`](../../assets/motions/) | [Ảnh thử](../../assets/samples/drawings/) và [kết quả mong đợi](../../assets/samples/expected/) dùng để đối chiếu. [Chuỗi vẫy tay](../../assets/motions/wave_right_arm.json) dùng khi phát động tác có sẵn. |
| `assets/models/` · `assets/private/` · `outputs/` | Lần lượt lưu trọng số, ảnh cá nhân và kết quả chạy cục bộ. [`.gitignore`](../../.gitignore) loại các thư mục này khỏi Git. |
| [`tasks/`](../../tasks/) · [`docs/report/`](./) | Checklist của từng thành viên và báo cáo. [`Report.md`](Report.md) là bản nguồn của nhóm. [`Report.docx`](Report.docx) là bản Word gốc. |
| [`docs/experiments/`](../experiments/) | Mỗi thư mục ghi lần chạy, tham số, ảnh và kết quả. [KT01, KT02 và KT08](../experiments/2026-12-20/mask_and_collision/ket_qua.md) kiểm tra tách nền, sửa ngón tay và né vật cản. [Ảnh giao diện](../experiments/2026-12-20/editor_and_webcam/ket_qua.md) dùng webcam mô phỏng. |

Khi đang ở sân khấu, dùng `Ctrl+S` để lưu bản chỉnh trong `outputs/characters/` rồi nhấn `L` từ màn hình đầu để nạp lại. [Kiểm thử lưu và mở](../../tests/character/test_storage.py) bao gồm ảnh giấy, khớp sửa, ảnh trong suốt và tệp lỗi.

### Khi cần tìm ca kiểm thử

Mỗi nghiệp vụ có một thư mục trong [tests/](../../tests/README.md). Trong đó có cả các phép tính riêng và các ca đi qua nhiều bước. Các kiểm thử camera dùng dữ liệu mô phỏng.

| Nội dung cần kiểm tra | Tệp kiểm thử |
| --- | --- |
| Đọc ảnh, giữ alpha, tách áo trắng và sửa mặt nạ ở tỷ lệ thu nhỏ | [test_preparation.py](../../tests/character/test_preparation.py), [test_background_removal.py](../../tests/character/test_background_removal.py), [test_mask_editing.py](../../tests/editor/test_mask_editing.py) |
| Gợi ý khớp bằng hình học, giải mã RTMPose, đổi điểm neo và ghép tư thế gốc | [test_mask_pose.py](../../tests/rigging/test_mask_pose.py), [test_image_pose.py](../../tests/rigging/test_image_pose.py), [test_joint_update.py](../../tests/rigging/test_joint_update.py), [test_rest_pose.py](../../tests/rendering/test_rest_pose.py) |
| Webcam lật gương, điểm bị che, cách đổi mốc thành góc | [test_webcam_preview.py](../../tests/stage/test_webcam_preview.py), [test_missing_wrist.py](../../tests/motion/test_missing_wrist.py), [test_pose_mapping.py](../../tests/motion/test_pose_mapping.py) |
| Chiều dài xương, góc xoay và nội suy ảnh | [test_kinematics.py](../../tests/motion/test_kinematics.py), [test_affine.py](../../tests/rendering/test_affine.py) |
| Công cụ vẽ, xử lý con trỏ, đổi màn hình và về trang chủ | [test_canvas.py](../../tests/editor/test_canvas.py), [test_character_screens.py](../../tests/editor/test_character_screens.py), [test_navigation.py](../../tests/stage/test_navigation.py) |
| Khởi chạy, chế độ tự động và xuất nhân vật | [test_cli.py](../../tests/stage/test_cli.py) |
| Vòng lặp ứng dụng, tính điểm và va chạm | [test_session.py](../../tests/stage/test_session.py), [test_obstacle_course.py](../../tests/games/test_obstacle_course.py), [test_whack_a_mole.py](../../tests/games/test_whack_a_mole.py), [test_obstacle_collisions.py](../../tests/games/test_obstacle_collisions.py) |

<a id="chay-thu"></a>

## Cách chạy và xác định mô hình thực sự đã dùng

Chạy từ thư mục có `main.py` trong môi trường Python của dự án. Lệnh tải bỏ qua các tệp đã có đúng mã SHA-256.

```bash
python -m pip install -r requirements.txt
python -m tools.download_models
python main.py --image assets/characters/mochi.png --mode preview --auto 1 --export outputs/thu_khop --save outputs/thu_khop/frames
```

Lệnh cuối chạy một khung hình và ghi kết quả vào `outputs/thu_khop/`. Chọn thư mục khác nếu muốn giữ kết quả lần trước.

| Tệp | Cách đọc |
| --- | --- |
| `character_original.png` · `character_cleaned.png` | Ảnh đã giải mã ở cỡ gốc và ảnh dùng để phân tích trên khung làm việc. |
| `character_mask.png` · `character_rgba.png` | Mặt nạ nhị phân và ảnh màu có độ trong suốt sau khi áp mặt nạ. |
| `character_joints.json` | Tọa độ 15 khớp theo pixel ảnh làm việc. Gốc trên trái, x sang phải, y xuống dưới. |
| `character_transform.json` | `scale`, `dx`, `dy` đổi tọa độ nguồn sang ảnh làm việc. `joint_estimation` ghi phương pháp, các điểm cần kiểm tra ban đầu và những khớp đã kéo sửa. |

Khi chạy lệnh trên với `assets/characters/mochi.png`, chương trình đã ghi kết quả sau vào trường `joint_estimation` của `character_transform.json`.

```json
{
  "method": "RTMPose",
  "initial_uncertain": ["elbow_l", "elbow_r", "wrist_l", "wrist_r"],
  "edited": []
}
```

Hai khuỷu và hai cổ tay cần người dùng xem lại. Chạy lại với `--sample` thay cho `--image assets/characters/mochi.png` cho kết quả `Mochi`. Dùng `--image assets/samples/drawings/sample_character.png` cho kết quả `Mặt nạ` trên máy kiểm tra.

**Thử riêng webcam** bằng `python main.py --sample --source webcam`. Mẫu này có sẵn khớp nên có thể kiểm tra riêng chuyển động từ MediaPipe. Để dùng cả hai mô hình, chạy `python main.py --image assets/characters/mochi.png --source webcam`, kiểm tra khớp trên ảnh rồi xác nhận để vào sân khấu. Chọn **Chuột** để đóng camera. Nếu thiếu tệp `.task`, tùy chọn Webcam có thể ẩn. Nếu yêu cầu mở webcam nhưng khởi tạo thất bại, ứng dụng báo lỗi và chuyển về chuột.

**Mức kiểm chứng.** Đã đối chiếu SHA-256 của cả hai tệp, chạy ONNX trên CPU và chạy MediaPipe với bộ đọc thay thế cung cấp hình người vẽ bằng mã. MediaPipe đọc được khung hình nhưng không phát hiện người trên hình vẽ đó. [Kiểm thử lớp xương trên video](../../tests/stage/test_webcam_preview.py) dùng mốc giả lập. Chưa đo độ chính xác trên người thật qua webcam hoặc ảnh chụp giấy thật. Chạy `python -m pytest tests -q` để kiểm tra lại bộ mã.
