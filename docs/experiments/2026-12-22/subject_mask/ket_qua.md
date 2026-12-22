# KT01 và KT02. Tách một chủ thể trên phông có nhiều chi tiết

Ngày 22/12/2026. Mục tiêu là giữ nhân vật toàn thân, loại phông ở cả khoảng trống giữa các chi, duy trì thao tác sửa mặt nạ và giữ cách đọc PNG trong suốt.

## Tái hiện lỗi và kết quả

Ảnh sân bóng được thử bằng cách lấy phần nội dung 320 × 570 px từ ảnh chụp màn hình đã cung cấp. Khung làm việc có nội dung 281 × 500 px, rộng tổng cộng 400 px sau khi thêm lề. Khi thả ảnh vào ứng dụng, cách tách giấy cũ coi khán đài tối là nét vẽ. Mặt nạ giữ 138.994 trên 140.500 px, tương ứng 98,93% diện tích nội dung.

Sau khi sửa, thử lại bằng sự kiện kéo thả trên giao diện PyGame. Mặt nạ giữ 29.306 px, tương ứng 20,86%. Kiểm tra bằng mắt và tại các điểm đại diện trên khung nội dung, gốc trên bên trái, đơn vị px.

| Vị trí trên ảnh đã thu nhỏ | Kỳ vọng | Quan sát |
| --- | --- | --- |
| Tóc (102, 90), áo (101, 216) | Giữ | 255 |
| Hai tay (28, 287) và (176, 281) | Giữ | 255 |
| Hai giày (31, 460) và (185, 460) | Giữ | 255 |
| Hai khe giữa tay và thân (52, 240) và (151, 236) | Loại | 0 |
| Khe chân (106, 402), bóng (260, 450), khán đài (15, 12) | Loại | 0 |

RTMPose trả 15 mốc sau xử lý, cả 15 vị trí có alpha dương. Chưa có tọa độ chuẩn để đánh giá sai số khớp. Cũng chưa có nhãn từng pixel cho ảnh sân bóng, nên tỷ lệ diện tích giữ lại không phải độ chính xác. Ảnh chụp màn hình đã qua thu phóng, có con trỏ và một số chỗ người dùng đã xóa. Ảnh này và kết quả tương ứng chỉ lưu cục bộ, không kèm theo mã nguồn.

## Sáu mẫu có đáp án

Từ trái sang phải là ảnh ghép trên nền thung lũng, kết quả tách theo nét và kết quả mới. Vẫn còn một phần mặt trời dính vào tai và nét mảnh có chỗ bị mất.

![Mochi trên nền thung lũng qua hai cách tách](mau.png)

Dùng `cv2.resize` đưa từng [phông mẫu](../../../../assets/backgrounds/) về 400 × 500. Với [Mochi](../../../../assets/characters/mochi.png), gọi `alpha_over` và lấy miền alpha > 127 làm đáp án. Với [hình người](../../../../tools/sample_drawings.py), chép màu từ `draw_character()` tại các pixel thuộc `character_ground_truth()`. Đo IoU bằng số pixel giao chia số pixel hợp, so `character_mask` với `prepare_image(...).mask`. Các số làm tròn đến bốn chữ số thập phân. Khởi tạo GrabCut có thể làm lệch vài pixel giữa các lần chạy.

| Phông | Nhân vật | Theo nét | U²-NetP và GrabCut |
| --- | --- | ---: | ---: |
| galaxy | Mochi | 0,3174 | 0,8646 |
| galaxy | Hình người | 0,1753 | 0,9750 |
| sunset | Mochi | 0,5782 | 0,9134 |
| sunset | Hình người | 0,4535 | 0,9033 |
| valley | Mochi | 0,5759 | 0,9262 |
| valley | Hình người | 0,4517 | 0,9794 |

## Cách xử lý và tham số đã thử

