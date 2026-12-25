# Nguyễn Quang Vinh – Tách nền, hiển thị và trò chơi vượt chướng ngại vật

**Nhóm 6 · MSSV 24110385 · CN01, CN02, CN06, CN08**

[Tổng quan](../README.md) · [Tiền xử lý](../src/character/) · [Giao diện](../src/ui/) · [Trò chơi](../src/games/)

Vinh phụ trách ảnh đầu vào và màn hình PyGame. Phần xử lý ảnh cần tự cài đặt và giải thích gồm chuẩn hóa ảnh, khử nhiễu, hiệu chỉnh độ sáng, phân vùng nền và tạo mặt nạ.

**Đối chiếu ngày 20/12/2026.** Dấu chọn ghi nhận phần đã cài đặt, kiểm tra trên dữ liệu mẫu và bàn giao trong thư mục dự án. Chưa gửi qua kênh liên lạc bên ngoài. Ngưỡng và luật điểm dưới đây là cấu hình thử để nhóm xác nhận. Chưa đo với webcam hoặc ảnh giấy thật.

## 1. Xử lý ảnh đầu vào

- [x] Cho phép vẽ trực tiếp, mở ảnh số hoặc ảnh chụp giấy. Đổi kích thước có nội suy, giữ tỷ lệ và lưu hệ số thu phóng cùng độ dời của ảnh.
- [x] Với ảnh chụp, xử lý nhiễu và ánh sáng không đều khi cần. Đối chiếu với ảnh gốc để phát hiện nét mảnh bị mất.
- [x] Tách nhân vật khỏi nền, phân biệt vùng trắng nằm trong đường viền với nền giấy. Kết hợp mặt nạ với kênh alpha gốc để tạo ảnh RGBA.
- [x] Cho phép tô lại hoặc xóa vùng trên mặt nạ. Quy đổi con trỏ về tọa độ ảnh làm việc và bỏ qua thao tác ở phần lề.

## 2. Hiển thị và trò chơi vượt chướng ngại vật

- [x] Thêm [bảng điểm](../src/stage/scoreboard.py), 3 mạng, 5 cấp độ, cảnh báo làn rơi, khiên và kết quả lượt. [Kiểm tra](../tests/games/test_rounds.py) mốc thắng và hết mạng.
- [x] Cho phép quay và xuất [MP4](../src/stage/recording.py) từ sân khấu. [Đọc lại tệp](../tests/stage/test_recording.py) để kiểm tra số khung, thao tác dừng và thoát.

