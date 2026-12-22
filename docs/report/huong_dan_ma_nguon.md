# SketchMotion · Từ tệp đầu vào đến từng khung hình

[Chạy ứng dụng](../../README.md#chay-thu) · [Báo cáo đồ án](Report.md) · [Kiểm thử](../../tests/README.md) · [Phân công](../../tasks/README.md)

Muốn biết **vì sao cánh tay chuyển động**, hãy theo hai luồng riêng. Khi mở hình, chương trình xác định vai, khuỷu, cổ tay **của hình vẽ** và cắt ảnh cẳng tay một lần. Khi người chơi giơ tay, chương trình lấy **góc của người chơi** để xoay chính ảnh con đó. Chiều dài tay, họa tiết áo và màu da vẫn lấy từ nhân vật.

| Tôi muốn biết | Đọc phần |
| --- | --- |
| Dự án được xây dựng theo trình tự nào? | [1. Các mốc và cách dựng lại](#xay-dung) |
| Bấm biểu tượng thì tệp nào chạy? | [2. Khởi động](#khoi-dong) |
| Ảnh, khớp, mô hình và video được đọc ở đâu? | [3. Danh sách tài nguyên](#tai-nguyen) · [4. Tải và kiểm tra trọng số](#mo-hinh) |
| Một ảnh giấy đi qua những hàm nào? | [5. Đọc ảnh và tách nền](#chuan-bi) |
| Mô hình gợi ý khớp ra sao và người dùng chỉnh thế nào? | [6. Nhận khớp](#khop) · [7. Cắt ảnh và dựng xương](#anh-con) |
| Một khung webcam thành chuyển động như thế nào? | [8. Nguồn điều khiển](#dieu-khien) · [9. Dựng hình và tính điểm](#khung-hinh) |
| Thông tin nào được ghi ra đĩa? | [10. Lưu, mở, xuất](#luu) |
| Làm sao tạo lại dữ liệu, đo lỗi và bàn giao? | [11. Công cụ](#cong-cu) · [12. Kiểm thử](#kiem-thu) · [13. Đóng gói](#dong-goi) |

<a id="xay-dung"></a>

## 1. Các mốc hình thành và cách dựng lại

### Lịch sử kiểm tra được trong Git

| Ngày | Mốc | Phần thay đổi |
| --- | --- | --- |
| 20/12/2026 | `e9f10ba` | Bản đầu trong lịch sử kho. Đây là mốc sớm nhất có thể đối chiếu bằng Git. |
| 20/12 | `b95ebef`, `ac631df`, `0258611`, `3049e8f` | Hoàn thiện luồng nhập ảnh, tách nền, giao diện, trò né vật cản và tài liệu nhận khớp. Tích hợp qua PR số 1. |
| 21/12 | `6932268`, `5d662eb` | Tổ chức lại mã và kiểm thử theo chức năng, tích hợp qua PR số 2. |
| 21/12 | `9f2a4cd` | Phân biệt nhân vật, trình sửa, xương, chuyển động, dựng hình, sân khấu và trò chơi trong một cây `src/`. |
| 22/12 | `bf01928`, `ec3c46d` | Lưu nhân vật, điều khiển chân, xét điểm theo bàn tay và sửa đầu ra tiếng Việt trên Windows. |
| 22/12 | Bản kiểm tra mô hình và đóng gói | Kiểm tra tệp khi nạp, sửa nhận diện dáng đầu to, giữ khớp đã chỉnh, chặn tính điểm khi mất mốc và thử bản chạy ngoại tuyến. |
| 22/12 | Phông nền cá nhân | Thêm ảnh ở sân khấu, giữ danh sách khi sửa khớp, nhúng phông đang chọn vào nhân vật và kiểm tra xuất ảnh khi ẩn cửa sổ dòng lệnh. |
| 22/12 | Động tác, trò chơi và video | Chọn bài, chuyển tốc độ, tính điểm theo lượt và xuất video H.264. |

### Thứ tự dựng lại từng chức năng

1. Xác định tám yêu cầu trong [Bảng 1.1](Report.md#bang-11). Chốt khung làm việc 400 × 500 và sân khấu 800 × 600 trước khi viết phép đổi tọa độ.
2. Tạo hình áo trắng có đáp án, mặt nạ chuẩn và các biến thể ánh sáng bằng [sample_drawings.py](../../tools/sample_drawings.py). So sánh với mặt nạ tự tách để biết lỗi phát sinh trước hay sau khi dựng xương.
3. Đặt 15 khớp tham chiếu. Dựng 10 xương rồi ghép lại tư thế gốc. Nếu hình đã sai ở bước này thì kiểm tra mặt nạ và ảnh con trước khi thử webcam.
4. Xoay một cẳng tay 90°, sau đó chạy động tác mẫu trên toàn thân. Kiểm tra điểm neo, chiều dài và alpha.
5. Ghép hai nhánh nhận diện. RTMPose gợi ý khớp lúc chuẩn bị hình. MediaPipe đo tư thế người trong lúc chơi. Đo từng nhánh bằng dữ liệu đối chiếu riêng.
6. Ghép giao diện, chuột, phím và trò chơi. Cả hai trò dùng dữ liệu đã biến đổi của cùng một khung. Thử tạm dừng, sửa khớp, mất tín hiệu, lưu và mở lại.
7. Chạy kiểm thử, thu minh chứng, đóng gói và kiểm tra bản giải nén ở thư mục khác.

<a id="khoi-dong"></a>

## 2. Khởi động từ thư mục gốc

[SketchMotion.cmd](../../SketchMotion.cmd) chuyển về thư mục chứa chính nó, bật UTF-8, ưu tiên `.venv\Scripts\python.exe` và dùng `python` trên PATH nếu thiếu môi trường ảo. Khi thả một tệp lên biểu tượng, lệnh gọi là `main.py --image đường_dẫn`.

[main.py](../../main.py) nhận tham số tại `main()`. [src/paths.py](../../src/paths.py) tính `PROJECT_ROOT` từ vị trí mã nguồn. Vì thế có thể đứng ở thư mục khác mà vẫn tìm đúng mô hình và ảnh mẫu. Đường dẫn tương đối do người chạy truyền vào `--save`, `--export` hoặc `--image` tính theo thư mục làm việc của tiến trình.

| Cách mở | Đường đi trong chương trình |
| --- | --- |
| `python main.py` | `window() → edit_character() → choose_character()`. Màn hình đầu cho phép bấm, dùng phím hoặc kéo thả. |
| `python main.py --sample` | `open_character()` đọc Mochi và bộ khớp có sẵn, vào sân khấu ngay. Phím M ở trang chủ vẫn đi qua màn hình chỉnh sửa. |
| `python main.py --image assets/characters/mochi.png` | Đọc PNG như hình do người dùng cung cấp. Sau khi duyệt mặt nạ, ứng dụng mới gợi ý khớp bằng mô hình hoặc hình học. |
| `python main.py --image ten.sketchmotion` | `load_character()` khôi phục dự án tại bước kiểm tra khớp. |
| `python main.py --sample --mode preview --auto 120` | Dùng `PresetSource` và `run_headless()`. Nếu chỉ dùng `--auto`, mặc định chạy đập chuột với bot. Thêm `--video` hoặc `--preset` sẽ mặc định chuyển sang xem thử. |
| `python main.py --check-models` | `_check_models()` thử khớp từ PNG Mochi và chạy MediaPipe trên ảnh đen. Lệnh kết thúc sau kiểm tra, không mở webcam. |

[editor/workflow.py](../../src/editor/workflow.py) giữ đối tượng `Project` trong quá trình sửa. Khi khớp hợp lệ, `_play_project()` tạo `StageSession`. Tín hiệu `edit` đưa về khớp, giữ phông, chế độ và nguồn điều khiển. `home` quay lại trang đầu. Khi rời sân khấu, khối `finally` đóng camera. Khi thoát hẳn, `close_display()` giải phóng cửa sổ và bộ nhớ đệm.

<a id="tai-nguyen"></a>

## 3. Tệp nào được đọc, do ai đọc và dùng vào lúc nào?

Đường dẫn trong bảng tính từ gốc mã nguồn. Mọi đường dẫn dùng chung bắt đầu ở [src/paths.py](../../src/paths.py). Trong bản Windows, tài nguyên đọc từ `_internal/assets/` và dữ liệu người dùng được ghi cạnh tệp EXE.

| Tệp | Nơi đọc | Nội dung và tác dụng |
| --- | --- | --- |
| Ảnh do người dùng chọn | [ui/file_dialog.py](../../src/ui/file_dialog.py) mở hộp chọn tệp Tk. [character_input._open()](../../src/editor/character_input.py) nhận ảnh nhân vật. | Khi thả, PyGame trả `event.file`. Trình đọc kiểm tra dữ liệu thực. Có thể tiếp tục bằng kéo thả nếu thiếu Tk. |
| Ảnh làm phông nền | [stage/background_picker.py](../../src/stage/background_picker.py) nhận nút Thêm ảnh, phím B hoặc ảnh kéo thả rồi gọi [load_background()](../../src/rendering/scenery.py). | Giữ từng ảnh BGR đã cắt trong `Project.backgrounds` khi sửa khớp. Dùng lại ảnh đã thêm nếu các điểm ảnh trùng nhau. Chỉ lưu phông đang chọn. |
| [characters/mochi.png](../../assets/characters/mochi.png) | [mochi()](../../src/character/mochi.py) | Hình toàn thân 400 × 500 có alpha. `MOCHI_JOINTS` trong cùng tệp Python chứa 15 vị trí ban đầu. |
| [characters/mochi_layers.png](../../assets/characters/mochi_layers.png) | [mochi_parts()](../../src/character/mochi.py) | Mười ô 400 × 500 nằm ngang theo `DRAW_ORDER`. Mỗi ô có màu và alpha riêng. Đọc được phần áo vốn bị tay che trên hình ghép. |
| [motions/wave_right_arm.json](../../assets/motions/wave_right_arm.json) | [load_motion() và motion_at()](../../src/motion/presets.py) | Tệp mẫu có 30 bộ góc. Kiểm tra `fps` dương, `frames` không rỗng và hai góc `upper_arm_r`, `forearm_r` hữu hạn. Nếu bài lỗi, bỏ qua bài đó trừ khi yêu cầu đích danh bằng `--preset file`. |
| [valley.png](../../assets/backgrounds/valley.png), [sunset.png](../../assets/backgrounds/sunset.png), [galaxy.png](../../assets/backgrounds/galaxy.png) | [backdrop()](../../src/rendering/scenery.py) và [bảng điều khiển](../../src/stage/playback.py) | Nền thung lũng, hoàng hôn và đêm. Lưu nền đã đổi cỡ trong bộ nhớ. Ảnh thu nhỏ dùng để chọn cảnh. |
| [mole.png](../../assets/games/whack_a_mole/mole.png), [box.png](../../assets/games/obstacle_course/box.png), [hit.png](../../assets/games/obstacle_course/hit.png) | [_sprite() và sprite()](../../src/rendering/scenery.py) | Vẽ mục tiêu 80 × 80 và hai trạng thái vật cản 60 × 60. Vùng tính điểm được quy định riêng trong trò chơi. |
| [cover.png](../../assets/ui/cover.png), [mark.png](../../assets/ui/mark.png), [underline.png](../../assets/ui/underline.png), [icons/](../../assets/ui/icons/) | [studio.image(), tinted(), icon()](../../src/ui/studio.py) | Hình bìa, biểu tượng ứng dụng, nét gạch dưới và hình các nút. `tinted()` đổi màu biểu tượng theo trạng thái. |
| [ui/fonts/](../../assets/ui/fonts/) | [studio.font()](../../src/ui/studio.py) | Be Vietnam Pro Regular, SemiBold, ExtraBold và BlackItalic hiển thị dấu tiếng Việt. [Giấy phép phông](../../assets/ui/fonts/OFL-BeVietnamPro.txt) nằm cùng thư mục. |
| [samples/drawings/](../../assets/samples/drawings/) | [Thử nghiệm](../../tools/experiments/pose_models.py) và người dùng mở thử | `sample_character.png` là hình áo trắng. `sample_paper_photo.jpg` thêm bóng và nhiễu. `sample_pencil_photo.jpg` mô phỏng nét chì nhạt. |
| [samples/expected/](../../assets/samples/expected/) | [make_samples.py](../../tools/make_samples.py) ghi để đối chiếu | `sample_character_mask.png`, `sample_character_rgba.png`, `sample_character_joints.json`, `sample_character_transform.json` là kết quả xử lý mẫu. Khi đo sai số, dùng khớp do người tạo mẫu đặt để tránh tự chấm bằng kết quả dự đoán. |

<a id="mo-hinh"></a>

## 4. Ba mô hình nằm ở đâu?

**Tách chủ thể trước khi lấy khớp.** [U²-NetP do rembg phát hành dưới dạng ONNX](https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2netp.onnx) nằm tại `assets/models/u2netp.onnx`, dung lượng 4.574.861 byte. [subject_mask.py](../../src/character/subject_mask.py) nạp tệp khi mở một ảnh nền phức tạp hoặc bấm `T`. Phiên ONNX dùng CPU và ba luồng nội bộ. Dữ liệu đầu vào lấy từ phần nội dung ảnh trước lọc, đổi BGR sang RGB, chuẩn hóa rồi xếp thành tensor `1 × 3 × 320 × 320`. [Cách chuẩn hóa của rembg](https://github.com/danielgatis/rembg/blob/main/rembg/sessions/u2netp.py) là cơ sở cho bước này.

Đầu ra đầu tiên được đổi về kích thước nội dung. `_main_region` dùng màu ảnh để làm rõ biên, lấy ngưỡng 0,48 và chọn vùng liên thông lớn nhất. `_refine` chạy hai lượt GrabCut. [Chi tiết tham số và ví dụ lỗi](../experiments/2026-12-22/subject_mask/ket_qua.md). Khi mở lại `.sketchmotion`, ứng dụng giữ mặt nạ đã lưu và bỏ qua suy luận tách chủ thể.

[tools/download_models.py](../../tools/download_models.py) kiểm tra tệp sẵn có. Nếu tệp thiếu hoặc mã băm sai, công cụ tải đúng phiên bản, so SHA-256 rồi đổi tệp tạm `.part` thành tệp đích. [src/model_files.py](../../src/model_files.py) chứa ba giá trị SHA-256 và hàm `read_model()`. Mỗi lần tạo bộ suy luận, chính các byte đã xác minh được chuyển cho thư viện. Phiên ONNX đang dùng được lưu trong bộ nhớ.

| | Khớp của hình | Tư thế của người |
| --- | --- | --- |
| Nguồn | [OpenMMLab RTMPose-M Body7](https://github.com/open-mmlab/mmpose/blob/main/projects/rtmpose/README.md) | [Google MediaPipe Pose Landmarker Lite](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker) |
| Dữ liệu lấy về | Trong ZIP `rtmpose-m_simcc-body7_pt-body7_420e-256x192-e48f03d0_20230504.zip`, chỉ lấy `end2end.onnx` | Gói `pose_landmarker_lite.task` float16 phiên bản 1 có `pose_detector.tflite` và `pose_landmarks_detector.tflite` |
| Đường dẫn | `assets/models/rtmpose-m.onnx`, 54.330.655 byte | `assets/models/pose_landmarker_lite.task`, 5.777.746 byte |
| Nơi nạp | [_session()](../../src/rigging/image_pose.py) gọi `onnxruntime.InferenceSession`, chạy CPU, hai luồng nội bộ | [PoseDetector.__init__()](../../src/motion/webcam_tracking.py) truyền `model_asset_buffer` vào `BaseOptions` rồi gọi `PoseLandmarker.create_from_options`, chế độ VIDEO, một người |
| Lúc nạp | Lần đầu phân tích ảnh ngoài. `Project.detect()` dùng khớp có sẵn cho mẫu Mochi | Khi chọn webcam, mở video hoặc chạy phép kiểm tra không thiết bị. Chỉ `PoseTracker` mới mở webcam. |
| Đầu ra | 17 mốc COCO, chọn 12, tính thêm 3. Dùng một lần để dựng tư thế gốc. | Tối đa 33 mốc của một người, chọn 17 để xem và 12 để điều khiển, cập nhật từng khung. |
| Nếu thiếu tệp | Tìm khớp theo hình học mặt nạ, cuối cùng dùng khung mẫu và cho sửa tay. | Báo cách nạp lại mô hình rồi chuyển sang chuột. Các chế độ còn lại vẫn dùng được. |

Hai mô hình tư thế lấy từ [gói ONNX Body7](https://download.openmmlab.com/mmpose/v1/projects/rtmposev1/onnx_sdk/rtmpose-m_simcc-body7_pt-body7_420e-256x192-e48f03d0_20230504.zip) và [gói Pose Landmarker Lite](https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task). [Bảng mã SHA-256](Report.md#kiem-tra-mo-hinh) ghi đúng tệp cần đối chiếu sau khi giải nén.

**Cách phân biệt ba phép kiểm tra.** Mã băm xác nhận đúng tệp. `--check-models` xác nhận hai thư viện thực thi được mô hình. [Phép đo trên mẫu](Report.md#kiem-tra-mo-hinh) mới cho biết tọa độ lệch bao nhiêu. Điểm tin cậy của mô hình và số pixel sai lệch là hai đại lượng khác nhau.

<a id="chuan-bi"></a>

## 5. Theo một ảnh từ ổ đĩa vào trình sửa

Ví dụ kiểm tra ở thư mục gốc, không mở cửa sổ hay camera.

```powershell
python main.py --image assets/samples/drawings/sample_paper_photo.jpg --photo --mode preview --auto 12 --export outputs/thu_anh --save outputs/thu_anh/khung
```

Ở chế độ tương tác, bấm **P** và chọn cùng tệp để xem từng bước, chỉnh mặt nạ rồi kéo khớp. Khi chạy `--auto`, ứng dụng chấp nhận gợi ý ban đầu và bỏ qua các màn hình này.

| Thứ tự | Tệp và hàm | Dữ liệu vào → công việc → dữ liệu ra |
| --- | --- | --- |
| 1 | [editor/character_input.py](../../src/editor/character_input.py) · `choose_character` | Chọn ảnh, ảnh giấy, nhân vật đã lưu, mẫu hoặc bút vẽ. Trường hợp vẽ tự do tạo giấy trắng 400 × 500. Trả ảnh kèm cờ lọc và nguồn. |
| 2 | [character/image_io.py](../../src/character/image_io.py) · `load_image` | `Path.read_bytes → np.frombuffer → cv2.imdecode(IMREAD_UNCHANGED)`. Ảnh xám thành BGR, 16 bit chia 257 thành 8 bit. Ảnh có alpha giữ BGRA. Tệp lỗi hoặc rỗng bị từ chối. |
| 3 | [character/project.py](../../src/character/project.py) · `open_character`, `prepare_drawing` | Dòng lệnh đi qua `open_character`. Giao diện gọi `prepare_drawing` với mảng vừa tạo. Kiểm tra ảnh trong suốt hoàn toàn trước khi sửa. |
| 4 | [character/image_filters.py](../../src/character/image_filters.py) · `resize_keep_ratio` | Đặt ảnh vào giữa khung 400 × 500. `s = min(400/W, 500/H)`. Nội suy theo diện tích khi thu, song tuyến tính khi phóng. Ảnh có alpha được nhân màu với alpha trước khi đổi cỡ. |
| 5 | [character/preparation.py](../../src/character/preparation.py) · `prepare_image` | Tách phần nội dung khỏi lề. Ảnh giấy dùng `fix_lighting` và `denoise`. Giữ riêng `original`, `drawing`, `cleaned`. Mặt nạ giấy dùng `cleaned`. Khi cần tách chủ thể, `needs_subject` chọn nhánh U²-NetP dùng nội dung của `drawing`. |
| 6 | [character/background_removal.py](../../src/character/background_removal.py) · `character_mask` | Nếu ảnh đã có độ trong suốt thì giữ nơi alpha dương. Nếu không, `_outline` đo màu bốn mép, dùng Otsu khi mép biến thiên mạnh. Trên giấy, `_bridge_gaps` nối nét ngắn trước khi đổ nước từ viền phụ. `mask` là mảng hai chiều `uint8`, 255 giữ, 0 bỏ. |
| 7 | [editor/mask_editor.py](../../src/editor/mask_editor.py) · `run_mask_screen` | Bấm `T` để tách chủ thể, `N` để lấy lại nét vẽ hoặc alpha. Chọn **Cọ vẽ** hoặc **Theo màu** bằng `C`. Đổi giữa kết quả, gốc và ảnh sau lọc bằng `Tab`. Chỉ cho xác nhận khi hộp bao rộng và cao ít nhất 2 px. |
| 8 | [editor/canvas.py](../../src/editor/canvas.py) · `MaskEditor` | `paint` nối nét khi kéo. `color_region` đổi con trỏ về ảnh, chọn các pixel cùng trạng thái mặt nạ và liên thông 4 với điểm bấm. So từng kênh BGR với điểm gốc bằng `FLOODFILL_FIXED_RANGE`, trả vùng chọn boolean. Bỏ lề và alpha bằng 0. |
| 9 | [editor/controls.py](../../src/editor/controls.py) · `History`, `preview` | Lưu tối đa 24 trạng thái cho từng màn hình. Ghép BGRA lên ô lưới hoặc nền sáng, tối. Thay đổi nền xem không đổi dữ liệu lưu. |
| 10 | [editor/workflow.py](../../src/editor/workflow.py) · `edit_character` | So sánh mặt nạ trước và sau. Chạy `Project.detect()` nếu chưa có gợi ý hoặc mặt nạ đổi. Giữ vị trí đã kéo khi điểm còn trên mặt nạ. |

**Ví dụ tọa độ.** Ảnh 800 × 600 thu vào khung 400 × 500 cho `s = 0,5`, `dx = 0` và `dy = 100`. Điểm (600, 200) trên ảnh gốc thành (300, 200) trên ảnh làm việc. Ở mức xem 50%, góc trên trái của hình đặt tại (324, 275) trong giao diện. Con trỏ ở (474, 375) sẽ sửa đúng vị trí này. `Studio.point()` đã xử lý kích thước thực của cửa sổ trước phép đổi trên.

**Hai chỗ dễ nhầm.** `PreparedImage.rgba` trả RGBA để bàn giao. `make_bgra()` dùng khi ghi PNG bằng OpenCV. `cleaned` phục vụ tách nền, còn màu nhân vật lấy từ `drawing`. Vì vậy có thể giữ họa tiết gốc khi thay đổi cách khử bóng.

<a id="khop"></a>

## 6. Từ mặt nạ đến 15 khớp

[rigging/image_pose.py](../../src/rigging/image_pose.py) trả `JointEstimate` với bảng khớp `joints`, nguồn `method`, lời nhắc `note` và tên các điểm cần xem lại `uncertain`.

| Bước trong tệp | Tác dụng |
| --- | --- |
| `estimate_joints` | Tìm hộp bao mặt nạ, kiểm tra kích thước và chọn nhánh nhận diện. |
| `_large_head` | Trên nhân vật đầu to, tìm chỗ thắt của dải pixel liền mạch qua tâm đầu. Mục đích là tránh lấy bề rộng găng tay rời hoặc eo bụng làm cổ. |
| `_pose_inputs` | Tô trắng nền ngoài mặt nạ. Thử thu phần đầu trên bản sao để mô hình nhận rõ thân và chân. Luôn còn lượt thử với tỷ lệ gốc nếu các lượt trước bị loại. |
| `_session` và `_predict` | Nạp ONNX, phóng vùng bao có đệm 1,25, chuyển BGR thành RGB, chuẩn hóa và đưa về `float32 [1,3,256,192]`. Đọc hai đầu ra `simcc_x` và `simcc_y`. |
| `_assemble` | Kiểm tra điểm tin cậy, khoảng cách khớp và tỷ lệ chi. Đưa mốc gần biên về mặt nạ. Gắn cờ nếu tin cậy thấp, nếu phải dời mốc hoặc phải nội suy đầu gối. Thêm `hip`, `neck` và `head_top`. |
| `_center_joint` | Trong `_assemble`, đo năm lát ngang qua khuỷu hoặc gối gần thẳng, lấy trung vị độ lệch và chỉ dịch ngang khi hai mép rõ. Bỏ qua chi có mốc cần kiểm tra. Không chạy trên các điểm người dùng đã kéo. |
| [rigging/mask_pose.py](../../src/rigging/mask_pose.py) · `suggest_joints` | Khi thiếu tệp, lỗi thư viện hoặc dự đoán không hợp lệ, tìm dải tay rộng nhất, vùng đầu, bề ngang thân và khe hai chân. Phù hợp nhất với tư thế dang tay ngang. |
| `fit_template` | Nếu hình học cũng không xác định được tư thế, co giãn khung tham chiếu vào hộp bao và đánh dấu cả 15 điểm. |

[editor/joint_editor.py](../../src/editor/joint_editor.py) vẽ kết quả. [JointEditor](../../src/editor/canvas.py) tìm điểm gần chuột nhất trong bán kính 14 px trên giao diện. Bấm `Tab` để chọn điểm, ưu tiên các điểm cam. Mũi tên dịch 1 px trên ảnh, giữ Shift để dịch 5 px. `Z` và `Y` hoàn tác, làm lại. `H` ẩn xương, `R` đặt lại gợi ý. Hai đầu của một xương phải khác nhau mới được đi tiếp.

Nếu màn hình ghi **Mochi** thì dữ liệu đến từ bộ khớp mẫu. **RTMPose** cho biết dự đoán mạng đã được chấp nhận. **Mặt nạ** và **Khung mẫu** là hai đường dự phòng. **Đã lưu** cho biết chương trình vừa đọc lại khớp từ tệp.

`Project.estimate.joints` giữ đề xuất ban đầu. `Project.joints` giữ kết quả đã sửa. Khi quay lại bước mặt nạ, chương trình ghi lại các chỉnh sửa trước khi rời màn hình. Khi xác nhận lại, `StageSession` được dựng lại với khớp hiện tại.

**Quy ước bên cơ thể.** Ảnh chính diện có `wrist_l` ở trái ảnh, tương ứng cổ tay phải nhân vật. `joint_label()` đổi thành tên theo cơ thể để hiển thị. Với webcam, người chơi giơ tay phải thì ảnh gương và điểm điều khiển cùng xuất hiện ở bên phải màn hình, tức nhánh `_r`. Đây là hai phép quy chiếu khác nhau.

<a id="anh-con"></a>

## 7. Từ mười xương đến mười lớp hình

[stage/session.py](../../src/stage/session.py) nhận ảnh làm việc, khớp, mặt nạ và cờ mẫu. `StageSession.update_mask` cắt lại lớp, tính giới hạn ngang của hông từ đường bao nhân vật. Khi đặt gốc theo chiều dọc, tính cả hai cổ chân và chừa 24 px dưới đáy mặt nạ gốc. Xem [ảnh kiểm tra tại hai mép](../experiments/2026-12-22/app_review/ket_qua.md).

1. [rigging/skeleton.py](../../src/rigging/skeleton.py) chứa `BONE_TABLE`. `Skeleton.__init__` dùng tọa độ đầu và cuối để tính độ dài, góc gốc, xương cha và độ dày. Khởi đầu từ hông, thân dẫn đến cổ, đầu và vai. Hai đùi gắn vào thân qua độ lệch từ hông giữa.
2. [rigging/body_parts.py](../../src/rigging/body_parts.py) nhận RGBA và xương. Trong `cut_parts`, hàm `_nearest` đo khoảng cách từ các điểm có alpha dương tới từng đoạn xương, xét tay và chân riêng.
3. [rigging/part_masks.py](../../src/rigging/part_masks.py) đo bề ngang thân, dùng `_seam` tìm đường liên tục theo độ tương phản ở cổ, vai và gấu áo. `_head_region` kiểm tra thành phần liên thông qua trục đầu. `_hanging_sleeve` lần theo vùng chứa cổ tay để giữ cả ngón tay bên dưới cạp quần khi tay buông và tách khỏi thân. `body_regions` trả vùng đầu, tay, chân và hai mép thân. Phần còn lại thuộc thân. `cover_joints` đệm phía thân dưới cằm, vai và hông. `cut_parts` đo khoảng cách đến nền bằng `cv2.distanceTransform`, rồi `joint_overlap` tạo đĩa chồng có mép mờ ở khuỷu và gối. Xem [ảnh các lớp](../experiments/2026-12-22/realtime_rigging/ket_qua.md) và [ca gập tay](../experiments/2026-12-22/limb_joints/ket_qua.md).
4. Mỗi `Part` giữ `image` BGRA gốc, `premultiplied` là bản màu đã nhân alpha để xoay, `origin` là góc trên trái của phần cắt trên ảnh làm việc và `anchor` là tọa độ khớp đầu trừ `origin`. Lớp trống bị bỏ qua.
5. Riêng Mochi có mặt nạ nguyên vẹn dùng `mochi_parts()` để đọc mười lớp gốc. Khi sửa mặt nạ mẫu, chương trình dùng lại `cut_parts` trên ảnh toàn thân để phản ánh đúng phần vừa tô hoặc xóa.

| Xương | Đầu → cuối | Xương cha | Độ dày cơ sở |
| --- | --- | --- | ---: |
| `torso` | `hip → neck` | Gốc | 70 px |
| `head` | `neck → head_top` | `torso` | 60 px |
| `upper_arm_l/r` | vai → khuỷu | `torso` | 26 px |
| `forearm_l/r` | khuỷu → cổ tay | cánh tay trên cùng bên | 24 px |
| `thigh_l/r` | hông từng bên → gối | `torso` | 30 px |
| `shin_l/r` | gối → cổ chân | đùi cùng bên | 26 px |

[Xem mười mặt nạ, chỗ nối và kết quả gập tay](../experiments/2026-12-22/motion_details/ket_qua.md).

<a id="dieu-khien"></a>

## 8. Bốn nguồn điều khiển dùng chung một cây xương

[stage/playback.py](../../src/stage/playback.py) gọi `get(app, t, mouse, keys)` trên nguồn đang chọn. Ba giá trị trả về là góc tuyệt đối tính theo độ, gốc hông trên sân khấu tính bằng pixel và tập các tay hợp lệ. Rỗng nghĩa là chưa có tay nào được dùng để chấm điểm. Trạng thái `hips_visible` được truyền thêm cho trò né vật cản.

| Nguồn và tệp | Cách tạo tư thế |
| --- | --- |
| [motion/mouse.py](../../src/motion/mouse.py) | Chọn bên tay theo vị trí chuột so với hông. `reach_angles` dùng động học nghịch hai đoạn. Phím trái hoặc phải dịch 8 px mỗi khung. Chuột và webcam dùng chung `StageSession.clamp_x` để giữ hông cách mỗi mép ít nhất 60 px và chừa thêm chỗ cho nhân vật rộng. |
| [motion/presets.py](../../src/motion/presets.py) | `PRESETS` đặt tên các bài. `_pose` trả góc tuyệt đối và gốc hông. `PresetSource.pose` chạy riêng từng bài hoặc nối 12 bài, mỗi bài 3 giây ở 1×. Bài vẫy hai tay đọc xuôi rồi ngược chuỗi JSON. Nếu thiếu tệp, danh sách còn 11 bài. |
| [stage/motion_picker.py](../../src/stage/motion_picker.py) | `draw_motion_list` tính tư thế thu nhỏ qua `Skeleton.pose`. `change_speed` giữ nguyên thời điểm trong bài khi đổi tốc độ. `Project.preset` và `Project.speed` giữ lựa chọn khi người dùng sửa khớp rồi quay lại. Khi đổi bài thủ công, `PresetSource.select` lấy góc từ các khớp đang hiển thị, sau đó `_blend` nối sang bài mới trong 0,35 giây ở 1×. |
| [motion/webcam.py](../../src/motion/webcam.py) | Lấy mốc đã lật gương, tách nhánh xem trước và nhánh điều khiển. Chỉ nhánh điều khiển dùng bộ lọc. |
| [motion/video.py](../../src/motion/video.py) | Đọc tệp trên máy, giữ chiều hình gốc, đo tư thế theo mốc thời gian của clip, dịch hông cả ngang và dọc. |
| [games/autoplayer.py](../../src/games/autoplayer.py) | Chỉ dùng khi chạy trò chơi tự động. Tay tiến tối đa 22 px mỗi bước hoặc gốc dịch tối đa 14 px mỗi bước để né vật cản. |

### Khi mở video chuyển động

1. [Hộp chọn tệp](../../src/ui/file_dialog.py) ưu tiên thư mục [test-app](../../test-app/README.md). [Sân khấu](../../src/stage/playback.py) phân biệt video với ảnh phông qua đuôi tệp. `_open_video` chỉ thay nguồn cũ khi đã mở được tệp và mô hình. `Project.motion_video` lưu đường dẫn trong phiên khi quay về sửa khớp.
2. [VideoSource](../../src/motion/video.py) mở tệp bằng OpenCV với FFmpeg, lấy FPS và số khung. `get` đổi số thứ tự khung sân khấu sang chỉ số khung nguồn. Một luồng chuẩn bị trước một khung. Nếu hai lần hiển thị dùng chung ảnh nguồn thì giữ nguyên cả xương và trạng thái lọc. `restart` đưa mốc thời gian của lượt mới lên sau lượt cũ, đặt lại bộ lọc và mốc hông.
3. `_read` giảm cạnh dài về tối đa 720 px. [PoseDetector.detect](../../src/motion/webcam_tracking.py) chạy MediaPipe Pose Landmarker Lite với `mirror=False`. Người quay mặt về máy có tay phải ở bên trái ảnh nên điểm 16 điều khiển `wrist_l`. Hình và mốc xem trước cùng chiều video.
4. [TrackedPose.update_pose](../../src/motion/pose_mapping.py) dùng chung cho webcam và tệp. Nhánh xem trước chỉ hiện điểm đủ tin cậy. Nhánh điều khiển làm mượt, đổi hướng sang góc và xác định tay hợp lệ. `VideoSource.track_root` còn lấy độ dịch dọc của hông để nhân vật nhảy. [Bảng xem trước](../../src/stage/webcam_preview.py) vẽ xương và thời lượng riêng khỏi [khung ghi MP4](../../src/stage/recording.py).
5. [main.py](../../main.py) nhận `--motion-video` để đọc clip. Kèm `--video` sẽ [dựng không cửa sổ](../../src/stage/headless.py) đủ một lượt, trừ khi chỉ định `--auto N`. [Ca kiểm tra tốc độ và điểm khuất](../../tests/motion/test_video.py) và [phép thử toàn luồng](../experiments/2026-12-22/video_motion/ket_qua.md) đối chiếu dữ liệu vào và ra.

### Theo một lần giơ tay phải của người chơi

1. `main._play_project` truyền hàm tạo `WebcamSource` cho `run_app`. Khi chọn Webcam, [PoseTracker](../../src/motion/webcam_tracking.py) nạp `PoseDetector` rồi mở `cv2.VideoCapture(0)`. Nguồn chuột và mẫu không mở camera.
2. `PoseTracker._grab` đọc ảnh BGR và ghi thời gian. `_detect` lấy ảnh mới nhất, gọi `PoseDetector.detect` để đổi sang RGB, bọc bằng `mp.Image` rồi chạy `detect_for_video` với mốc mili giây tăng dần. `read` trả ảnh lật và mốc `((1 − x, y), confidence)` cùng lượt. `None` nghĩa là đang chờ mẫu kế tiếp, giữ tư thế hiện tại. `(None, {})` nghĩa là mất ảnh hoặc ảnh đã quá 200 ms, xóa khớp hợp lệ. Mỗi luồng tự đóng tài nguyên khi nhận tín hiệu dừng.
3. Các cặp ID trái và phải của MediaPipe gồm vai 11/12, khuỷu 13/14, cổ tay 15/16, hông 23/24, gối 25/26 và cổ chân 27/28. Mũi 0, ngón trỏ 19/20 và mũi chân 31/32 bổ sung cho ảnh xem trước. Lấy giá trị thấp hơn của `visibility` và `presence`. Trường không được trả về được coi là 1 khi lấy giá trị thấp hơn.
4. [stage/webcam_preview.py](../../src/stage/webcam_preview.py) thu ảnh theo tỷ lệ vào khung 264 × 166 ở góc trên bên phải. `_overlay` nối các điểm nhìn thấy. Tâm hai vai làm cổ để nối với mũi. Vị trí trên video lấy trực tiếp từ lần đọc hiện tại.
5. `Smoother.update` lọc 12 mốc điều khiển. Hệ số tăng từ 0,5 đến 0,9 khi độ dịch chuẩn hóa tăng từ 0,02 tới 0,08. Mốc ngoài khung hoặc có độ tin cậy dưới 0,5 bị xóa khỏi trạng thái bộ lọc. `None` biểu thị thiếu dữ liệu. Điểm (0, 0) vẫn hợp lệ.
6. [motion/pose_mapping.py](../../src/motion/pose_mapping.py) tính hướng các xương bằng [motion/kinematics.py](../../src/motion/kinematics.py). Ví dụ khuỷu ở `(0.7, 0.5)` và cổ tay ở `(0.7, 0.2)` trên ảnh 640 × 480 cho vectơ (0, −144) px, góc −90°. `AngleHolder` giữ góc tối đa 10 khung khi mất dấu. Việc giữ góc chỉ phục vụ hình ảnh.
7. `RootTracker` lấy trung điểm hai hông hợp lệ đầu tiên làm mốc. Dịch ngang theo chênh lệch hoành độ chuẩn hóa nhân chiều rộng cảnh và hệ số 1,5. Mất hông giữ vị trí cuối. Mất ảnh 30 lượt liên tiếp hoặc lỗi nguồn sẽ giải phóng thiết bị và quay về chuột.

**Cùng thử bằng chuột.** `two_bone_ik` chặn khoảng cách đích trong khoảng mà hai đoạn tay có thể với tới. Định lý cos cho góc cánh tay trên. Từ khuỷu mới đến đích tính góc cẳng tay. Sau đó cả chuột lẫn webcam đều đi qua cùng hàm `Skeleton.pose`.

<a id="khung-hinh"></a>

## 9. Một khung hình đi từ góc xương đến điểm số

```text
playback._play
  ├─ Studio.events                     nhận phím và chuột
  ├─ source.get                        góc, gốc hông, tay hợp lệ
  ├─ StageSession.step
  │    ├─ Skeleton.pose                vị trí khớp, độ xoay so với gốc
  │    ├─ render_character
  │    │    ├─ part_matrix             ma trận affine từng lớp
  │    │    ├─ warp_part_roi           ảnh đã xoay và vị trí vùng cắt
  │    │    └─ cv2.multiply + cv2.add  ảnh BGR, alpha toàn thân, vùng tay nếu cần
  │    └─ advance                      xét chạm, vẽ mục tiêu, cập nhật điểm
  ├─ Recorder.write                    ghi khung BGR khi đang quay
  ├─ display.show và scoreboard        đưa ảnh và điểm lên vùng sân khấu
  └─ Studio.finish                     ghép giao diện và đổi kích thước theo cửa sổ
```

| Tệp | Chi tiết cần kiểm tra |
| --- | --- |
| [rigging/skeleton.py](../../src/rigging/skeleton.py) | `pose` duyệt cha trước con. Dịch và xoay độ lệch điểm đầu theo xương cha. Nếu có góc mới, dùng hiệu giữa góc mới và góc gốc. Thiếu góc thì theo xương cha sau khi hết thời gian giữ. |
| [rendering/affine.py](../../src/rendering/affine.py) | `part_matrix` đưa điểm neo cục bộ về khớp đích. `warp_part_roi` chiếu bốn góc, giới hạn vùng cần xử lý trong sân khấu và đổi gốc ma trận về vùng nhỏ. `warp_part` nội suy song tuyến tính trên màu đã nhân alpha. |
| [rendering/interpolation.py](../../src/rendering/interpolation.py) | `bilinear_sample` và `warp_inverse` trình bày phép nội suy và ánh xạ ngược bằng NumPy để đối chiếu. Luồng tương tác sử dụng OpenCV `warpAffine` cho 2D và `warpPerspective` cho 2.5D. |
| [rendering/perspective.py](../../src/rendering/perspective.py) | `StageView` giữ chế độ và góc máy. `joint_depths` suy ra độ nổi từ chiều dài xương. `Perspective.plane` lập ma trận chiếu mỗi lớp. `project` đưa các khớp ra màn hình, `unproject` đưa đích chuột về mặt phẳng cổ tay. `stage_background` dịch phông và đặt bóng. |
| [rendering/relief.py](../../src/rendering/relief.py) | `Part.relief` tạo và lưu bản đồ độ cao, pháp tuyến và màu vật liệu khi bật 2.5D. `surface` dịch họa tiết và tính sáng theo góc nhìn. `extrude` dựng cạnh bên và bổ sung alpha nhìn thấy. `cast_shadow` làm tối các lớp phía dưới. Khi mặt nạ thay đổi, `update_mask` dựng lại các `Part` và bỏ các bản đồ cũ. |
| [rendering/compositor.py](../../src/rendering/compositor.py) | `DRAW_ORDER` ghép lần lượt cẳng chân, đùi, thân, đầu, cánh tay trên, cẳng tay. `render_character` nội suy lớp đã nhân alpha, nhân nền với phần trong suốt rồi cộng màu lớp trong từng vùng. Giữ alpha trước khi vẽ trò chơi. `alpha_over` vẫn dùng cho ảnh BGRA thông thường ở trình sửa. |
| [rendering/scenery.py](../../src/rendering/scenery.py) | `load_background` cắt giữa theo tỉ lệ 4∶3, ghép vùng trong suốt lên trắng trước khi nội suy rồi tạo `CustomBackground`. `backdrop` lấy mảng BGR 800 × 600 của phông riêng hoặc nền có sẵn. Bộ nhớ đệm dùng chung chỉ giữ tài nguyên có sẵn. |
| [stage/session.py](../../src/stage/session.py) | `step` giữ `pose_joints` trước chiếu cho động tác mẫu. `joints`, `last_alpha` và `last_box` sau chiếu phục vụ va chạm. `redraw=True` khi người dùng đổi góc lúc tạm dừng, giữ nguyên điểm và bộ đếm. Đổi phông sẽ làm mới ảnh nền phóng rộng. |
| [ui/display.py](../../src/ui/display.py) | `bgr_to_surface` chuyển BGR sang RGB rồi tạo PyGame Surface. `show` vẽ ảnh. `close_display` xóa bộ nhớ đệm, gọi `pg.quit()`. |
| [stage/scoreboard.py](../../src/stage/scoreboard.py) | Vẽ đồng hồ, hệ số nhân, số mạng, trạng thái khiên, kết quả và nút chơi lại lên giao diện sau bước ghi hình. |
| [stage/game_audio.py](../../src/stage/game_audio.py) | Sinh các nốt ngắn bằng sóng sin, làm mềm đầu và cuối nốt. PyGame Mixer phát âm báo cho từng sự kiện. Không mở mic. |
| [ui/studio.py](../../src/ui/studio.py) | Khung thiết kế 1200 × 768. `STAGE` có góc (24, 100), kích thước 800 × 600. `viewport` giữ tỷ lệ. `zone` đăng ký vùng nhấn, `events` trả thao tác, `finish` vẽ thông báo, trợ giúp và lật bộ đệm hiển thị. |
| [ui/project_info.py](../../src/ui/project_info.py) | `TITLE_LINES` và `MEMBERS` giữ tên đề tài và từng cặp họ tên, MSSV theo bìa báo cáo. `welcome()` trong [editor/character_input.py](../../src/editor/character_input.py) gọi `draw_project_info()` để vẽ bảng cuối trang chủ. Bản Windows có sẵn dữ liệu này trong ứng dụng. |

### Hai phép xét chạm

**Đập chuột** dùng [whack_a_mole.py](../../src/games/whack_a_mole.py). `within_reach` giới hạn vùng sinh mục tiêu theo vai và độ dài tay. `hand_contact` nhận lớp alpha của cẳng tay đã xoay cùng độ dời. Các điểm hợp lệ phải nằm từ 15% cuối cẳng tay trở ra, có alpha lớn hơn 10 và cách tâm không quá 30 px. `check_hands` dừng sau lần trúng đầu tiên trong khung. Mục tiêu mới được chọn tránh điểm vừa chạm. Khi mất vai, khuỷu hoặc cổ tay thì tay bên đó không được tính.

`advance` đếm 1.350 bước. Hết thời gian của mục tiêu sẽ đặt lại chuỗi. `lifetime` giảm sau mỗi năm lần chạm trúng. `multiplier` tăng tại mốc 3 và 6 lần liên tiếp. Mỗi mục tiêu thứ năm có giá trị gốc 3 điểm. Đồng hồ đứng yên nếu webcam không thấy đủ khớp của bất kỳ tay nào.

**Né vật cản** dùng [obstacle_course.py](../../src/games/obstacle_course.py). `advance` tạo vật đầu ở khung 1. Các lần sau báo trước 21 khung. Tốc độ tăng từ 5 lên 9 px mỗi bước và khoảng cách hai lần thả giảm từ 50 xuống 34 khung. `rects_overlap` loại cặp hộp bao rời nhau. `_touches` kiểm tra alpha lớn hơn 10 trong ô 60 × 60. Nhặt khiên giúp đỡ một lần chạm. Sau khi đỡ hoặc mất mạng, `grace` giữ khoảng an toàn 27 bước. Mất một hông sẽ dừng vật rơi và bộ đếm. Né đủ 25 thùng hoặc mất ba mạng kết thúc lượt.

Các ngưỡng trên là cấu hình thử. Nhóm cần thống nhất lại nếu đổi hình nhân vật, tốc độ chơi hoặc đối tượng thử nghiệm.

<a id="luu"></a>

## 10. Ba cách giữ kết quả

### Lưu để chỉnh tiếp

[character/storage.py](../../src/character/storage.py) nhận `Project` và phông hiện tại khi nhấn **Ctrl+S**. `save_character` tạo một tệp riêng có đuôi `.sketchmotion` trong `outputs/characters/`. Dữ liệu JSON UTF-8 được ghi tạm rồi đổi tên. Hai lần lưu không ghi đè nhau.

| Trường | Nội dung và bên sử dụng |
| --- | --- |
| `format` | `SketchMotion/1`. `load_character` kiểm tra phiên bản trước khi giải mã. |
| `scene`, `origin`, `photo` | Phông (`valley`, `sunset`, `galaxy` hoặc `custom`), nguồn vẽ/tệp/mẫu và cờ xử lý ánh sáng. Dùng khi dựng lại `Project`. |
| `depth`, `yaw` | Cờ 2.5D và góc theo độ trong khoảng −42 đến +42. `null` nghĩa là tự xoay. Tệp cũ không có hai trường này sẽ mở ở 2D. `Project.view` cũng giữ lựa chọn khi quay lại sửa khớp. |
| `background` | Chỉ ghi khi `scene` là `custom`. Phông được nhúng dưới dạng PNG Base64 ba kênh, 800 × 600 px. Bộ đọc kiểm tra kích thước và số kênh, không đọc đường dẫn bên ngoài. Bản cũ của ứng dụng chỉ đọc được các tệp dùng phông có sẵn. |
| `original`, `mask` | PNG mã hóa Base64. Ảnh nguồn ở kích thước đã giải mã, mặt nạ nhị phân ở 400 × 500. Tệp có thể chứa ảnh riêng tư. |
| `suggested`, `joints` | Hai bảng tọa độ 15 khớp. `R` trả về gợi ý. Xác nhận dùng tọa độ đã chỉnh. |
| `uncertain` | Tên các điểm cần kiểm tra khi chưa được người dùng di chuyển. |

Mở bằng `L`, thả tệp hoặc dùng `--image`. Bộ đọc giới hạn 128 MiB mỗi tệp, 50 triệu pixel mỗi ảnh, kiểm tra kích thước, kênh, mặt nạ, tên và miền tọa độ. Khớp chỉnh không được trùng hai đầu cùng xương. Ứng dụng tái tạo ảnh làm việc và áp mặt nạ đã lưu, không chạy lại nhận diện khi người dùng chỉ mở tệp. Video, nguồn webcam và điểm trò chơi không nằm trong bản lưu.

### Xuất để bàn giao

[PreparedImage.export](../../src/character/preparation.py) ghi sáu tệp khi `--export` được chỉ định. Tên tệp cố định, nên dùng thư mục khác cho từng nhân vật.

| Tệp | Dữ liệu |
| --- | --- |
| `character_original.png` | Ảnh giải mã ở kích thước gốc, đã chuẩn hóa về 8 bit. Tệp đầu vào vẫn nằm nguyên ở vị trí cũ. |
| `character_cleaned.png` | Bản dùng cho phân tích sau thu phóng và lọc nếu có. |
| `character_mask.png` | Mảng một kênh, 500 hàng × 400 cột. 255 là giữ. |
| `character_rgba.png` | Màu từ ảnh làm việc và alpha sau sửa. OpenCV đọc lại bằng `IMREAD_UNCHANGED` theo thứ tự BGRA. |
| `character_joints.json` | 15 cặp x, y theo pixel ảnh làm việc. Dùng để kiểm tra hình học và vị trí sau kéo. |
| `character_transform.json` | Kích thước gốc, khung làm việc, `scale`, `dx`, `dy`, `content_xywh`, kích thước sân khấu, quy ước bên cơ thể, nguồn gợi ý và tên điểm đã sửa. |

### Xuất video MP4

1. [video_controls.py](../../src/stage/video_controls.py) nhận nút **Quay MP4** hoặc `R` qua [playback.py](../../src/stage/playback.py). Biểu tượng thư mục mở `outputs/videos/` trên Windows.
2. [recording.py](../../src/stage/recording.py) lấy chương trình FFmpeg từ `imageio-ffmpeg`. `Recorder.start` mở tệp tạm cùng thư mục đích. `write` truyền từng khung BGR liên tục qua đầu vào chuẩn. Không giữ cả bộ phim trong RAM. Sân khấu quay trước khi vẽ webcam, điểm, hộp thoại và nút.
3. FFmpeg mã hóa bằng `libx264`, CRF 18, `yuv420p` và `+faststart`. Khi dừng, `stop` đóng luồng, chờ tiến trình thành công rồi đổi tên tệp thành MP4. Video trống bị bỏ, tệp có sẵn không bị ghi đè. Âm thanh trò chơi chỉ phát trực tiếp.
4. `python main.py --sample --preset jacks --auto 150 --video outputs/videos/nhay.mp4` tạo 5 giây video không cần mở cửa sổ. Thêm `--save` nếu cần cả ảnh tĩnh. [Kiểm thử](../../tests/stage/test_recording.py) đọc lại MP4 bằng OpenCV và đối chiếu số khung, kích thước và vùng nền.

### Xuất ảnh khi chạy thử

[stage/headless.py](../../src/stage/headless.py) gọi cùng `StageSession.step` với thời gian mô phỏng `i / 30` giây. `--auto N` lưu mỗi `max(1, N // 4)` khung vào `--save` hoặc `outputs/previews/`. Với N = 12, tên ảnh có hậu tố 0000, 0003, 0006, 0009. Tốc độ mô phỏng này không đo hiệu năng webcam.

<a id="cong-cu"></a>

## 11. Tạo dữ liệu, vẽ tài nguyên và chạy thực nghiệm

Các lệnh dưới đây chạy từ gốc bằng `python -m`. Chỉ cần tạo lại tài nguyên khi muốn thay hình hoặc đo lại. Lệnh có ghi tệp nên dùng bản sao khi cần giữ kết quả đã đo.

| Tệp | Đầu vào và nội dung | Tác dụng và đường ra |
| --- | --- | --- |
| [tools/sample_drawings.py](../../tools/sample_drawings.py) | Mô tả các hình chữ nhật, hình tròn, nét và bảng màu. `character_ground_truth` tô đặc theo hình học. | Sinh hình áo trắng, mặt nạ đối chiếu và ảnh có bóng chéo, nhiễu Gaussian trong bộ nhớ. |
| [tools/make_samples.py](../../tools/make_samples.py) | Dùng bộ vẽ mẫu và `prepare_image`, `suggest_joints`. Tạo 30 mẫu góc bằng hàm sin. | Ghi `assets/samples/drawings/`, `assets/samples/expected/` và `assets/motions/wave_right_arm.json`. |
| [tools/art/mochi.py](../../tools/art/mochi.py) | Các nét vector, thứ tự lớp và tư thế chạy của Mochi. | `character_layers` tạo từng phần cho atlas. `sprint` cung cấp tư thế minh họa. |
| [tools/art/sketchbook.py](../../tools/art/sketchbook.py) | `cover` và `landscape` tạo nội dung hình bìa và phong cảnh. | Trả hình vector cho trình xuất tài nguyên. |
| [tools/art/ui_icons.py](../../tools/art/ui_icons.py) | Lưu hình logo và đường nét của các biểu tượng. | `icon_svg` tạo SVG đầu vào để kết xuất. |
| [tools/art/generate.py](../../tools/art/generate.py) | Dùng `resvg-py` để kết xuất các hình vector. | Ghi PNG vào `assets/characters/`, `backgrounds/`, `ui/` và `games/`. Bản chạy đọc PNG có sẵn. |
| [tools/download_models.py](../../tools/download_models.py) | Ba URL phát hành và mã xác minh đã nêu ở phần 4. | Ghi ba trọng số trong `assets/models/`. Nếu đã đúng phiên bản thì dùng tệp cũ. |
| [tools/demo.py](../../tools/demo.py) | Hình mẫu, mặt nạ, khớp tham chiếu và các bước biến đổi. | Tạo ảnh tổng hợp `outputs/previews/demo.png`. |
| [tools/experiments/benchmark.py](../../tools/experiments/benchmark.py) | Tách nền, xoay, ghép, lọc, hiệu năng, khớp hình học, ảnh chi tiết, hai trò chơi, pytest. | Ghi vào thư mục theo ngày trong [docs/experiments/](../experiments/) và `ket_qua_tong_hop.json`. Dữ liệu cũ cùng ngày có thể bị thay thế. |
| [tools/experiments/mask_and_collision.py](../../tools/experiments/mask_and_collision.py) | `foreground`, `fingertip` và `obstacles` đo áo trắng, sửa ngón tay và va chạm theo alpha. | Ghi minh chứng KT01, KT02, KT08 vào thư mục `mask_and_collision` theo ngày. |
| [tools/experiments/screenshots.py](../../tools/experiments/screenshots.py) | `capture` phát sự kiện PyGame, `simulated_camera` cung cấp ảnh và xương giả lập. | Ghi các màn hình vào `outputs/studio/` mà không cần thiết bị. |
| [tools/experiments/pose_models.py](../../tools/experiments/pose_models.py) | `drawings` tạo tám trường hợp. `distances` tính khoảng cách Euclid và tìm khớp lệch lớn nhất. `--reference` tải hai tệp thử từ Google, so mã băm rồi xử lý trong bộ nhớ. | Ghi `khop.png` và `sai_so.json` vào `outputs/pose_models/` hoặc thư mục `--out`. Mặc định thử MediaPipe bằng ảnh đen. Không truy cập camera. |
| [tools/build_windows.py](../../tools/build_windows.py) | Kiểm tra trọng số rồi đóng gói mã chạy, thư viện, phông, hình, FFmpeg và mô hình bằng PyInstaller. | Chạy thử EXE, xuất ba chế độ và một video ngắn trước khi đưa tệp ZIP vào `outputs/release/`. |

<a id="kiem-thu"></a>

## 12. Tìm lỗi theo dấu hiệu quan sát được

[pytest.ini](../../pytest.ini) đặt thư mục tìm kiếm là `tests/`. Chạy `python -m pytest -q` hoặc thay bằng đường dẫn một tệp trong bảng. Đối chiếu thêm [KT01–KT08](../../tests/README.md) và [bảng theo yêu cầu](Report.md#bang-48).

| Dấu hiệu | Nơi kiểm tra và mục đích |
| --- | --- |
| Áo trắng biến mất, sai màu hoặc sai kích thước | [test_background_removal.py](../../tests/character/test_background_removal.py) kiểm tra vùng kín. [test_preparation.py](../../tests/character/test_preparation.py) kiểm tra alpha, thu phóng, bộ lọc và dữ liệu xuất. |
| Tệp nhân vật mở ra khác trước | [test_storage.py](../../tests/character/test_storage.py) thử lưu hai lần, mở lại, khớp, mặt nạ và tệp sai định dạng. |
| Bút hoặc khớp lệch con trỏ | [test_canvas.py](../../tests/editor/test_canvas.py) kiểm tra tọa độ. [test_character_screens.py](../../tests/editor/test_character_screens.py) kiểm tra sự kiện. [test_mask_editing.py](../../tests/editor/test_mask_editing.py) kiểm tra nét sửa đi cùng bàn tay. |
| Nhận khớp sai, quay tay bị trượt | [test_image_pose.py](../../tests/rigging/test_image_pose.py) kiểm tra SimCC, thiếu mô hình, dáng gập tay. [test_mask_pose.py](../../tests/rigging/test_mask_pose.py) kiểm tra hình học. [test_joint_update.py](../../tests/rigging/test_joint_update.py) kiểm tra điểm neo mới. |
| Góc nhảy hoặc mất cổ tay | [test_kinematics.py](../../tests/motion/test_kinematics.py) kiểm tra phép tính góc. [test_pose_mapping.py](../../tests/motion/test_pose_mapping.py) kiểm tra tay chân và hông. [test_missing_wrist.py](../../tests/motion/test_missing_wrist.py) kiểm tra mốc mất và chạm giả. |
| Ảnh con có viền đen hoặc khớp hở | [test_affine.py](../../tests/rendering/test_affine.py) kiểm tra xoay và nội suy. [test_rest_pose.py](../../tests/rendering/test_rest_pose.py) đối chiếu hình ghép với hình gốc. |
| Góc nhìn lệch khi xoay, tay chạm sai đích | [test_perspective.py](../../tests/rendering/test_perspective.py) đối chiếu hai đầu từng xương với điểm chiếu. Xem [ảnh thử và số đo](../experiments/2026-12-22/character_relief/ket_qua.md). |
| Tính điểm sai | [test_whack_a_mole.py](../../tests/games/test_whack_a_mole.py) kiểm tra tay, [test_obstacle_course.py](../../tests/games/test_obstacle_course.py) kiểm tra vòng đời vật cản, [test_obstacle_collisions.py](../../tests/games/test_obstacle_collisions.py) kiểm tra khe hở và alpha. |
| Nút bấm, webcam hoặc lệnh khởi động lỗi | [test_navigation.py](../../tests/stage/test_navigation.py) kiểm tra thao tác qua các màn hình. [test_session.py](../../tests/stage/test_session.py) kiểm tra một khung. [test_webcam_preview.py](../../tests/stage/test_webcam_preview.py) kiểm tra gương, mốc, mất tín hiệu và giải phóng nguồn. [test_cli.py](../../tests/stage/test_cli.py) kiểm tra CLI và UTF-8. |

<a id="dong-goi"></a>

## 13. Dựng môi trường và bàn giao bản Windows

[requirements.txt](../../requirements.txt) chứa thư viện chạy và kiểm thử. Phiên kiểm chứng dùng Python 3.12.10 trên Windows. Từ thư mục chứa `main.py`, chạy lần lượt nếu thiết lập máy mới.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m tools.download_models
.\.venv\Scripts\python.exe main.py --check-models
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe main.py
```

Gọi thẳng Python của môi trường ảo nên không phụ thuộc thao tác kích hoạt trong PowerShell. Nếu chỉ muốn đóng gói, sau khi cài thư viện và tải ba mô hình, chạy tiếp hai lệnh dưới đây trong môi trường sạch.

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller
.\.venv\Scripts\python.exe -m tools.build_windows
```

- Giải nén **toàn bộ** `outputs/release/SketchMotion-Windows.zip` vào một thư mục có quyền ghi. Để `SketchMotion.exe` và `_internal/` cạnh nhau. Mở EXE hoặc thả ảnh lên EXE. `HUONG_DAN.txt` trong gói ghi phím tắt chính.
- Gói đi kèm ba trọng số. Không cần Python hoặc mạng cho các chức năng đã đóng gói. Không chép ảnh cá nhân, tập kiểm thử hay dữ liệu lưu của máy phát triển vào gói.
- [README.md](../../README.md) hướng dẫn sử dụng. [Report.md](Report.md) trình bày cơ sở, thiết kế, kết quả và giới hạn. [Report.docx](Report.docx) lưu bản Word gốc. [tasks/](../../tasks/README.md) phân công theo người. [docs/experiments/](../experiments/README.md) lưu dữ liệu và ảnh theo lần thực nghiệm.
- [.gitignore](../../.gitignore) tách mã, tài nguyên dùng chung khỏi môi trường cài đặt, tệp riêng, mô hình tải lại được và đầu ra cục bộ. `.gitkeep` chỉ giữ đường dẫn chưa có tài nguyên chung trong Git.
