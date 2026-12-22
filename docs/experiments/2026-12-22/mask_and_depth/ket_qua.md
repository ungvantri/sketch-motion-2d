# Tách nền và góc nhìn 2.5D ngày 22/12/2026

## KT01 và KT02. Tách nền, giữ nét và sửa vùng

**Ca lỗi.** Mở Mochi đã ghép lên nền xanh dưới dạng ảnh BGR. Bản cũ coi cả hình chữ nhật là nhân vật. Với nét chì nhạt hoặc áo trắng hở viền, nền lại tràn vào thân. Cần giữ áo và nét viền, để lộ phông qua khoảng trống giữa hai chân, giữ nguyên tệp nguồn và alpha của PNG.

![Đầu vào, kết quả cũ và kết quả mới trên phông tối](so_sanh.png)

**Cơ sở.** Chương 1 tr. 13–15, 54 về kênh màu. Chương 2 tr. 65–68, 72–76 về lọc. Chương 4 tr. 24, 31–35 về hình thái học, lấp vùng và liên thông. Chương 5 tr. 40–42, 54, 56–57 về ngưỡng và phân vùng. Xem [đối chiếu bài giảng](../../../report/Report.md#bai-giang) và [mã tách nền](../../../../src/character/background_removal.py).

### Cách đo

Dùng [prepare_image](../../../../src/character/preparation.py) ở kích thước 400 × 500 px. Mỗi ảnh có một đáp án nhị phân. IoU là số pixel giao chia số pixel hợp của hai mặt nạ. Cột thiếu đếm pixel thuộc đáp án bị loại. Cột dư đếm pixel ngoài đáp án còn giữ. Hai cột này tính trên kết quả mới trước sửa tay. Trung bình tính theo ảnh, mỗi ảnh có trọng số bằng nhau.

- Ba tệp đầu thuộc [bộ mẫu](../../../../assets/samples/drawings/). Bật `photo=True` cho hai tệp JPG và ảnh bóng mạnh. Đáp án 11 ảnh đầu lấy từ `character_ground_truth()` trong [sample_drawings.py](../../../../tools/sample_drawings.py).
- Dùng `draw_character()` rồi thay màu ngoài đáp án bằng bộ ba BGR trong bảng. Với áo hở, đổi `drawing[217:225, 163:172]` thành trắng. Với bóng mạnh, dùng `make_paper_photo(draw_character(ink=(150,)*3), shadow=0.4, noise=13, seed=0)`.
- Dùng `alpha_over` ghép Mochi lên ba nền đặc. So mặt nạ với miền alpha nguồn lớn hơn 127. Dòng cuối dùng PNG gốc, đáp án là miền alpha dương. Để xem mã tách nền của bản trước, chạy `git show 7e3ec65:src/character/background_removal.py`.

| Ảnh hoặc biến thể | IoU trước | IoU sau | Thiếu (px) | Dư (px) |
| --- | ---: | ---: | ---: | ---: |
| sample_character.png | 0,9993 | 1,0000 | 0 | 0 |
| sample_paper_photo.jpg | 0,9989 | 0,9995 | 4 | 14 |
| sample_pencil_photo.jpg | 0,9989 | 0,9995 | 4 | 14 |
| Nền tối (55, 39, 32) | 0,1753 | 1,0000 | 0 | 0 |
| Xám (148, 148, 148) | 0,9993 | 1,0000 | 0 | 0 |
| Xanh ngọc (191, 175, 94) | 0,9993 | 1,0000 | 0 | 0 |
| Xanh (190, 95, 32) | 0,1753 | 1,0000 | 0 | 0 |
| Kem (215, 232, 244) | 0,9993 | 1,0000 | 0 | 0 |
| Hở viền áo 8 px | 0,7715 | 1,0000 | 0 | 0 |
| Chì, bóng mạnh và nhiễu | 0,7000 | 0,9777 | 671 | 114 |
| Chì (185, 185, 185) | 0,5134 | 1,0000 | 0 | 0 |
| Mochi trên trắng (255, 255, 255) | 0,9774 | 0,9809 | 0 | 1.235 |
| Mochi trên xanh (198, 128, 48) | 0,3174 | 0,9990 | 0 | 62 |
| Mochi trên tối (44, 44, 44) | 0,3174 | 0,9978 | 142 | 0 |
| Mochi với alpha gốc | 1,0000 | 1,0000 | 0 | 0 |
| **Trung bình** | **0,7295** | **0,9970** | | |

### Tham số thử nghiệm

1. Lấy trung vị từng kênh ở bốn cạnh. Đại lượng `d` là độ lệch tuyệt đối lớn nhất trong ba kênh so với màu đó. Lấy phân vị 85 của `d` ở mép làm độ phân tán `p`. Khi `p > 38`, dùng Otsu và đóng 5 × 5. Các ảnh còn lại lấy `d > min(40, round(1.8p + 5))`.
2. Nếu `p = 0`, bỏ pixel sát nền có độ lệch dưới 45% cực đại trong vùng 3 × 3. Nếu có dao động, bỏ thành phần rời dưới 6 px. Với nền có kênh trung vị nhỏ nhất ≤ 215, giữ trực tiếp vùng khác màu.
3. Trên nền sáng, loại dải dày khỏi tập nét cần nối bằng phép mở vuông góc dài 9 px, giữ đoạn dọc hoặc ngang từ 3 px. Đóng theo hướng của nét với chiều dài 9 px, giảm còn 5 px nếu `p > 15`. Đổ nước từ viền phụ 1 px. Nền quá biến thiên dùng phép đóng của nhánh Otsu trước khi đổ nước.
4. [Theo màu](mask.png) dùng 4 láng giềng, so từng kênh với điểm bấm, mặc định ±18. Bấm **Xóa bớt** tại (200, 390) trên ảnh làm việc Mochi nền trắng. Bỏ được 1.083 pixel dư, không loại pixel nào của đáp án, IoU đạt 0,9976. Dùng `Z` để hoàn tác. Nền nhiều hoa văn và vùng bị che vẫn cần cọ. Không suy ra độ chính xác trên ảnh thật từ bộ mẫu này.

**Kiểm tra nhận khớp sau khi thay mặt nạ.** Với Mochi buông hai tay, RTMPose có lần gán cả khuỷu, cổ tay và cổ chân sang phía đối diện, hai gối nằm trên hông. [Bước kiểm tra hình học](../../../../src/rigging/image_pose.py) chỉ đổi cặp trong trường hợp cả hai tay hướng xuống và các điểm đổi phía thẳng hàng trong phạm vi 25% bề rộng vai hoặc hông tương ứng. Nội suy gối khi đủ điều kiện, đánh dấu để kiểm tra. Sai số trung bình so với 15 mốc tham chiếu còn 9,36 px ở ca này. Mô hình nhận khớp giữ nguyên.

## KT03, KT04, KT06–KT08. Chiếu phối cảnh và tương tác

![Góc nhìn trên sân khấu](stage.png)

Áp dụng Chương 6 tr. 7–8 về tọa độ và phép biến đổi, mở rộng với phép chiếu ở [mục 3.2](../../../report/Report.md#muc-32). Các tham số là lựa chọn thử nghiệm. Lấy độ nổi đỉnh đầu và khuỷu bằng 22% chiều dài xương nối đến đó. Cổ tay thêm 30% chiều dài cẳng tay. Gối nhô ra 10% chiều dài đoạn ngắn hơn của đùi và cẳng chân. Góc tự xoay ±18° theo chu kỳ 8 giây, chỉnh tay ±25°. Đây là độ sâu mô phỏng trên hình vẽ có một mặt.

Dùng Mochi và hình người `draw_character()` với `REST_JOINTS`, mỗi nhân vật chạy 12 lựa chọn trong `PRESETS`. Với mỗi lựa chọn, lấy 80 tư thế tại `k/30` giây. Đặt thời gian góc nhìn `k/10` giây để quét gần trọn chu kỳ. Kiểm tra mặt nạ ở bốn cạnh và tìm alpha dương trong ô 7 × 7 quanh từng khớp chiếu. Đo riêng `StageSession.step` bằng `time.perf_counter`, không tính hiển thị, webcam hay ghi video.

| Nhân vật | Số khung | Khớp không gặp alpha | Khung chạm mép | Trung vị | Phân vị 95 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Mochi | 960 | 0 | 0 | 4,53 ms | 5,75 ms |
| Hình người | 960 | 0 | 0 | 3,19 ms | 4,37 ms |

- [Kiểm tra phối cảnh](../../../../tests/rendering/test_perspective.py) đối chiếu cả hai đầu từng xương ở −25°, 0° và +25°. Khi quay lại 2D, ảnh cùng tư thế trùng khớp từng pixel. Bóng trên phông không tham gia vùng va chạm.
- Dùng `BotSource`, seed 0, chế độ 2.5D. Trong 300 khung đập chuột, Mochi chạm 57 lần, hình người 48 lần. Trong 600 khung né vật cản, lần lượt né 5 và 8 vật, va chạm 1 và 0 lần. Đây là kiểm tra tự động của hai lượt ngắn.
- Trên Windows, dùng sự kiện PyGame để thử mở ảnh, chỉnh sửa, đổi phông, đổi nguồn, chuyển cả hai trò chơi, tạm dừng, quay và mở lại tệp. Khôi phục 15 khớp, góc +11° và phông 800 × 600. Dùng nguồn webcam giả lập, không bật camera thật.
- Giải mã đủ 240 khung MP4 thử từ mã nguồn ở 800 × 600, 30 khung/giây. Bản Windows sau giải nén đọc được hai trọng số, chạy ba chế độ và xuất được 60 khung 2.5D từ PNG qua đường dẫn tiếng Việt. Bộ kiểm thử đạt 212 ca. Bản không có trọng số đạt 209 ca, bỏ qua 3 ca suy luận.

### Lệnh kiểm tra từ thư mục gốc

```powershell
python -m pytest tests -q
python -m ruff check main.py src tests tools
python main.py --sample --depth --preset dance
python main.py --sample --depth --preset dance --auto 240 --video outputs/videos/thu-goc-nhin.mp4
```