- [x] Cho phép [thêm ảnh làm phông](../src/stage/background_picker.py) bằng nút, phím B hoặc kéo thả. Giữ tỉ lệ khi [đưa ảnh lên sân khấu](../src/rendering/scenery.py) và [lưu phông đang chọn](../src/character/storage.py) cùng nhân vật. Xem [kết quả thử](../docs/experiments/2026-12-22/character_editor/ket_qua.md#phong-rieng).

- [x] Phụ trách vòng lặp PyGame, chuyển giữa chế độ xem thử và hai trò chơi. Hiển thị khung hình, điểm và trạng thái do từng trò cung cấp. Khi chọn webcam, hiển thị [ảnh và xương](../src/stage/webcam_preview.py) ở góc trên bên phải. Cho phép quay về màn hình chọn nhân vật cả khi đang chơi và khi [tạm dừng](../docs/experiments/2026-12-20/editor_and_webcam/paused.png).
- [x] Cài đặt trò vượt chướng ngại vật. Dùng vùng nhân vật sau biến đổi để xét va chạm, phân biệt né thành công với va chạm và cập nhật điểm theo luật nhóm thống nhất.

## 3. Bàn giao và tích hợp

- [x] Gửi sớm cho [Trí](03_Ung_Van_Tri.md) ảnh nhân vật dang tay, mặt nạ và thông tin đổi tọa độ. Khi sửa mặt nạ, gửi lại dữ liệu để Trí cập nhật các ảnh con.
- [x] Cung cấp cho [Huân](02_Nguyen_Minh_Huan.md) và Trí kích thước vùng hiển thị và quy ước tọa độ. Nhận từ Trí khung hình đã ghép, vùng nhân vật và kết quả trò đập chuột của cùng khung hình.

## 4. Kiểm tra và minh chứng

- [x] Đặt nhân vật mặc áo trắng lên nền tối. Áo phải còn nguyên và nền phải hiện qua khe giữa hai chân.
- [x] Thu nhỏ ảnh xem trước rồi tô lại đầu ngón tay. Kiểm tra vị trí được sửa và xác nhận nét vẽ còn nguyên khi tay chuyển động.
- [x] Dịch nhân vật sang bên để né vật cản. Kiểm tra vùng va chạm đi cùng hình đang hiển thị và điểm được cập nhật đúng lượt.
- [x] Lưu ảnh gốc, ảnh sau tiền xử lý, mặt nạ và ảnh RGBA. Viết phần thực nghiệm về tách nền, nêu một trường hợp khó và cách xử lý.

Đối chiếu [Hình 2.1](../docs/report/Report_SketchMotion.docx), [Bảng 3.2](../docs/report/Report_SketchMotion.docx) và [Bảng 3.3](../docs/report/Report_SketchMotion.docx).

## 5. Tệp bàn giao và cách kiểm tra

| Hạng mục | Tệp và kết quả |
| --- | --- |
| CN01, CN02 | [Quy trình xử lý](../src/character/preparation.py), [giao diện](../src/editor/character_input.py), [kiểm thử](../tests/character/test_preparation.py). So sánh ảnh bằng Tab, sửa vùng giữ bằng hai nút chuột. |
| Tích hợp với Trí và Huân | [Ảnh dang tay](../assets/samples/drawings/sample_character.png), [mặt nạ](../assets/samples/expected/sample_character_mask.png), [RGBA](../assets/samples/expected/sample_character_rgba.png), [khớp](../assets/samples/expected/sample_character_joints.json), [phép đổi](../assets/samples/expected/sample_character_transform.json) và [quy ước dữ liệu](../README.md#ban-giao). |
| Giao diện và nhận khớp | [Minh họa Mochi](../tools/art/mochi.py), [bố cục](../src/ui/studio.py), [sân khấu](../src/stage/playback.py), [nhận khớp ảnh tĩnh](../src/rigging/image_pose.py), [minh chứng](../docs/experiments/2026-12-20/editor_and_webcam/ket_qua.md). |
| CN06, CN08 | [Vòng lặp](../src/stage/session.py), [va chạm](../src/games/obstacle_course.py), [kiểm thử va chạm](../tests/games/test_obstacle_collisions.py). Dùng alpha > 10/255. Mỗi vật né được cộng một điểm, mỗi vật chạm tăng bộ đếm một lần. |
| KT01, KT02, KT08 | [Kết quả và ảnh](../docs/experiments/2026-12-20/mask_and_collision/ket_qua.md), [so sánh ba phương pháp](../docs/experiments/2026-12-20/background_removal/ket_qua.md), [chạy hai trò chơi](../docs/experiments/2026-12-22/gameplay/ket_qua.md). |

Chạy `python -m pytest tests -q` rồi `python -m tools.experiments.mask_and_collision`. Dùng `python main.py --sample --mode obstacle` để thử né bằng mũi tên. Với ảnh riêng, dùng `python main.py --image anh.png --export outputs/nhan_vat`.

## Kiểm tra tích hợp ngày 22/12/2026

- [x] Tách chủ thể khi phông có nhiều chi tiết bằng U²-NetP và GrabCut. Hỗ trợ chọn lại cách tách, hoàn tác và giữ mặt nạ đã lưu. [Đo sáu ảnh ghép và kiểm tra ảnh sân bóng](../docs/experiments/2026-12-22/subject_mask/ket_qua.md).

- [x] So sánh tách nền trên 15 ảnh mẫu, kiểm tra giữ nét nhạt và vá khe viền áo. Thêm chọn vùng **Theo màu** và kiểm tra hoàn tác.
- [x] Hiển thị tên đề tài, họ tên và MSSV của ba thành viên nhóm 6 ở mọi màn hình. [Kiểm tra bốn kích thước cửa sổ, trợ giúp và tạm dừng](../tests/stage/test_navigation.py).

- [x] Kiểm tra cọ vẽ và cọ mặt nạ khi nhả chuột trong F1, khi đổi cửa sổ và khi mất sự kiện nhả. Kiểm tra lưu, mở lại nhân vật trên Windows. [Kết quả kiểm tra](../docs/experiments/2026-12-22/app_review/ket_qua.md).

Đã kiểm tra giữ điểm người dùng sửa khi quay lại mặt nạ, dịch khớp bằng phím và hoàn tác. [Kiểm thử giao diện](../tests/stage/test_navigation.py) dùng sự kiện PyGame. [Kiểm thử né vật cản](../tests/stage/test_webcam_preview.py) xác nhận vật, điểm và thời gian trò chơi đứng yên nếu thiếu hông. Xem [tài liệu bàn giao](../docs/report/Report_SketchMotion.docx). Dữ liệu ảnh giấy vẫn là mẫu mô phỏng.

[Kiểm tra tích hợp ngày 23/12/2026](../docs/experiments/2026-12-23/kiem_tra_tich_hop/ket_qua.md). Ảnh giấy mô phỏng sau tiền xử lý có 35.075 pixel thuộc nhân vật. Lượt né tự động vượt 23 thùng và kết thúc sau 3 lần va chạm.

- [x] 24/12/2026. Tách ảnh trước khi thu nhỏ, bảo toàn viền alpha, lưu PNG theo kích thước gốc và bỏ thẻ cầu thủ khỏi trang chủ. [Đối chiếu trên COCO](../tests/README.md#ảnh-chụp-toàn-thân).

- [x] 24/12/2026. Xét kết cấu trong ảnh khi phông trơn để giữ tay áo sáng và dùng đúng nhánh nhận khớp. [Kiểm tra ảnh nền trắng và chế độ giấy](../tests/character/test_subject_mask.py).

- [x] 25/12/2026. Giữ áo trắng trước phông sáng khi có đủ nếp vải và đường biên. [Kiểm thử tách ảnh](../tests/character/test_subject_mask.py). [Đối chiếu 300 ảnh ATR](../tests/README.md#kiểm-tra-lại-300-ảnh).
