# SketchMotion

Ứng dụng hoạt hình 2D của nhóm 6, môn Xử lý ảnh số. [Báo cáo cuối kỳ](docs/report/Report_Nhom6.docx).

## Mở ứng dụng trên Windows

**Sau khi clone hoặc pull, nhấp đúp [CaiDatVaChay.bat](CaiDatVaChay.bat).** Lần đầu cần kết nối Internet. Tệp này tìm Python 3.12 64-bit có Tk, tạo môi trường `.venv`, cài thư viện, tải 7 mô hình chính (khoảng 343 MB) rồi mở SketchMotion. Nếu thiếu Python, tệp sẽ thử cài cho tài khoản hiện tại qua WinGet. Nếu máy không có WinGet, cài [Python 3.12 64-bit](https://www.python.org/downloads/release/python-31210/) với Tcl/Tk rồi nhấp đúp lại.

Nếu tải bị gián đoạn, mở lại `CaiDatVaChay.bat`. Chương trình giữ lại các thư viện đã đáp ứng yêu cầu và các mô hình đã tải đủ, đúng phiên bản. Hai tính năng AI nâng cao có [hướng dẫn cài riêng](#thiết-lập-ai-nâng-cao).

**Những lần sau**, nhấp đúp [SketchMotion.cmd](SketchMotion.cmd) để mở nhanh. Bạn cũng có thể thả ảnh, tệp `.sketchmotion` hoặc video lên biểu tượng này. Nếu dùng dòng lệnh, chạy từ thư mục chứa [main.py](main.py).

```powershell
& .\.venv\Scripts\python.exe -B main.py
```

Nhấn `M` để thử với Mochi. Để nhập ảnh riêng, chọn **một nhân vật nhìn thẳng, dang cả hai tay** ngang vai hoặc hơi chếch. Giữ trọn đầu, bàn tay và bàn chân trong khung. Nên có khoảng trống dưới nách và giữa hai chân.

| Màn hình | Thao tác chính |
| --- | --- |
| Nhân vật | `O` mở ảnh, `P` mở ảnh chụp giấy có bóng, `L` mở nhân vật đã lưu. |
| Tách nền | `T` tách chủ thể, `N` tách nét, `Shift + N` chỉ dùng nét vẽ. Dùng cọ để sửa. Nhấn `S` để lưu PNG trong suốt. |
| Soi chi tiết | `Ctrl` + lăn chuột hoặc `+` và `-` để phóng đến 800%. Giữ `Space` và kéo để di chuyển ảnh. Nhấn `0` để vừa khung. |
| Khung xương | Kéo các điểm khớp. Nhấn `C` để sửa đường cắt. Chuột trái tô bộ phận đã chọn, chuột phải trả về cách cắt tự động. |
| Sân khấu | `1` xem thử, `2` đập chuột, `3` né vật cản. `Tab` đổi nguồn điều khiển, `O` mở video, `Space` tạm dừng. |
| Lưu | `Ctrl + S` lưu nhân vật. Nhấn `R` trên sân khấu để bắt đầu hoặc kết thúc ghi MP4. |

Dùng `Enter` để tiếp tục, `Backspace` để quay lại và `F1` để xem phím tắt. Ở chế độ **Xem thử → Chuột**, kéo từng cổ tay để đổi dáng. Nhấp chuột phải để trả nhân vật về giữa với tư thế ban đầu.

## Dựng chuyển động bằng AI

SketchMotion tự nạp bộ làm mượt khi vào sân khấu với ảnh riêng hoặc Mochi. Trong lúc chờ, nhân vật giữ nguyên tư thế, video và đồng hồ trò chơi chưa chạy. Cả hai trò chơi đều làm mượt màu ở vùng khớp và giữ nguyên vùng va chạm. Tên đề tài, thành viên nhóm 6 và MSSV luôn nằm ở cột bên phải, ngoài khung hình được ghi vào MP4.

Khâu xử lý ảnh đầu vào vẫn giữ các bước đã học. Chẳng hạn, với hình vẽ trên giấy, ứng dụng có thể hiệu chỉnh ánh sáng, lọc nhiễu, phân ngưỡng Otsu và dùng phép đóng để khép nét đứt. Sau khi tách nền và đặt 15 khớp, ứng dụng dùng bộ sinh của [First Order Motion Model](https://github.com/AliaksandrSiarohin/first-order-model) với trọng số TaiChi. Bộ sinh nhận ảnh gốc và dáng mới, rồi dựng lại vùng tiếp giáp giữa các lớp xoay khác góc. Phần còn lại giữ chi tiết từ lớp ảnh gốc. Nếu mặt nạ mất bàn tay hoặc khớp đặt sai, hãy sửa ở hai bước đầu trước khi dựng.

Với tranh có tay áo liền màu, SketchMotion đo bề rộng ống tay trên ảnh gốc và nối mép dưới tay áo với sườn khi nhân vật giơ tay. Nếu khuỷu nằm trên đường chéo, chương trình còn xét vị trí cổ tay và khoảng trống ở nách để phân biệt tay dang với tay buông. Nếu bạn đã sửa đường cắt bằng cọ gần vai, chương trình ưu tiên nét sửa của bạn.

Khi tạo góc nhìn mới, ứng dụng tạm nhường GPU cho tác vụ đó rồi tự nạp lại bộ làm mượt khi hoàn tất hoặc khi bạn hủy. Nếu máy thiếu trọng số hoặc không chạy được CUDA, ứng dụng báo lỗi và tiếp tục ghép lớp 2D. Khi xuất video bằng dòng lệnh, bộ làm mượt cũng tự bật. Thêm `--body-ai` nếu muốn dừng xuất khi không nạp được mô hình.

```powershell
& .\.venv\Scripts\python.exe -B main.py --image "nhan-vat.png" --preset wave --body-ai --auto 120 --video "vay-tay.mp4"
```

Trong **Xem thử**, khi bạn kéo nhanh cổ tay qua ngực, khuỷu tay sẽ gập và chuyển dần sang tư thế mới. Hãy để vài khung hình cho tay theo kịp chuột. Khi thử **Bước ngang** hoặc **Bật nhảy**, quan sát chân trụ ở nhịp lấy đà và tiếp đất. Riêng **Đấm luân phiên** có thêm găng vẽ ở cổ tay. Găng không làm thay đổi ảnh gốc hay vùng va chạm trong trò chơi.

## Góc nhìn 2D

Trong **Sân khấu → Xem thử**, nhấn `G`, kiểm tra phần đầu đã tách rồi chọn **Tạo góc nhìn**. Chọn **Chỉ đầu** hoặc **Cả người**. Nhấn `Q` và `E` để xoay trái hoặc phải, `0` để về chính diện. Hai mức góc mỗi bên là 35° và 60°. Có thể tạo lại riêng từng góc.

Ở **Cả người**, vai, thân và chân được điều chỉnh theo hướng nhìn. Khi một tay ở phía xa đưa chéo ngực, cẳng tay có thể đi ra trước áo. Các góc vẫn dùng lớp ảnh 2D nên nếp vải và phần mặt khuất có thể khác ảnh thật.

Mochi có sẵn bốn góc vẽ nghiêng. Nếu đã tạo góc bằng AI, bạn có thể chuyển giữa **Hình vẽ** và **Ảnh đã tạo** trong bảng `G`. Ứng dụng lưu các góc tạo bằng AI trong `outputs/views/` theo ảnh đầu của nhân vật. Sau khi xóa bộ nhớ đệm, hãy tạo lại các góc bằng `G`. Tệp `.sketchmotion` không chứa bộ góc này.

## Dữ liệu trên máy

- [src/](src/) chứa mã nguồn. [assets/](assets/) chứa Mochi, phông nền, động tác, giao diện, hình trong trò chơi và giấy phép.
- `assets/models/` chứa bảy mô hình chính. Hai tính năng AI dùng chung `.venv-views/`. Góc nhìn dùng `stable-zero123/`, dựng chuyển động dùng `fomm-taichi-2d.safetensors`. Giữ `.venv/` để chạy ứng dụng.
- `outputs/` được tạo khi cần. Nhân vật nằm trong `characters/`, ảnh tách nền trong `cutouts/`, video trong `videos/` và khung hình chạy tự động trong `previews/`. Sao lưu nhân vật và bản xuất cần giữ trước khi dọn thư mục này.

## Kiểm tra và thiết lập trên máy khác

Kiểm tra bảy mô hình chính và thử dựng một tư thế bằng TaiChi nếu có GPU tương thích. Lệnh này không mở webcam.

```powershell
& .\.venv\Scripts\python.exe -B main.py --check-models
```

Nếu muốn cài thủ công, dùng Python 3.12 có Tk và [requirements.txt](requirements.txt). Lệnh cuối kiểm tra và tải những mô hình còn thiếu hoặc sai phiên bản.

```powershell
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe -m tools.download_models
```

### Thiết lập AI nâng cao

Làm mượt chuyển động bằng TaiChi và tạo góc nhìn bằng Stable Zero123 dùng môi trường riêng trên máy có GPU NVIDIA tương thích. Ví dụ dưới đây dùng PyTorch CUDA 12.6.

```powershell
python -m venv .venv-views
& .\.venv-views\Scripts\python.exe -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cu126
& .\.venv-views\Scripts\python.exe -m pip install -r requirements-views.txt
```

Nếu thiếu bộ dựng chuyển động, chạy `& .\.venv-views\Scripts\python.exe -m tools.download_body`. Công cụ tải [trọng số TaiChi](https://huggingface.co/gqy2468/first-order-model/blob/main/taichi-cpk.pth.tar) khoảng 751 MB, kiểm tra SHA-256 và chỉ giữ bộ sinh khoảng 16 MB. [Giấy phép MIT](assets/characters/LICENSE-FOMM.txt) áp dụng cho mã nguồn FOMM. Trang tải trọng số không ghi giấy phép riêng cho trọng số.

Nếu thiếu mô hình góc nhìn, chạy `& .\.venv\Scripts\python.exe -m tools.download_views`. Nhóm dùng [Stable Zero123](https://huggingface.co/stabilityai/stable-zero123) cho nghiên cứu phi thương mại.

[tools/](tools/) chứa mã tải và kiểm tra trọng số, chuyển đổi BodyPix và tạo góc nhìn. Khi đã có đủ mô hình, SketchMotion xử lý ảnh trên máy.