Tham khảo [đối chiếu bài giảng](../../../report/Report.md#bai-giang) ở Chương 1 tr. 13–15 và 54 về kênh màu, Chương 2 tr. 65–68, 72–76 về lọc, Chương 4 tr. 24, 33–35 về hình thái học và liên thông, Chương 5 tr. 40–42, 54, 56–57 về phân ngưỡng và phân vùng, Chương 7 tr. 70–74 về CNN. Trọng số và các ngưỡng cụ thể là lựa chọn thực nghiệm của ứng dụng.

1. [Bước chuẩn bị](../../../../src/character/preparation.py) tách lề, giữ màu trước lọc và tính mặt nạ theo nét. Tự bỏ qua U²-NetP với ảnh có chiều ngắn dưới 48 px hoặc đã có alpha khác 255 trong vùng nội dung.
2. [Bộ chọn phương pháp](../../../../src/character/subject_mask.py) đo độ lệch màu cực đại từng pixel so với trung vị biên. Khi phân vị 85 vượt 24, kiểm tra bốn dấu hiệu. Chỉ cần một dấu hiệu gồm mặt nạ giữ trên 78%, giữ dưới 1%, kênh trung vị sáng nhất dưới 150 hoặc phân vị 85 của độ chênh giữa kênh màu ở biên trên 36.
3. Đọc `assets/models/u2netp.onnx` qua `read_model` và ONNX Runtime trên CPU. Dùng [tiền xử lý theo rembg](https://github.com/danielgatis/rembg/blob/main/rembg/sessions/u2netp.py), lấy đầu ra hợp nhất, nội suy về kích thước nội dung, lọc bám theo ảnh gốc nếu có `ximgproc` với bán kính 4 px và ε = 120. Chọn ngưỡng 0,48 và vùng liên thông lớn nhất. Bỏ dự đoán nếu cực đại dưới 0,65 hoặc vùng chính ngoài khoảng 0,3%–97%.
4. Dùng hai lượt GrabCut. Điểm chắc chắn thuộc nhân vật có điểm dự đoán trên 0,92 trong mặt nạ hoặc trên 0,85 sau co 3 × 3. Điểm xa hơn vùng giãn 13 × 13 và có điểm dưới 0,002 là nền. Alpha nguồn bằng 0 luôn là nền. Nếu IoU giữa hai lần tách dưới 0,55, giữ kết quả trước tinh chỉnh.
5. [Trình sửa](../../../../src/editor/mask_editor.py) cho phép thử lại với `T`, quay về nét hoặc alpha với `N`, hoàn tác bằng `Z`. Nếu mô hình hỏng, thiếu hoặc không thấy chủ thể, giữ mặt nạ hiện tại. Khi mở tệp đã lưu, dùng thẳng mặt nạ của người dùng.

## Kiểm tra tích hợp

- Chạy `python -m tools.download_models` rồi `python main.py --check-models`. U²-NetP, RTMPose-M và MediaPipe chạy trên máy. Không mở webcam.
- Chạy `python -m pytest tests -q` được 233 ca đạt. Bản sao không chứa trọng số đạt 229 ca và bỏ qua 4 ca phụ thuộc mô hình. [Kiểm tra tách chủ thể](../../../../tests/character/test_subject_mask.py) và [kiểm tra trình sửa](../../../../tests/editor/test_character_screens.py) bao gồm lề, ảnh giấy, alpha, tệp đã lưu, lỗi mô hình, đổi công cụ và hoàn tác.
- Đã giải nén bản Windows vào đường dẫn tiếng Việt và chạy tách Mochi trên phông thung lũng. IoU đạt 0,9264. Kiểm tra ba chế độ sân khấu và xuất MP4 60 khung ở 800 × 600, 30 khung/giây bằng tài nguyên mẫu.
- Mô hình chọn một vùng nổi bật. Người đứng sát nhau hoặc đồ vật chạm nhân vật có thể dính vào nhau. Dùng cọ hoặc chọn theo màu để sửa viền và ngón tay. Khi cần lấy lại phần rời, chuyển về ảnh gốc bằng `Tab` và tô thêm.
