# SketchMotion

[Chạy thử](#chay-thu) · [Tìm mã nguồn](#tim-tep) · [Dữ liệu xuất](#ban-giao) · [Báo cáo](docs/report/Report.md) · [Phân công](tasks/README.md)

Ứng dụng của nhóm 6, môn Xử lý ảnh số. Bạn có thể vẽ hoặc nhập một nhân vật, tách nền, kéo chỉnh khớp và điều khiển bằng chuột, động tác mẫu hoặc webcam.

**Trên Windows**, mở [SketchMotion.cmd](SketchMotion.cmd) hoặc thả ảnh lên biểu tượng này. Khi sửa mã, mở thư mục chứa [main.py](main.py) trong VS Code. Đây là thư mục gốc duy nhất của ứng dụng.

<a id="thu-muc"></a>

## Cấu trúc dự án

| Thư mục | Mở khi cần |
| --- | --- |
| [src/](src/) | Sửa các chức năng đang chạy trong ứng dụng. |
| [assets/](assets/) | Đổi nhân vật, động tác, phông nền, phông chữ hoặc hình của trò chơi. |
| [tests/](tests/README.md) | Tìm kiểm thử theo cùng tên nghiệp vụ trong `src/`. |
| [tools/](tools/) | Tải mô hình, tạo dữ liệu mẫu, đo kết quả và chụp minh họa. |
| [docs/](docs/) | Đọc [báo cáo](docs/report/Report.md) và [kết quả thực nghiệm](docs/experiments/README.md). |
| [tasks/](tasks/README.md) | Tra người phụ trách và checklist của từng phần. |
| [outputs/](outputs/) | Xem ảnh và dữ liệu xuất tạm thời trên máy. |

`assets/models/` chứa hai trọng số tải riêng. `assets/private/` dành cho ảnh cá nhân. `.venv/` là môi trường Python trên máy. Chạy `python -m src.paths` nếu cần tạo lại các thư mục dữ liệu cục bộ.

<a id="tim-tep"></a>

## Muốn sửa chức năng nào?

| Nghiệp vụ | Nơi bắt đầu đọc mã |
| --- | --- |
| [Nhân vật](src/character/) | [Đọc và chuẩn hóa ảnh](src/character/preparation.py), [tách nền](src/character/background_removal.py), [ghi nhớ ảnh và khớp](src/character/project.py) |
| [Trình chỉnh sửa](src/editor/) | [Thứ tự các bước](src/editor/workflow.py), [mở ảnh và vẽ](src/editor/character_input.py), [sửa mặt nạ](src/editor/mask_editor.py), [kéo khớp](src/editor/joint_editor.py) |
| [Khung xương](src/rigging/) | [RTMPose](src/rigging/image_pose.py), [ước lượng từ mặt nạ](src/rigging/mask_pose.py), [cây xương](src/rigging/skeleton.py), [cắt bộ phận](src/rigging/body_parts.py) |
| [Chuyển động](src/motion/) | [Chuột](src/motion/mouse.py), [động tác mẫu](src/motion/presets.py), [webcam](src/motion/webcam.py), [đổi điểm thành góc](src/motion/pose_mapping.py) |
| [Dựng hình](src/rendering/) | [Xoay từng bộ phận](src/rendering/affine.py), [ghép lớp và alpha](src/rendering/compositor.py), [phông nền](src/rendering/scenery.py) |
| [Sân khấu](src/stage/) | [Cập nhật một khung hình](src/stage/session.py), [phát và tạm dừng](src/stage/playback.py), [khung webcam](src/stage/webcam_preview.py) |
| [Trò chơi](src/games/) | [Đập chuột](src/games/whack_a_mole.py), [né vật cản](src/games/obstacle_course.py), [người chơi tự động](src/games/autoplayer.py) |
| [Giao diện chung](src/ui/) | [Cửa sổ, nút và phím tắt](src/ui/studio.py), [đổi ảnh sang PyGame và vẽ điểm](src/ui/display.py) |

**Một lần giơ tay đi qua những đâu?** [MediaPipe](src/motion/webcam_tracking.py) tìm khuỷu và cổ tay người chơi. [Bộ ánh xạ](src/motion/pose_mapping.py) tính hướng cẳng tay. [Cây xương](src/rigging/skeleton.py) giữ chiều dài tay của hình vẽ. [Bộ ghép ảnh](src/rendering/compositor.py) xoay cẳng tay và ghép lên nền. [Sân khấu](src/stage/session.py) dùng chính khung đó để chấm điểm.

[Đọc theo thứ tự xây dựng dự án và tra từng tệp](docs/report/huong_dan_ma_nguon.md)

<a id="chay-thu"></a>

## Chạy thử

**Bản Windows đã đóng gói.** Nếu có `SketchMotion-Windows.zip`, giải nén cả thư mục rồi mở `SketchMotion.exe`. Giữ `_internal/` cạnh tệp EXE. Hai mô hình đi kèm và chạy ngoại tuyến. [Cách tạo lại bản ZIP từ mã nguồn](docs/report/huong_dan_ma_nguon.md#dong-goi).

**Từ mã nguồn.** Mở terminal ở thư mục có `main.py`. Lệnh `--check-models` thử hai mô hình trên ảnh có sẵn mà không mở thiết bị.

```bash
python -m pip install -r requirements.txt
python -m tools.download_models
python main.py --check-models
python main.py
```

| Muốn thử | Lệnh |
| --- | --- |
| Vào thẳng sân khấu bằng bộ khớp có sẵn | `python main.py --sample` |
| Thử cả nhận khớp ảnh và webcam | `python main.py --image assets/characters/mochi.png --source webcam` |
| Hiệu chỉnh ảnh có bóng và xuất dữ liệu | `python main.py --image assets/samples/drawings/sample_paper_photo.jpg --photo --export outputs/nhan_vat` |
| Né vật cản bằng phím mũi tên | `python main.py --sample --mode obstacle` |
| Chạy tự động không mở cửa sổ | `python main.py --sample --mode whack --auto 600` |

Trên Windows, nếu dùng môi trường ảo đã cài trong thư mục dự án, thay `python` bằng `.\.venv\Scripts\python.exe`.

| Màn hình | Thao tác |
| --- | --- |
| Nhân vật | Chọn **Vẽ trực tiếp**, **Mở hình vẽ** (`O`), **Mở ảnh chụp bản vẽ** (`P`) hoặc **Dùng mẫu Mochi** (`M`). Bạn cũng có thể bấm lên hình mèo Mochi để mở mẫu. Có thể kéo ảnh vào cửa sổ. Hộp chọn tệp cần Tk. |
| Vẽ | Chọn một trong 12 màu, kéo thanh cỡ cọ hoặc lăn chuột. Chuột phải tẩy nhanh. `Z` và `Y` hoàn tác và làm lại. `C` xóa bản vẽ. |
| Tách nền | Tô hoặc xóa mặt nạ. Dùng `Tab` so sánh với ảnh gốc và ảnh sau lọc nếu có. `-` và `+` thay đổi tỷ lệ xem. Bấm **Tự nhận khớp** để phân tích ảnh. |
| Khung xương | Xem phương pháp đã dùng, rê chuột xem tên khớp. Kiểm tra các điểm cam và kéo để chỉnh. `Tab` chọn điểm, ưu tiên điểm cam. Mũi tên dịch 1 px, giữ Shift để dịch 5 px. `Z` và `Y` hoàn tác và làm lại. `R` đặt lại, `H` ẩn hoặc hiện xương. |
| Sân khấu | `1` xem thử, `2` đập chuột, `3` né vật cản. `Tab` đổi nguồn. Khi dùng chuột, phím trái và phải dịch nhân vật. Chọn phông thung lũng ban ngày, hoàng hôn hoặc đêm trăng. `Space` tạm dừng hoặc tiếp tục. **Sửa khớp** giữ ảnh, mặt nạ và lựa chọn sân khấu, lượt chơi bắt đầu lại. |

Dùng `Enter` để sang bước tiếp theo, `Backspace` để quay lại, `F1` để xem trợ giúp và `Esc` để thoát. Bấm **Trang chủ**, logo SketchMotion hoặc phím `Home` để quay về màn hình chọn nhân vật. Khi [tạm dừng](docs/experiments/2026-12-20/editor_and_webcam/paused.png), chọn **Trang chủ** để kết thúc lượt chơi hoặc **Tiếp tục** để chơi tiếp. Về trang chủ từ sân khấu sẽ bỏ các chỉnh sửa chưa lưu.

[Vùng vẽ](docs/experiments/2026-12-20/editor_and_webcam/drawing.png) · [Tách nền](docs/experiments/2026-12-20/editor_and_webcam/mask.png) · [Sửa khớp](docs/experiments/2026-12-20/editor_and_webcam/skeleton.png) · [Sân khấu](docs/experiments/2026-12-20/editor_and_webcam/stage.png)

## Thêm ảnh làm phông nền

1. Ở **Sân khấu**, chọn [**Phông nền → Thêm ảnh**](docs/experiments/2026-12-22/character_editor/stage.png), nhấn `B` hoặc kéo ảnh PNG, JPG, WebP, BMP vào cửa sổ.
2. Ảnh vừa thêm được chọn ngay. Bấm ảnh thu nhỏ để đổi phông. Nếu có nhiều ảnh, dùng hai mũi tên để xem tiếp. Bạn có thể quay lại **Sửa khớp** rồi trở về sân khấu mà vẫn giữ các phông đã thêm.
3. Nhấn `Ctrl+S` để lưu **phông đang chọn** cùng nhân vật. Khi về trang chủ, những phông khác trong phiên sẽ được bỏ khỏi danh sách. Tệp ảnh của bạn vẫn nguyên vẹn.

Ảnh tỉ lệ 4∶3, chẳng hạn 1600 × 1200 px, sẽ hiện trọn vẹn. Ứng dụng cắt giữa ảnh khác tỉ lệ rồi đưa về 800 × 600 px. Phần trong suốt được đặt trên nền trắng.

## Lưu và mở lại nhân vật

[Xem vị trí nút mở và lưu](docs/experiments/2026-12-22/character_editor/ket_qua.md)

1. Trong **Sân khấu**, bấm **Lưu** hoặc `Ctrl+S`. Mỗi lần lưu tạo một tệp `.sketchmotion` riêng trong `outputs/characters/`.
2. Bấm `Home` rồi chọn **Mở nhân vật đã lưu** hoặc nhấn `L`. Bạn cũng có thể thả tệp vào màn hình chọn ảnh, hoặc mở bằng `python main.py --image "duong-dan.sketchmotion"`.
3. Kiểm tra khớp đã chỉnh và nhấn `Enter` để tiếp tục. `Backspace` quay lại sửa mặt nạ.

Tệp này chứa ảnh gốc, mặt nạ, khớp gợi ý, khớp đã chỉnh và phông nền. Nếu dùng phông riêng, tệp lưu cả phần ảnh đang hiện trên sân khấu nên vẫn mở được khi chuyển máy. Điểm của lượt trước và video webcam không được lưu. Hãy kiểm tra cả ảnh nhân vật và phông riêng trước khi chia sẻ. Git bỏ qua tệp này.

## Nhận khớp trên máy

[Cách nạp trọng số](docs/report/huong_dan_ma_nguon.md#mo-hinh) · [Đo sai số trên hình vẽ và ảnh người](docs/report/Report.md#kiem-tra-mo-hinh)

| Muốn kiểm tra | Tệp mô hình | Mã xử lý |
| --- | --- | --- |
| Khớp trên hình vẽ | `assets/models/rtmpose-m.onnx` | [RTMPose-M](src/rigging/image_pose.py) lấy 12 trong 17 mốc. Ứng dụng tính thêm 3 điểm để tạo 15 khớp và [10 xương](src/rigging/skeleton.py). |
| Tư thế người qua webcam | `assets/models/pose_landmarker_lite.task` | [MediaPipe Pose Landmarker Lite](src/motion/webcam_tracking.py) trả 33 mốc. [WebcamSource](src/motion/webcam.py) chọn tối đa 17 mốc để [vẽ lên video](src/stage/webcam_preview.py), trong đó 12 mốc dùng để [điều khiển tay, chân, thân và hông](src/motion/pose_mapping.py). |

- **Ảnh tĩnh** dùng [RTMPose-M](https://github.com/open-mmlab/mmpose/blob/main/configs/body_2d_keypoint/rtmpose/README.md) qua ONNX Runtime trên CPU. Nên chọn ảnh một nhân vật toàn thân, tương phản với nền. Hệ thống lấy 12 điểm tay và chân, tính thêm hông giữa, cổ và đỉnh đầu cho 10 xương. Xem [mã nhận diện](src/rigging/image_pose.py).
- **Khi khó nhận diện**, ứng dụng hiển thị nguồn **Mặt nạ** hoặc **Khung mẫu** để người dùng chỉnh tay. Mochi dùng bộ khớp và các lớp vẽ sẵn. Muốn thử mô hình trên hình riêng, chọn **Mở hình vẽ**.
- **Webcam** dùng [MediaPipe Pose Landmarker Lite](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker/python). Chọn nguồn Webcam hoặc chạy `python main.py --sample --source webcam`. Camera chỉ mở khi chọn nguồn này. [Góc trên bên phải](docs/experiments/2026-12-22/character_editor/webcam_simulated.png) hiển thị ảnh lật gương và xương theo tư thế của bạn. Nếu chưa rõ tư thế, hãy lùi lại để camera thấy đủ tay chân. Phím cách dừng cả chuyển động lẫn hình xem trước. Đổi sang Chuột hoặc Mẫu để tắt camera. Nếu mở thất bại, ứng dụng thông báo và chuyển về chuột.
- [Trình tải mô hình](tools/download_models.py) lấy trọng số từ OpenMMLab và Google, lưu trong `assets/models/`. Sau khi tải, cả hai nhánh chạy tại máy, không gửi ảnh đi. Dựng lại minh họa chỉ cần cài thêm `resvg-py` rồi chạy `python -m tools.art.generate`. Phông [Be Vietnam Pro](https://fonts.google.com/specimen/Be+Vietnam+Pro) kèm [giấy phép OFL](assets/ui/fonts/OFL-BeVietnamPro.txt).

**Khi mất khớp.** Trò đập chuột chỉ xét tay có đủ vai, khuỷu và cổ tay. Thiếu một trong hai hông thì trò né giữ nguyên vật rơi và điểm đến khi thấy đủ hông.

**Điều khiển toàn thân.** Đứng trong khung để thấy cả đầu gối và cổ chân. Khi webcam mất tín hiệu 30 khung liên tiếp, ứng dụng chuyển sang chuột. Chọn lại **Webcam** để kết nối lại. Nguồn **Mẫu** phát vẫy tay, gập khuỷu, dang tay và dịch ngang, sau đó phát chuỗi JSON nếu có.

**Đập chuột.** Mục tiêu chỉ nhận chạm từ vùng bàn tay có độ phủ trên 10/255. [Kiểm thử](tests/games/test_whack_a_mole.py) gồm cả đầu ngón tay đã xoay, vùng bị xóa và hai tay cùng chạm.

**Luật thử nghiệm CN08.** Vật cản màu cam 60 × 60 px xuất hiện mỗi 50 khung và rơi 5 px/khung. Chạm vùng alpha lớn hơn 10/255 làm vật đổi đỏ và ghi một va chạm. Vật qua đáy nhân vật mà chưa chạm được cộng một điểm. Cùng một vật không ghi điểm hai lần. Nhóm cần xác nhận luật và ngưỡng trước khi chốt.

<a id="ban-giao"></a>

## Dữ liệu nhân vật sau khi xuất

Chạy `python main.py --export outputs/nhan_vat` để lưu sau khi xác nhận khớp. Với `--auto` hoặc `--sample`, dữ liệu được lưu ngay sau khi gợi ý khớp. Dùng thư mục riêng cho từng lần xuất vì tên tệp cố định. `--save` chỉ định nơi lưu khung hình tự động.

| Tệp hoặc thuộc tính | Quy ước |
| --- | --- |
| `character_original.png`, `character_cleaned.png` | Ảnh nguồn đã giải mã ở kích thước gốc và ảnh phân tích trên khung 400 × 500 px. Tệp nguồn trên đĩa giữ nguyên. |
| [Mặt nạ mẫu](assets/samples/expected/sample_character_mask.png) | `character_mask.png` có dạng (500, 400) uint8. 0 là nền, 255 là vùng giữ lại. |
| [RGBA mẫu](assets/samples/expected/sample_character_rgba.png) | `character_rgba.png` lưu ảnh màu với alpha đã nhân mặt nạ. `PreparedImage.rgba` và `cut_parts` dùng RGBA uint8 (500, 400, 4). OpenCV đọc PNG thành BGRA với `IMREAD_UNCHANGED`. |
| [Phép đổi mẫu](assets/samples/expected/sample_character_transform.json) | `character_transform.json` lưu kích thước theo thứ tự rộng, cao, vùng nội dung (x, y, rộng, cao), hệ số s và độ dời dx, dy. Từ nguồn đến ảnh làm việc dùng (s·x + dx, s·y + dy). Lề không nhận nét tô. Khi xuất qua main.py, `joint_estimation` ghi nguồn gợi ý, khớp ban đầu cần kiểm tra và khớp đã sửa. |
| [Khớp mẫu](assets/samples/expected/sample_character_joints.json) | `character_joints.json` chứa 15 cặp (x, y) theo pixel ảnh làm việc. Nhìn chính diện, bên trái cơ thể nằm bên phải ảnh (khóa cũ `_r`), bên phải cơ thể ở bên trái ảnh (`_l`). Tệp phép đổi ghi rõ ánh xạ này. |
| `StageSession.step` | Cảnh 800 × 600 px, gốc trên trái, x sang phải, y xuống. Khung BGR uint8, `last_alpha`, `last_box`, `joints` và điểm cùng lượt. Hộp bao là `None` khi không có vùng hợp lệ. Khớp webcam thiếu dùng `None`, không gán (0, 0). |

Sửa mặt nạ trước khi dựng xương sẽ cập nhật gợi ý khớp. Khi tích hợp sau khi dựng xương, gọi `app.update_mask(mask)` để cắt lại ảnh con từ màu gốc. [Quy trình](src/character/preparation.py) giữ ảnh nguồn độc lập với ảnh dùng để tách nền.

## Kiểm tra và thực nghiệm

`python -m tools.experiments.pose_models` chạy tám trường hợp hình vẽ và kiểm tra ảnh đen. Thêm `--reference` để tải ảnh người công khai cùng tọa độ kiểm thử MediaPipe do Google cung cấp. Cả hai cách đều không mở webcam. Xem `outputs/pose_models/` hoặc [ảnh đã đối chiếu](docs/experiments/2026-12-22/pose_models/khop.png).

| Mục đích | Lệnh |
| --- | --- |
| Kiểm tra toàn bộ | `python -m pytest tests -q` |
| Kiểm tra một phần | `python -m pytest tests/rigging -q` |
| Xuất ảnh minh họa sáu bước | `python -m tools.demo` |
| Chụp giao diện với webcam mô phỏng | `python -m tools.experiments.screenshots` |
| Tạo lại [ảnh thử](assets/samples/drawings/), [kết quả đối chiếu](assets/samples/expected/) và [động tác](assets/motions/) | `python -m tools.make_samples` |
| Ghi lại kết quả thực nghiệm trong `docs/experiments/` | `python -m tools.experiments.benchmark` |
| Ghi minh chứng tách nền, sửa mặt nạ và va chạm | `python -m tools.experiments.mask_and_collision` |

Các lệnh tạo lại dữ liệu sẽ ghi vào thư mục tương ứng. [Kết quả đã lưu](docs/experiments/ket_qua_tong_hop.json) và [minh chứng KT01, KT02, KT08](docs/experiments/2026-12-20/mask_and_collision/ket_qua.md) dùng dữ liệu mẫu. Webcam vật lý và ảnh chụp giấy thật vẫn cần kiểm tra.

## Báo cáo

- [Hướng dẫn mã nguồn](docs/report/huong_dan_ma_nguon.md) đi từ lúc dựng dự án đến từng hàm, tài nguyên và dữ liệu trung gian.
- [Report.md](docs/report/Report.md) là bản nguồn để cập nhật nội dung.
- [Report.docx](docs/report/Report.docx) là bản Word gốc cần giữ nguyên.
