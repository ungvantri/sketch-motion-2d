# SketchMotion

[Chạy thử](#chay-thu) · [Tìm mã nguồn](#tim-tep) · [Dữ liệu xuất](#ban-giao) · [Báo cáo](docs/report/) · [Phân công](tasks/README.md)

Ứng dụng của nhóm 6, môn Xử lý ảnh số. Bạn có thể vẽ hoặc nhập một nhân vật, tách nền, kéo chỉnh khớp và điều khiển bằng chuột, động tác mẫu, webcam hoặc video có sẵn.

Bảng tên đề tài, họ tên và MSSV của ba thành viên nhóm 6 luôn hiện ở cuối cửa sổ, kể cả khi mở trợ giúp hoặc tạm dừng. Video xuất chỉ ghi vùng sân khấu 800 × 600 px.

**Trên Windows**, mở [SketchMotion.cmd](SketchMotion.cmd) hoặc thả ảnh lên biểu tượng này. Khi sửa mã, mở thư mục chứa [main.py](main.py) trong VS Code. Đây là thư mục gốc duy nhất của ứng dụng.

## Mở ảnh nhân vật

1. Thả ảnh toàn thân hoặc nhấn `O` để chọn ảnh. Ứng dụng tách nền trên máy. Ở **Tách nền**, nhấn `S` để lưu PNG trong suốt vào `outputs/cutouts/` với kích thước ảnh gốc, hoặc `Enter` để tự nhận khớp.
2. Tại **Khung xương**, kéo chỉnh khớp nếu cần. Bấm `C` để **Sửa đường cắt** nếu tay dính vào áo hoặc gấu áo dính vào quần. Chọn bộ phận cần giữ rồi tô bằng chuột trái. Chuột phải trả vùng tô về cách cắt tự động. Lăn chuột đổi cỡ cọ, `Space` xem riêng bộ phận, `Z` và `Y` để hoàn tác và làm lại.
3. Nhấn `Enter` để áp dụng hoặc `Backspace` để hủy lần sửa. Từ **Khung xương**, nhấn `Enter` để vào sân khấu. `Ctrl+S` lưu bản riêng có cả đường cắt đã sửa.
4. Trong **Xem thử → Chuột**, nhân vật giữ tư thế của ảnh khi vào sân khấu. Kéo từng cổ tay bằng chuột trái rồi thả để giữ dáng. Nhấp chuột phải trên sân khấu để trả cả hai tay về tư thế gốc. Khi chơi **Đập chuột**, chỉ cần rê chuột tới mục tiêu.

<a id="thu-muc"></a>

## Cấu trúc dự án

| Thư mục | Mở khi cần |
| --- | --- |
| [src/](src/) | Sửa các chức năng đang chạy trong ứng dụng. |
| [assets/](assets/) | Đổi nhân vật, động tác, phông nền, phông chữ hoặc hình của trò chơi. |
| [tests/](tests/README.md) | Tìm kiểm thử theo cùng tên nghiệp vụ trong `src/`. |
| [test-app/](test-app/README.md) | Video nhảy dang tay chân để thử ngay trên sân khấu, kèm nguồn và giấy phép. |
| [tools/](tools/) | Tải mô hình, tạo dữ liệu mẫu, đo kết quả và chụp minh họa. |
| [docs/](docs/) | Đọc [báo cáo](docs/report/). |
| [tasks/](tasks/README.md) | Tra người phụ trách và checklist của từng phần. |
| [outputs/](outputs/) | Xem ảnh và dữ liệu xuất tạm thời trên máy. |

`assets/models/` chứa bảy tệp trọng số tải riêng. `assets/private/` dành cho ảnh cá nhân. `.venv/` là môi trường Python trên máy. Chạy `python -m src.paths` nếu cần tạo lại các thư mục dữ liệu cục bộ.

<a id="tim-tep"></a>

## Muốn sửa chức năng nào?

| Nghiệp vụ | Nơi bắt đầu đọc mã |
| --- | --- |
| [Nhân vật](src/character/) | [Đọc và chuẩn hóa ảnh](src/character/preparation.py), [tách nền](src/character/background_removal.py), [ghi nhớ ảnh và khớp](src/character/project.py) |
| [Trình chỉnh sửa](src/editor/) | [Thứ tự các bước](src/editor/workflow.py), [mở ảnh và vẽ](src/editor/character_input.py), [sửa mặt nạ](src/editor/mask_editor.py), [kéo khớp](src/editor/joint_editor.py) |
| [Khung xương](src/rigging/) | [RTMPose](src/rigging/image_pose.py), [ước lượng từ mặt nạ](src/rigging/mask_pose.py), [cây xương](src/rigging/skeleton.py), [cắt bộ phận](src/rigging/body_parts.py) |
| [Chuyển động](src/motion/) | [Chuột](src/motion/mouse.py), [động tác mẫu](src/motion/presets.py), [webcam](src/motion/webcam.py), [video](src/motion/video.py), [đổi điểm thành góc](src/motion/pose_mapping.py) |
| [Dựng hình](src/rendering/) | [Xoay từng bộ phận](src/rendering/affine.py), [biến dạng vùng vai](src/rendering/shoulder.py), [ghép lớp và alpha](src/rendering/compositor.py), [phông nền](src/rendering/scenery.py) |
| [Sân khấu](src/stage/) | [Cập nhật một khung hình](src/stage/session.py), [phát và tạm dừng](src/stage/playback.py), [khung webcam](src/stage/webcam_preview.py) |
| [Trò chơi](src/games/) | [Đập chuột](src/games/whack_a_mole.py), [né vật cản](src/games/obstacle_course.py), [người chơi tự động](src/games/autoplayer.py) |
| [Giao diện chung](src/ui/) | [Cửa sổ, nút và phím tắt](src/ui/studio.py), [đổi ảnh sang PyGame và vẽ điểm](src/ui/display.py) |

**Một lần giơ tay đi qua những đâu?** [MediaPipe](src/motion/webcam_tracking.py) tìm khuỷu và cổ tay người chơi. [Bộ ánh xạ](src/motion/pose_mapping.py) tính hướng cẳng tay. [Cây xương](src/rigging/skeleton.py) giữ chiều dài tay của hình vẽ. [Bộ ghép ảnh](src/rendering/compositor.py) xoay cẳng tay và ghép lên nền. [Sân khấu](src/stage/session.py) dùng chính khung đó để chấm điểm.

<a id="chay-thu"></a>

## Chạy thử

**Bản Windows đã đóng gói.** Nếu có `SketchMotion-Windows.zip`, giải nén cả thư mục rồi mở `SketchMotion.exe`. Giữ `_internal/` cạnh tệp EXE. Bảy mô hình đi kèm và chạy ngoại tuyến. Tạo gói bằng [tools/build_windows.py](tools/build_windows.py).

**Từ mã nguồn.** Mở terminal ở thư mục có `main.py`. Lệnh `--check-models` thử bảy mô hình trên ảnh có sẵn mà không mở thiết bị.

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

**Để tay chân tách sạch hơn**, chọn hình chính diện, hai tay cách thân và hai chân có khoảng hở. Ở bước Khung xương, đặt vai tại chỗ nối tay áo, hông gần cạp quần, khuỷu và gối tại chỗ cần gập. Nếu còn vướng áo khi xoay, bấm **Sửa khớp** để điều chỉnh. Ảnh một lớp thiếu phần bị tay che nên có thể còn viền khi đổi tư thế.

Với ảnh chụp có tay buông sát thân, ứng dụng kết hợp phân vùng tay áo, da và vị trí xương để giữ ngón tay trên lớp cẳng tay. Khi nâng tay, phần vải bị che được ước lượng từ vùng áo hoặc quần sát bên. Tay đút túi, tóc dài và túi xách che ngang hông vẫn có thể gây lỗi. Nhấn `C` ở **Khung xương** để sửa đường cắt, rồi kéo cổ tay trong **Xem thử** để kiểm tra.

Khi thấy rõ khe nách và đo được bề rộng tay áo, ứng dụng tự làm mềm phần nối giữa vai và thân khi nâng tay. Nếu bạn tô sửa đường cắt ngay vùng vai, ứng dụng ưu tiên nét sửa ở bên đó. Để dùng lại chế độ tự động, xóa nét sửa bằng chuột phải trong **Sửa đường cắt**.

**Nếu đang dùng nhân vật đã lưu**, mở lại tệp `.sketchmotion` để giữ các điểm đã chỉnh. Khi vào sân khấu, ứng dụng chia lại tay chân theo khớp đó. Muốn thử cách căn giữa khuỷu và gối mới, mở lại ảnh gốc bằng `O`, kiểm tra mặt nạ rồi chọn **Tự nhận khớp**.

| Màn hình | Thao tác |
| --- | --- |
| Nhân vật | Chọn **Vẽ trực tiếp**, **Mở ảnh hoặc hình vẽ** (`O`), **Mở ảnh chụp bản vẽ** (`P`) hoặc **Dùng mẫu Mochi** (`M`). Bạn cũng có thể bấm lên hình mèo Mochi để mở mẫu. Có thể kéo ảnh vào cửa sổ. Hộp chọn tệp cần Tk. |
| Vẽ | Chọn một trong 12 màu, kéo thanh cỡ cọ hoặc lăn chuột. Chuột phải tẩy nhanh. `Z` và `Y` hoàn tác và làm lại. `C` xóa bản vẽ. |
| Tách nền | Chọn **Cọ vẽ** hoặc **Theo màu** bằng `C`. `Tab` hiện ảnh gốc và ảnh sau lọc nếu có. `-` và `+` thay đổi tỷ lệ xem. Bấm **Tự nhận khớp** để phân tích ảnh. |
| Khung xương | Xem phương pháp đã dùng, rê chuột xem tên khớp. Kiểm tra các điểm cam và kéo để chỉnh. `Tab` chọn điểm, ưu tiên điểm cam. Mũi tên dịch 1 px, giữ Shift để dịch 5 px. `Z` và `Y` hoàn tác và làm lại. `R` đặt lại, `H` ẩn hoặc hiện xương. |
| Sân khấu | `1` xem thử, `2` đập chuột, `3` né vật cản. `Tab` đổi nguồn. Khi dùng chuột, phím trái và phải dịch nhân vật. Chọn phông thung lũng ban ngày, hoàng hôn hoặc đêm trăng. `Space` tạm dừng hoặc tiếp tục. **Sửa khớp** giữ ảnh, mặt nạ và lựa chọn sân khấu, lượt chơi bắt đầu lại. |

Dùng `Enter` để sang bước tiếp theo, `Backspace` để quay lại, `F1` để xem trợ giúp và `Esc` để thoát. Bấm **Trang chủ**, logo SketchMotion hoặc phím `Home` để quay về màn hình chọn nhân vật. Khi tạm dừng, chọn **Trang chủ** để kết thúc lượt chơi hoặc **Tiếp tục** để chơi tiếp. Về trang chủ từ sân khấu sẽ bỏ các chỉnh sửa chưa lưu.

### Sửa nền còn dính và khôi phục nét

**Ảnh người thật, sân bóng hoặc phông nhiều chi tiết.** Bấm `O` hoặc thả ảnh vào cửa sổ. Nếu app vẫn giữ cả phông, bấm **Tách chủ thể** (`T`) bên dưới nút thu phóng. **Tách nét vẽ** (`N`) quay lại cách phân vùng theo màu giấy. Với PNG đã trong suốt, `N` khôi phục alpha gốc. `Z` hoàn tác được cả lần tách lại.

Ứng dụng ưu tiên một chủ thể liền khối. Ảnh đông người hoặc có đồ vật chạm vào người vẫn có thể cần sửa bằng cọ. Nếu máy báo thiếu mô hình, chạy `python -m tools.download_models` từ thư mục gốc rồi nhấn `T`.

- **Nền còn kẹt giữa tay và thân**. Chọn **Theo màu → Xóa bớt** và bấm vào vùng thừa. Giảm **Độ lệch màu** nếu vùng xóa lan quá xa. `Z` hoàn tác và `Y` làm lại.
- **Mất nét hoặc mất mảng áo**. Bấm `Tab` về **Ảnh gốc**, chọn **Tô thêm** rồi bấm vào phần cần lấy lại. Nếu màu áo thông với nền qua nét đứt, dùng cọ nối kín trước rồi mới tô vùng.
- **Ảnh giấy có bóng**. Mở bằng `P` để hiệu chỉnh ánh sáng. Với PNG trong suốt, ứng dụng giữ alpha nguồn.

## Để nhân vật làm theo video

1. Chọn nhân vật và vào **Sân khấu**. Bấm **Mở video** cạnh **Điều khiển**, nhấn `O` hoặc thả clip vào sân khấu. Thử ngay với [jumping-jacks.mp4](test-app/jumping-jacks.mp4). Trên Windows, thả video lên `SketchMotion.cmd` hoặc `SketchMotion.exe` để mở thẳng cùng Mochi.
2. Góc trên bên phải hiện người trong video, khung xương và thời gian. Nhấn `Space` để dừng hoặc phát tiếp, nút mũi tên vòng để về đầu. Clip tự lặp. Bấm **Đổi video** để chọn tệp khác hoặc chọn **Chuột**, **Mẫu**, **Webcam** để rời clip.
3. Nhấn `R` để quay sân khấu và nhấn lại để lưu. Video xuất không có âm thanh hay khung xem trước. Tệp nhân vật `.sketchmotion` không lưu clip. Khi sửa khớp rồi quay lại trong cùng phiên, ứng dụng mở lại clip từ đầu.

Chọn clip quay chính diện, có một người, thấy rõ cả tay lẫn chân. Hỗ trợ MP4, MOV, M4V, AVI, MKV và WebM nếu OpenCV giải mã được. Nếu lỗi, thử MP4 H.264 có tốc độ khung hình cố định. MediaPipe xử lý trên máy, không cần bật webcam. [Nguồn clip và giấy phép](test-app/README.md).

Muốn xuất trọn một lượt bằng dòng lệnh, đặt tệp đầu vào sau `--motion-video` và tệp mới sau `--video`. Bỏ `--video` để mở giao diện.

```bash
python main.py --sample --motion-video test-app/jumping-jacks.mp4 --video outputs/videos/mochi-nhay.mp4
```

## Chọn động tác và quay video

1. Vào **Sân khấu** và bấm **Mẫu** hoặc `M`. Danh sách 12 động tác có hình minh họa chuyển động. Chọn một bài để lặp hoặc **Phát lần lượt** để xem cả bộ. Nhấn `Esc` để đóng danh sách.
2. Dùng `[` và `]` để chuyển bài hoặc bấm tên bài để chọn lại. Bấm **1×** để đổi tốc độ giữa 0,5×, 1×, 1,5× và 2×. Nút mũi tên vòng tròn phát lại từ đầu.
3. Bấm **Quay MP4** dưới sân khấu hoặc nhấn `R`. Nhấn `Space` để tạm dừng và tiếp tục. Có thể đổi bài, nguồn điều khiển và phông khi đang quay.
4. Bấm **Dừng & lưu** hoặc `R` lần nữa. Thông báo cho biết tên tệp vừa lưu. Bấm biểu tượng thư mục bên cạnh để mở `outputs/videos/` trên Windows. Kết thúc trò chơi, về trang chủ, sửa khớp hoặc thoát bình thường cũng hoàn tất video.

MP4 H.264, 800 × 600 px, 30 khung/giây, không âm thanh. Video giữ nhân vật, phông và vật thể trò chơi. Bảng điểm, nút, cửa sổ chọn bài, cảnh tạm dừng và khung webcam nằm ngoài video. Ứng dụng ghi một khung cho mỗi bước phát. Nếu máy dựng chậm hơn 30 khung/giây, video sẽ ngắn hơn thời gian thực.

Để làm clip có thời lượng chính xác từ mã nguồn, cài đủ `requirements.txt` rồi chạy một trong các lệnh sau. Tên tệp cần khác video đã có. Có thể thay `--sample` bằng `--image "nhan-vat.sketchmotion"` để giữ khớp và phông riêng.

```bash
python main.py --sample --preset auto --auto 1080 --video outputs/videos/ca-bo.mp4
python main.py --sample --preset dance --speed 1.5 --auto 300 --video outputs/videos/nhun.mp4
```

Lệnh đầu tạo 36 giây cho 12 bài ở tốc độ 1×. Lệnh sau tạo 10 giây nhún theo nhịp. `python main.py --help` liệt kê các mã bài.

## Thêm ảnh làm phông nền

1. Ở **Sân khấu**, chọn **Phông nền → Thêm ảnh**, nhấn `B` hoặc kéo ảnh PNG, JPG, WebP, BMP vào cửa sổ.
2. Ảnh vừa thêm được chọn ngay. Bấm ảnh thu nhỏ để đổi phông. Nếu có nhiều ảnh, dùng hai mũi tên để xem tiếp. Bạn có thể quay lại **Sửa khớp** rồi trở về sân khấu mà vẫn giữ các phông đã thêm.
3. Nhấn `Ctrl+S` để lưu **phông đang chọn** cùng nhân vật. Khi về trang chủ, những phông khác trong phiên sẽ được bỏ khỏi danh sách. Tệp ảnh của bạn vẫn nguyên vẹn.

Ảnh tỉ lệ 4∶3, chẳng hạn 1600 × 1200 px, sẽ hiện trọn vẹn. Ứng dụng cắt giữa ảnh khác tỉ lệ rồi đưa về 800 × 600 px. Phần trong suốt được đặt trên nền trắng.

## Lưu và mở lại nhân vật

1. Trong **Sân khấu**, bấm **Lưu** hoặc `Ctrl+S`. Mỗi lần lưu tạo một tệp `.sketchmotion` riêng trong `outputs/characters/`.
2. Bấm `Home` rồi chọn **Mở nhân vật đã lưu** hoặc nhấn `L`. Bạn cũng có thể thả tệp vào màn hình chọn ảnh, hoặc mở bằng `python main.py --image "duong-dan.sketchmotion"`.
3. Kiểm tra khớp đã chỉnh và nhấn `Enter` để tiếp tục. `Backspace` quay lại sửa mặt nạ.

Tệp này chứa ảnh gốc, mặt nạ, khớp gợi ý, khớp đã chỉnh và phông nền. Nếu dùng phông riêng, tệp lưu cả phần ảnh đang hiện trên sân khấu nên vẫn mở được khi chuyển máy. Điểm của lượt trước và video webcam không được lưu. Hãy kiểm tra cả ảnh nhân vật và phông riêng trước khi chia sẻ. Git bỏ qua tệp này.

## Tách chủ thể và nhận khớp trên máy

[Cách nạp trọng số](tools/download_models.py) · [Kiểm tra nhận khớp](tests/README.md#kiểm-tra-mô-hình-không-mở-webcam)

| Muốn kiểm tra | Tệp mô hình | Mã xử lý |
| --- | --- | --- |
| Ảnh có người | `assets/models/birefnet-lite-1024.onnx` | [BiRefNet Lite](https://huggingface.co/AssetFurnace/birefnet-lite-onnx) tách chi tiết, MediaPipe định vị người lớn nhất trong số người đã nhận diện. [Giấy phép](assets/LICENSE-BiRefNet.txt). |
| Tay chạm áo | `assets/models/bodypix-parts.onnx` | [BodyPix](https://github.com/tensorflow/tfjs-models/tree/master/body-pix) phân vùng 24 bộ phận. [Trình chuyển đổi](tools/bodypix.py) chỉ giữ nhánh phân vùng của MobileNet 1.0 bước 16. [Giấy phép](assets/LICENSE-BodyPix.txt). |
| Bàn tay che hông | `assets/models/selfie-multiclass.tflite` | [MediaPipe Selfie Multiclass](https://ai.google.dev/edge/mediapipe/solutions/vision/image_segmenter) giúp phân biệt da với vải. [Cách tách tay](src/rigging/arm_parsing.py) dùng lại đường cắt theo màu và xương nếu thiếu BodyPix. |
| Phân biệt tay với quần và váy | `assets/models/schp-lip-20-int8.onnx` | [SCHP-LIP](https://huggingface.co/pirocheto/schp-lip-20) đối chiếu vùng trang phục với da và trục tay. [Giấy phép](assets/LICENSE-SCHP.txt) · [Kết quả trên 300 ảnh](tests/README.md#kiểm-tra-lại-300-ảnh). |
| Dự phòng tách nền | `assets/models/u2netp.onnx` | [U²-NetP](src/character/subject_mask.py) dự đoán vùng nổi bật. OpenCV tinh chỉnh biên và giữ thành phần chính. |
| Khớp trên hình vẽ | `assets/models/rtmpose-m.onnx` | [RTMPose-M](src/rigging/image_pose.py) lấy 12 trong 17 mốc. Ứng dụng tính thêm 3 điểm để tạo 15 khớp và [10 xương](src/rigging/skeleton.py). |
| Tư thế người qua webcam | `assets/models/pose_landmarker_lite.task` | [MediaPipe Pose Landmarker Lite](src/motion/webcam_tracking.py) trả 33 mốc. [WebcamSource](src/motion/webcam.py) chọn tối đa 17 mốc để [vẽ lên video](src/stage/webcam_preview.py), trong đó 12 mốc dùng để [điều khiển tay, chân, thân và hông](src/motion/pose_mapping.py). |

- **Ảnh tĩnh** dùng [RTMPose-M](https://github.com/open-mmlab/mmpose/blob/main/configs/body_2d_keypoint/rtmpose/README.md) qua ONNX Runtime trên CPU. Nên chọn ảnh một nhân vật toàn thân, tương phản với nền. Hệ thống lấy 12 điểm tay và chân, tính thêm hông giữa, cổ và đỉnh đầu cho 10 xương. Xem [mã nhận diện](src/rigging/image_pose.py).
- **Khi khó nhận diện**, ứng dụng hiển thị nguồn **Mặt nạ** hoặc **Khung mẫu** để người dùng chỉnh tay. Mochi dùng bộ khớp và các lớp vẽ sẵn. Muốn thử mô hình trên hình riêng, chọn **Mở ảnh hoặc hình vẽ**.
- **Webcam** dùng [MediaPipe Pose Landmarker Lite](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker/python). Chọn nguồn Webcam hoặc chạy `python main.py --sample --source webcam`. Camera chỉ mở khi chọn nguồn này. Góc trên bên phải hiển thị ảnh lật gương và xương theo tư thế của bạn. Nếu chưa rõ tư thế, hãy lùi lại để camera thấy đủ tay chân. Phím cách dừng cả chuyển động lẫn hình xem trước. Đổi sang Chuột hoặc Mẫu để tắt camera. Nếu mở thất bại, ứng dụng thông báo và chuyển về chuột.
- [Trình tải mô hình](tools/download_models.py) lấy trọng số từ [BiRefNet Lite](https://huggingface.co/AssetFurnace/birefnet-lite-onnx), [rembg](https://github.com/danielgatis/rembg/releases/tag/v0.0.0), OpenMMLab, Google và [SCHP-LIP](https://huggingface.co/pirocheto/schp-lip-20), lưu trong `assets/models/`. Sau khi tải, cả bảy mô hình chạy tại máy, không gửi ảnh đi. Dựng lại minh họa chỉ cần cài thêm `resvg-py` rồi chạy `python -m tools.art.generate`. Phông [Be Vietnam Pro](https://fonts.google.com/specimen/Be+Vietnam+Pro) kèm [giấy phép OFL](assets/ui/fonts/OFL-BeVietnamPro.txt).

**Khi mất khớp.** Trò đập chuột chỉ xét tay có đủ vai, khuỷu và cổ tay. Thiếu một trong hai hông thì trò né giữ nguyên vật rơi và điểm đến khi thấy đủ hông.

**Điều khiển toàn thân.** Đứng trong khung để thấy cả đầu gối và cổ chân. Khi webcam mất tín hiệu 30 khung liên tiếp, ứng dụng chuyển sang chuột. Chọn lại **Webcam** để kết nối lại.

## Hai trò chơi

**Đập chuột** (`2`). Trong 45 giây, đưa tay tới mục tiêu trước khi vòng màu hết. Chạm trúng liên tục từ lần 3 được nhân đôi, từ lần 6 được nhân ba. Cứ năm mục tiêu có một chuột vàng trị giá 3 điểm trước khi nhân. Để mục tiêu biến mất sẽ mất chuỗi. Đồng hồ dừng nếu webcam không thấy tay hợp lệ.

**Né vật cản** (`3`). Dịch trái hoặc phải theo vạch báo trước, tránh thùng cam và nhặt khiên xanh. Có 3 mạng. Mỗi khiên đỡ một lần va chạm. Né đủ 25 thùng thì thắng. Qua mỗi 5 thùng, tốc độ và tần suất rơi tăng, tối đa 5 cấp.

Nhấn `S` để bật hoặc tắt âm báo trò chơi, `Ctrl+S` vẫn lưu nhân vật. Khi hết lượt, bấm **Chơi lại** hoặc `Enter`. Kỷ lục được giữ riêng cho mỗi trò trong phiên sân khấu hiện tại. Xem [luật trò chơi](src/games/).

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

`python -m tools.experiments.pose_models` chạy tám trường hợp hình vẽ và kiểm tra ảnh đen. Thêm `--reference` để tải ảnh người công khai cùng tọa độ kiểm thử MediaPipe do Google cung cấp. Cả hai cách đều không mở webcam. Xem `outputs/pose_models/` hoặc [hướng dẫn kiểm tra](tests/README.md#kiểm-tra-mô-hình-không-mở-webcam).

| Mục đích | Lệnh |
| --- | --- |
| Kiểm tra toàn bộ | `python -m pytest tests -q` |
| Kiểm tra một phần | `python -m pytest tests/rigging -q` |
| Xuất ảnh minh họa sáu bước | `python -m tools.demo` |
| Chụp giao diện với webcam mô phỏng | `python -m tools.experiments.screenshots` |
| Tạo lại [ảnh thử](assets/samples/drawings/), [kết quả đối chiếu](assets/samples/expected/) và [động tác](assets/motions/) | `python -m tools.make_samples` |
| Ghi lại kết quả thực nghiệm trong `docs/experiments/` | `python -m tools.experiments.benchmark` |
| Ghi minh chứng tách nền, sửa mặt nạ và va chạm | `python -m tools.experiments.mask_and_collision` |

Các lệnh tạo lại dữ liệu sẽ ghi vào thư mục tương ứng. Các phép kiểm tra KT01, KT02, KT08 dùng dữ liệu mẫu. Webcam vật lý và ảnh chụp giấy thật vẫn cần kiểm tra.

## Báo cáo

- [Báo cáo cập nhật và ảnh hoạt họa](docs/report/Report_SketchMotion.docx).
- [Report.docx](docs/report/Report.docx) là bản Word gốc cần giữ nguyên.
