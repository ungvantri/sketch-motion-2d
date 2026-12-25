# Các ca kiểm tra SketchMotion

## Ảnh chụp toàn thân

Chạy `python -m pytest tests/character/test_subject_mask.py tests/rigging/test_clothing.py tests/stage/test_navigation.py -q` để kiểm tra viền alpha, điểm tiếp xúc, thả ảnh và lưu PNG. Tách ảnh qua [BiRefNet Lite](https://huggingface.co/AssetFurnace/birefnet-lite-onnx), định vị người bằng MediaPipe và nhận khớp bằng RTMPose. Có thể dùng `python main.py --image anh.jpg --preset jacks --auto 90 --video outputs/thu.mp4 --export outputs/kiem-tra` để xem lại một ảnh mới.

**Đối chiếu ngày 24/12/2026.** Dùng [COCO val2017](https://cocodataset.org/#download) và nhãn `person_keypoints_val2017.json`. Với mỗi ảnh lấy người có diện tích lớn nhất, bỏ vùng đám đông, yêu cầu chiều cao hộp ≥ 95 px, diện tích ≥ 4.000 px và ít nhất 8 mốc có nhãn. Trong 1.000 ảnh có 758 ảnh thấy ít nhất 10 trong 12 mốc tay chân và có nhãn hai vai, hai hông, hai cổ chân. Dùng 400 ảnh để khảo sát, hiệu chỉnh và giữ riêng 600 ảnh để đánh giá. Trong 250 ảnh chạy thêm BiRefNet, tỷ lệ chia tương ứng là 100 và 150. Hai mô hình chạy trên ảnh nguyên khung. Lưu kết quả suy luận tạm để dùng chung khi so sánh các tham số, không đưa nhãn chuẩn vào khâu nhận diện. Không huấn luyện lại trọng số.

| Tập đánh giá | IoU mặt nạ cũ → mới | Khớp đúng cũ → mới |
| --- | --- | --- |
| 600 ảnh, nhánh nhẹ khi thiếu BiRefNet | 51,28% → 67,65% | 40,37% → 68,18% |
| 150 ảnh, nhánh chi tiết | 52,63% → 67,21% | 42,27% → 67,54% |

IoU là diện tích giao chia diện tích hợp, ngưỡng alpha 128 trên ảnh làm việc 400 × 500 px. So khớp ở 12 mốc vai, khuỷu, cổ tay, hông, gối và cổ chân theo thứ tự vai trên ảnh. Chỉ tính mốc nhìn thấy, sai số dưới 10% chiều cao hộp người. Lấy trung bình từng ảnh. Kết quả thường thấp hơn khi người nằm ngang, che khuất nhau hoặc cầm đồ. Trên tập 150 ảnh, 37 ảnh có IoU giảm. Tỷ lệ mốc nhìn thấy nằm trong vùng tách giảm từ 88,78% xuống 85,34%, vì giữ nhiều nền cũng làm chỉ số này tăng.

Với cùng mặt nạ và khớp trên 150 ảnh, lấy ba khung của động tác `jacks` tại 0, 0,3 và 0,7 giây. Đếm khung có từ hai vùng liên thông ≥ 20 px ở alpha ≥ 128. Sau khi sửa các lớp và điểm tiếp xúc, số khung có mảnh rời giảm từ 225 xuống 137 trên 450. Phép đo không đánh giá hết các lỗi quần áo dính vào chi. Bảng từng ảnh lưu tại `outputs/previews/doi-chieu-1000-anh.csv` trên máy chạy. Tham chiếu Chương 4 tr. 31–35, Chương 5 tr. 56–57 và Chương 6 tr. 8.

## Tay buông sát thân

Chạy `python -m pytest tests/rigging/test_arm_parsing.py tests/character/test_subject_mask.py -q`. Các ca dựng hình kiểm tra hai tay áp vào áo, tay chạm nhau giữa bụng, ngón che cạp quần, khe nền, nét sửa và trường hợp thiếu mô hình. Từ **Khung xương**, mở **Xem thử** rồi kéo cổ tay lần lượt ngang vai và cao quá đầu. Kiểm tra bàn tay có đi theo cẳng tay, vạt áo có bị nhấc lên và hông có lộ nền. Nhấp chuột phải để so với tư thế gốc. Tham chiếu mục 3.2.5, Chương 4 tr. 31–35 và Chương 5 tr. 56–57 của [báo cáo](../docs/report/Report_SketchMotion.docx).

Ngày 24/12/2026, lọc 1.200 ảnh từ hai tập validation và test của [ATR](https://huggingface.co/datasets/ckotait/ATRDataset). Xét tay có khuỷu thấp hơn vai, cổ tay thấp hơn khuỷu, độ lệch ngang của khuỷu và cổ tay so với vai lần lượt không quá 43% và 58% bề ngang hai vai. Ít nhất 6 trong 10 lát ngang từ cẳng tay tới trục hông phải có trên 95% điểm ảnh đạt alpha ≥ 96. Có 920 ảnh đạt tiêu chí, gồm 477 ảnh có cả hai tay sát thân. Dùng nhãn toàn người để cố định đường bao, lấy khớp bằng RTMPose rồi so sánh hai cách cắt trên cùng đầu vào. Nhãn từng bộ phận chỉ dùng để chấm. Thử riêng quy trình từ ảnh gốc trên 300 ảnh trong số đó, gồm 154 ảnh có hai tay sát thân. Nhánh này tự tách nền và nhận khớp ở mỗi phiên bản. Không huấn luyện lại trọng số.

| Đo trên ảnh 400 × 500 px, cũ → mới | 920 ảnh cố định đường bao và khớp | 300 ảnh gốc |
| --- | --- | --- |
| Da tay đi theo cánh tay | 90,08% → 96,61% | 76,27% → 96,63% |
| Quần, chân váy, thắt lưng bị kéo theo tay | 12,57% → 2,65% | 9,40% → 2,35% |
| Phần giữa áo hoặc đầm bị kéo theo tay | 2,81% → 0,73% | 2,52% → 0,33% |
| Ảnh hở ít nhất 100 px quần áo khi nâng tay | 615 → 267 | 181 → 84 |
| Khung có ít nhất hai mảnh từ 20 px trở lên | 247 → 242 trên 2.760 | 82 → 13 trên 900 |

Các tỷ lệ tính theo tổng điểm ảnh có nhãn tương ứng trong mặt nạ ở ngưỡng alpha 128, phía có tay cần đo. Nhãn áo gồm cả tay áo nên chỉ đo vải phía dưới vai trong dải giữa thân rộng 58% khoảng cách hai vai. Tỷ lệ ở từng hàng không phải tỷ lệ ảnh hoàn toàn đúng. Đặt bắp tay và cẳng tay hướng ra ngoài ở 0°, 40° và 75° trên phương ngang. Đếm điểm ảnh quần áo thuộc các vùng trên chuyển từ đục sang alpha dưới 128 tại vị trí cũ, lấy mức lớn nhất trong ba tư thế. Chỉ số này không phát hiện được mọi lỗi màu, hoa văn hay đường viền.

Với 300 ảnh gốc, IoU trung bình của mặt nạ tăng từ 92,06% lên 94,69%. Có 228 ảnh giảm số điểm vải bị kéo theo tay, 32 ảnh giữ nguyên và 40 ảnh tăng. Trong 154 ảnh hai tay sát thân, tỷ lệ da tay đi theo tay tăng từ 76,07% lên 97,47%, số ảnh hở ít nhất 100 px giảm từ 111 xuống 56. Túi xách, tóc dài, tay đút túi và vải bị che hoàn toàn vẫn dễ sai. Xem từng mã ảnh tại `outputs/previews/kiem-tra-tay-sat-than.csv` trên máy thử. Các dòng `anh_goc` và `mat_na_tham_chieu` dùng chung mã ảnh. Không phát hành ảnh ATR kèm ứng dụng.

### Kiểm tra lại 300 ảnh

Ngày 25/12/2026, nhóm dùng lại đúng 300 mã ảnh gốc, phía tay và ba góc nâng của lần trước. [SCHP-LIP](https://huggingface.co/pirocheto/schp-lip-20) hỗ trợ phân biệt quần và váy với tay. Thuật toán nối qua cổ tay trong vùng đã cắt và ước lượng mép vải bị tay che từ các hàng lân cận. Nhóm chỉ chỉnh cách suy luận và ghép lớp, giữ nguyên trọng số đã huấn luyện.

Bảng dưới đây lấy bản ngày 24/12 làm mốc so sánh. Ở 40 ảnh từng bị kéo vải nhiều hơn bản đầu, số điểm vải dính giảm ở 34 ảnh và giữ nguyên ở 6 ảnh. Tổng số điểm ảnh dính của nhóm giảm từ 14.678 xuống 5.583. So với mốc đầu, 35 ảnh vẫn cao hơn. Có 15 ảnh đồng thời thuộc nhóm 84 ảnh hở, nên hai nhóm gồm 109 ảnh riêng biệt.

| Chỉ số trên 300 ảnh | Trước sửa | Sau sửa |
| --- | ---: | ---: |
| Điểm ảnh da tay theo đúng lớp tay | 96,63% | 96,72% |
| Điểm ảnh quần, váy và đai bị kéo đi | 2,35% | 1,09% |
| Điểm ảnh giữa áo, đầm bị kéo đi | 0,33% | 0,35% |
| Tổng số điểm ảnh vải bị gán nhầm | 50.838 | 26.493 |
| Ảnh hở ít nhất 1 px quần áo | 177 | 102 |
| Ảnh hở ít nhất 100 px quần áo | 84 | 0 |
| Khung có mảnh rời trên 900 khung | 13 | 11 |
| Lượt khớp thiếu độ phủ | 29 | 31 |

Trên cả 300 ảnh, số điểm vải bị kéo theo tay giảm 47,9%. Có 167 ảnh cải thiện, 132 ảnh giữ nguyên và một ảnh tăng. Riêng ảnh 774, mặt nạ giữ được áo trắng trên phông sáng, IoU tăng từ 46,6% lên 96,1%. Dải giữa thân lúc này chứa cả một phần tay áo, khiến số điểm vải bị tính là dính tăng từ 168 lên 1.031. So với bản đầu tiên, còn 36 ảnh cao hơn, gồm ảnh 774 và 35 ảnh trong nhóm 40.

Cả 84 ảnh từng hở từ 100 px đều xuống dưới ngưỡng này. Trên toàn bộ tập thử, 102 ảnh vẫn hở từ 1 đến 66 px. Hai lượt khớp thiếu độ phủ tăng thêm đều ở cổ tay của ảnh 106 do mép bàn tay lệch khỏi tâm khớp khi xoay. Dù tổng số điểm da tay bị bỏ lại giảm từ 21.190 xuống 20.610, có 114 ảnh bỏ sót nhiều điểm da tay hơn trước.

Một khung có mảnh rời khi có ít nhất hai vùng liên thông từ 20 px. Một khớp thiếu độ phủ khi ô 5 × 5 px quanh tâm không có điểm nào đạt alpha 128. Các phép đo không phát hiện hết lỗi hoa văn. Vải bị che hoàn toàn chỉ có thể ước lượng. Vì nhóm đã xem các ảnh lỗi để chỉnh thuật toán, kết quả mô tả lần kiểm tra lại trên cùng dữ liệu.

Trong 154 ảnh có hai tay sát thân, tỷ lệ giữ da tay tăng từ 97,47% lên 97,63%. Số ảnh hở từ 100 px giảm từ 56 xuống 0. Tệp `outputs/previews/doi-chieu-300-anh.csv` trên máy thử ghi theo từng mã ảnh. Cột `vai_dinh_moc_dau` dùng bản đầu tiên, hậu tố `_truoc` dùng bản ngày 24/12 và `_sau` dùng bản ngày 25/12.

## Kiểm tra theo chức năng

[Kiểm tra vai và nách](rigging/test_shoulders.py) dùng sáu tổ hợp bề rộng và độ dốc tay áo. Khi giơ tay lên 35° so với phương ngang, đo đường viền theo các tia song song hướng từ vai xuống nách, cách nhau 1 px và lấy mẫu mỗi 0,25 px. Kiểm tra cả phần vải thừa, họa tiết ở ngực, vị trí khuỷu, độ phủ tâm vai, nét sửa riêng từng bên và việc quay lại ảnh gốc. Tham chiếu mục 3.2.5 của [báo cáo](../docs/report/Report_SketchMotion.docx).

[Tư thế khi vào sân khấu](stage/test_session.py) và [thao tác kéo tay](stage/test_navigation.py) kiểm tra mục 3.2.4–3.2.5 của [báo cáo](../docs/report/Report_SketchMotion.docx). Trước khi sửa, nguồn Chuột áp góc 90° lên cả hai tay ngay khi mở Xem thử. Để kiểm tra lại, nhập ảnh dang tay, để con trỏ giữa sân khấu, kéo một cổ tay qua đường giữa rồi thả. Tay còn lại phải đứng yên. Nhấp chuột phải để khôi phục cả hai tay.

Trong lần thử ngày 24/12/2026 trên ảnh toàn thân dang tay, 15 khớp giữ nguyên vị trí tương đối ở khung đầu. Mặt nạ trên sân khấu 2D trùng với mặt nạ làm việc sau khi dịch chuyển. Với mỗi tay, thử 41 hướng cách nhau 5° từ −100° đến 100° quanh hướng ngang ra ngoài, ở 55%, 75%, 95% và 110% tầm với. Trong 328 tư thế của cùng một ảnh, cổ tay đối diện giữ nguyên vị trí và không xuất hiện mảnh rời từ 20 px trở lên ở ngưỡng alpha 128. Phép kiểm tra liên thông không phát hiện được mọi lỗi dính vải ở vai.

[Điều khiển bằng video](motion/test_video.py) kiểm tra chiều ảnh, thời gian, phát lại, mất dấu và clip mẫu. [Kiểm thử sân khấu](stage/test_recording.py) thử mở, hủy, thả tệp và xuất một lượt. Giữ [test-app](../test-app/README.md) cạnh `tests` nếu sao chép bộ kiểm thử sang máy khác.

[KT03 và KT06](rigging/test_limb_joints.py) kiểm tra tâm khớp, độ rộng mép chồng, đầu ngón và các góc gập 45–150°. [Ca găng tay](rigging/test_clothing.py) dùng Mochi đã gộp lớp. [Kết quả và ảnh minh họa](../docs/experiments/2026-12-22/limb_joints/ket_qua.md).

[Đợt kiểm tra toàn ứng dụng](../docs/experiments/2026-12-22/app_review/ket_qua.md) ghi các bước tái hiện lỗi cọ, mép sân khấu, danh sách động tác, video và kết quả chơi trọn lượt.

[Phông nền riêng](rendering/test_backgrounds.py) kiểm tra cắt giữa ảnh dọc và ngang, kênh alpha và các định dạng ảnh. [Thao tác sân khấu](stage/test_navigation.py) kiểm tra thêm nhiều phông, sửa khớp, hủy chọn và thả tệp lỗi. [Lưu nhân vật](character/test_storage.py) xác nhận mở lại được phông khi mất tệp nguồn và loại dữ liệu nhúng không hợp lệ.

Các ca dưới đây lấy từ [Bảng 3.3](../docs/report/Report_SketchMotion.docx). Chạy `python -m pytest tests -q` để kiểm tra toàn bộ. Các ca PyGame dùng trình điều khiển SDL giả lập. Kiểm thử thiếu mô hình chỉ xác minh thông báo lỗi, chưa đo khả năng đọc webcam thật.

[Kiểm thử giao diện](stage/test_navigation.py) bao gồm nhập ảnh từ các nút trên bìa, đổi kích thước, kiểm tra tọa độ chuột trên sân khấu, quay lại bản vẽ, đặt lại khớp, tạm dừng và đổi phông. [Kiểm thử nhận xương](rigging/test_image_pose.py) kiểm tra quy ước tọa độ, điểm chưa chắc chắn, thiếu trọng số và dữ liệu xuất. Ca chạy ONNX thật tự bỏ qua khi thiếu tệp. Chạy `python -m tools.download_models` để có đủ trọng số.

[Kiểm thử webcam](stage/test_webcam_preview.py) dùng bộ đọc giả lập để đối chiếu ảnh lật gương với vị trí xương, tỷ lệ khung hình, điểm bị che, mất tín hiệu và chuyển nguồn.

[Tách nền](character/test_preparation.py), [sửa mặt nạ](editor/test_mask_editing.py) và [va chạm](games/test_obstacle_collisions.py) có [minh chứng KT01, KT02, KT08](../docs/experiments/2026-12-20/mask_and_collision/ket_qua.md). Chạy `python -m tools.experiments.mask_and_collision` để đo lại.

[Màu nền, áo hở viền](character/test_background_removal.py), [chọn vùng và hoàn tác](editor/test_character_screens.py) và [va chạm theo alpha](games/test_obstacle_collisions.py) kiểm tra cùng mặt nạ của nhân vật.

[Tách chủ thể](character/test_subject_mask.py) kiểm tra bỏ lề, alpha, thiếu mô hình, khôi phục tệp cũ và kết quả trên phông thật của ứng dụng. [Cách đo và giới hạn](../docs/experiments/2026-12-22/subject_mask/ket_qua.md).

[Lưu và mở nhân vật](character/test_storage.py) kiểm tra bảo toàn dữ liệu ảnh và khớp. [Điều hướng](stage/test_navigation.py) kiểm tra nút Lưu, Ctrl+S, phím L và kéo thả. [Ánh xạ](motion/test_pose_mapping.py) kiểm tra chuyển động của gối, cổ chân và tay. [Vùng tay](games/test_whack_a_mole.py) kiểm tra tiếp xúc bằng alpha sau khi xoay.

Các bài kiểm thử được xếp theo phần cần kiểm tra. Mở [nhân vật](character/), [dựng xương](rigging/), [trình sửa](editor/), [chuyển động](motion/), [dựng hình](rendering/), [trò chơi](games/) hoặc [sân khấu](stage/).

- [test_cli.py](stage/test_cli.py) kiểm tra tham số khởi chạy, nơi xuất kết quả và dấu tiếng Việt khi chuyển đầu ra sang tệp trên Windows.
- [test_session.py](stage/test_session.py) kiểm tra ảnh Mochi, 10 lớp nhân vật và hình của cả hai trò chơi khi chạy từ thư mục khác.
- Dùng [dữ liệu mẫu](../assets/samples/) để tái hiện cùng điều kiện khi chạy lại.

| Mã | Thao tác | Kết quả mong đợi |
| --- | --- | --- |
| [KT01](character/test_background_removal.py) | Đặt nhân vật áo trắng lên nền tối | Áo còn nguyên, nền hiện qua khe giữa hai chân |
| [KT02](editor/test_mask_editing.py) | Tô lại đầu ngón tay trên ảnh thu nhỏ rồi di chuyển tay | Nét vẽ khớp con trỏ và còn trên ảnh con sau khi di chuyển |
| [KT03](rendering/test_rest_pose.py) | Ghép 10 ảnh con ở tư thế ban đầu | Đường viền, màu và họa tiết khớp ảnh toàn thân |
| [KT04](rendering/test_affine.py) | Giữ khuỷu tại `(160, 100)`, xoay cẳng tay dài 40 điểm ảnh từ hướng phải lên trên | Cổ tay từ `(200, 100)` đến `(160, 60)`, điểm neo đứng yên |
| [KT05](motion/test_missing_wrist.py) | Giữ yên người rồi che một cổ tay | Tay không nhảy về góc ảnh, trò chơi không ghi nhận chạm giả |
| [KT06](rigging/test_joint_update.py) | Chỉnh khuỷu rồi phát lại động tác gập tay | Cẳng tay xoay quanh điểm neo mới, không hở nền ở khớp |
| [KT07](games/test_whack_a_mole.py) | Chạm một mục tiêu rồi giữ tay tại đó | Điểm chỉ tăng một lần cho lần chạm đó |
| [KT08](games/test_obstacle_course.py) | Dịch nhân vật sang bên để né vật cản | Vùng va chạm đi cùng nhân vật và kết quả khớp với hình hiển thị |

[Xem phân công kiểm tra](../tasks/README.md).

Khi cần tìm lỗi, kiểm tra tư thế gốc trước, sau đó phát động tác mẫu rồi mới dùng webcam. Ghi kết quả từng lần chạy theo [mẫu thực nghiệm](../docs/experiments/README.md).

## Kiểm tra mô hình không mở webcam

`python main.py --check-models` xác nhận trọng số, khả năng chạy ONNX và MediaPipe. [Ca nhận khớp](rigging/test_image_pose.py) chạy trên ảnh thật của mẫu Mochi và bốn tư thế dựng lại khi có ONNX. [Ca MediaPipe](stage/test_webcam_preview.py) đưa hai khung đen vào bộ nhận diện và xác nhận mã không mở camera. Tệp sai mã băm bị từ chối trước khi truy cập thiết bị.

`python -m tools.experiments.pose_models --reference` đối chiếu trên ảnh người của Google. [Bảng kết quả](../docs/report/Report_SketchMotion.docx) tách riêng vị trí khớp ảnh, khớp xem trước và mốc điều khiển. Các ca liên quan thiết bị trong pytest dùng mô phỏng. Khi thiếu cả hai tệp trọng số, ba ca cần mô hình thật được bỏ qua.

## Đường cắt và phản hồi webcam

Chạy `python -m pytest -q tests/rigging/test_clothing.py tests/motion/test_realtime.py tests/stage/test_webcam_preview.py`. Kiểm tra áo trắng và áo màu, khớp đã chỉnh, PNG bán trong suốt, người dùng vung tay, nhận diện chậm, mất hình và nhả webcam. Các ca webcam dùng nguồn mô phỏng. Xem [ảnh cắt và kết quả đo](../docs/experiments/2026-12-22/realtime_rigging/ket_qua.md).

## Động tác, luật chơi và video

Chạy `python -m pytest -q tests/motion/test_presets.py tests/games/test_rounds.py tests/stage/test_recording.py`. [Động tác](motion/test_presets.py) đối chiếu chiều dài xương và chỗ nối bài. [Trò chơi](games/test_rounds.py) kiểm tra thưởng, mục tiêu hết hạn, báo làn rơi, khiên và kết thúc lượt. [Video](stage/test_recording.py) kiểm tra bằng tệp MP4 thật trong thư mục tạm, kể cả tạm dừng, mở danh sách, quay về trang chủ và từ chối ghi đè.
