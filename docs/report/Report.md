**BỘ GIÁO DỤC VÀ ĐÀO TẠO**

**TRƯỜNG ĐẠI HỌC CÔNG NGHỆ KỸ THUẬT TP. HỒ CHÍ MINH (HCM-UTE)**

**KHOA CÔNG NGHỆ THÔNG TIN**

**ĐỒ ÁN MÔN HỌC XỬ LÝ ẢNH SỐ**

> Ứng dụng xử lý ảnh số trong hoạt họa hình vẽ 2D theo chuyển động người dùng thời gian thực

**Hệ thống SketchMotion**

**Giảng viên hướng dẫn**

PGS.TS. Hoàng Văn Dũng

**Sinh viên thực hiện – Nhóm 6**

| **Họ và tên**     | **MSSV** |
|-------------------|:--------:|
| Nguyễn Quang Vinh | 24110385 |
| Nguyễn Minh Huân  | 24110220 |
| Ung Văn Trí       | 24110361 |

*Tp. Hồ Chí Minh, tháng 10 năm 2026*

**Bản cập nhật kỹ thuật ngày 22/12/2026** · [Tra cứu đường đi của dữ liệu, hàm và tệp](huong_dan_ma_nguon.md) · [Chạy thử](../../README.md#chay-thu)

## Tóm tắt

SketchMotion nhận một ảnh nhân vật hoặc nét vẽ bằng chuột, cho phép chỉnh mặt nạ, dựng bộ xương 2D và điều khiển nhân vật trên sân khấu. Đề tài tập trung vào ba vấn đề xử lý ảnh. Thứ nhất, làm sao giữ phần áo trắng có cùng màu với giấy. Thứ hai, làm sao xoay cẳng tay quanh đúng khuỷu mà không làm mờ ảnh qua nhiều lần biến đổi. Thứ ba, làm sao để chỉ những điểm thật sự hiển thị mới tham gia tương tác. Mặt nạ dựa trên liên thông, phép biến đổi affine trên ảnh con gốc và kiểm tra alpha sau biến đổi giải quyết lần lượt ba vấn đề trên.

U²-NetP tách chủ thể trên ảnh có nền phức tạp. RTMPose-M gợi ý các khớp của hình vẽ. MediaPipe Pose Landmarker Lite cung cấp tư thế điều khiển. Trên năm tư thế của cùng một nhân vật mẫu, sai số trung bình sau xử lý là [11,52 px](#bang-49) trên khung 400 × 500. Trên một ảnh kiểm thử của Google, 12 mốc điều khiển lệch trung bình [5,34 px](#bang-410) so với tọa độ đi kèm. Hai phép đo dùng thang ảnh và dữ liệu khác nhau nên không dùng để xếp hạng hai mô hình. Hiệu năng đầu cuối với camera vật lý và độ chính xác trên tranh vẽ tay độc lập còn cần kiểm chứng.

# MỤC LỤC
1. [Mở đầu](#phan-1)
2. [Cơ sở lý thuyết, công cụ và môi trường phát triển](#phan-2)
3. [Phân tích, thiết kế giải pháp](#phan-3)
4. [Thực nghiệm và đánh giá](#phan-4)
5. [Kết luận và hướng phát triển](#phan-5)
6. [Tài liệu tham khảo](#tai-lieu)

**Tra nhanh** · [Đối chiếu bài giảng](#bai-giang) · [Dữ liệu bàn giao](#du-lieu) · [Ba mô hình](#kiem-tra-mo-hinh) · [Kiểm thử và bàn giao](#ban-giao)

# DANH MỤC VIẾT TẮT

| **Ký hiệu** | **Tên đầy đủ** | **Ý nghĩa trong báo cáo** |
|----|----|----|
| 2D | Two-dimensional | Hai chiều, biểu diễn trên mặt phẳng ảnh |
| 3D | Three-dimensional | Ba chiều, có thêm thông tin chiều sâu |
| FK | Forward Kinematics | Động học thuận, tính vị trí khớp từ gốc, góc và chiều dài xương |
| FPS | Frames per second | Số khung hình mỗi giây |
| IK | Inverse Kinematics | Động học nghịch, tính góc xương để cổ tay tới một vị trí cho trước |
| IoU | Intersection over Union | Tỷ lệ giao trên hợp giữa hai vùng, dùng chấm điểm mặt nạ |
| MSSV | Mã số sinh viên | Mã định danh của sinh viên thực hiện |
| OpenCV | Open Source Computer Vision Library | Thư viện xử lý ảnh và thị giác máy tính |
| RGB | Red, Green, Blue | Ba kênh màu đỏ, lục và lam |
| RGBA | Red, Green, Blue, Alpha | Ba kênh màu kèm kênh biểu diễn độ đục |
| VS Code | Visual Studio Code | Môi trường soạn thảo mã nguồn |
| BGR / BGRA | Blue, Green, Red, Alpha | Thứ tự kênh mặc định khi đọc ảnh màu bằng OpenCV, có hoặc không có alpha |
| ONNX | Open Neural Network Exchange | Định dạng mô hình RTMPose chạy bằng ONNX Runtime |
| SimCC | Simple Coordinate Classification | Dự đoán vị trí độc lập trên hai trục, giải mã về pixel |
| ROI | Region of interest | Vùng ảnh cần xử lý, giới hạn bằng hộp bao |
| EMA | Exponential moving average | Trung bình trượt hàm mũ cho điểm mốc theo thời gian |

# DANH MỤC HÌNH ẢNH

[Hình 2.1. Phân biệt vùng trắng bên trong nhân vật với nền giấy](#hinh-21)

[Hình 3.1. Hai nhánh xử lý của SketchMotion](#hinh-31)

[Hình 3.2. Quan hệ giữa các khớp trên cây xương 2D](#hinh-32)

[Hình 3.3. Vị trí cổ tay trước và sau khi gập khuỷu tay](#hinh-33)

[Hình 4.1. Kết quả tách nền khi bóng đổ rất mạnh: ảnh gốc, M1, M2 và M3](#hinh-41)

[Hình 4.2. Ảnh gốc, xoay một lần từ ảnh gốc và xoay 37 lần liên tiếp](#hinh-42)

[Hình 4.3. Khuỷu tay phải gập 90° với overlap bằng 0, 3, 6 và 10 điểm ảnh](#hinh-43)

[Hình 4.4. Màn hình trò chơi đập chuột (trái) và vượt chướng ngại vật (phải)](#hinh-44)

[Hình 4.5. So sánh khớp gợi ý và khớp tham chiếu trên tám mẫu](#hinh-45)

[Hình 4.6. Giao diện webcam với điểm mốc mô phỏng](#hinh-46)

# DANH MỤC BẢNG

[Bảng 1.1. Yêu cầu chức năng và kết quả cần quan sát](#bang-11)

[Bảng 2.1. Vai trò của công cụ trong hệ thống](#bang-21)

[Bảng 2.2. Các hệ tọa độ trong quá trình hoạt họa](#bang-22)

[Bảng 3.1. Ảnh con và các khớp tham chiếu](#bang-31)

[Bảng 3.2. Dữ liệu trao đổi giữa sáu khâu xử lý](#bang-32)

[Bảng 3.3. Tình huống kiểm tra thiết kế](#bang-33)

[Bảng 4.1. Các mô-đun đã cài đặt theo sáu khâu xử lý](#bang-41)

[Bảng 4.2. IoU giữa mặt nạ và đáp án theo phương pháp tách nền](#bang-42)

[Bảng 4.3. Độ sắc nét của ảnh sau khi xoay](#bang-43)

[Bảng 4.4. Ảnh hưởng của vùng chồng lấn giữa các ảnh con](#bang-44)

[Bảng 4.5. Độ rung và độ trễ theo hệ số làm mượt alpha](#bang-45)

[Bảng 4.6. Độ lệch hướng cẳng tay khi mất điểm mốc cổ tay](#bang-46)

[Bảng 4.7. Thời gian xử lý từng khâu](#bang-47)

[Bảng 4.8. Mức độ đáp ứng các yêu cầu chức năng](#bang-48)

[Bảng 4.9. Sai số khớp trước và sau khi sửa](#bang-49)

[Bảng 4.10. Đối chiếu kết quả với dữ liệu kiểm thử MediaPipe](#bang-410)

<a id="phan-1"></a>

# PHẦN 1. MỞ ĐẦU

## 1.1. Phát biểu bài toán

Khi người dùng vẽ một nhân vật đang dang tay trên giấy, ảnh chụp lưu lại màu áo, đường viền và tư thế tại thời điểm đó. Muốn nhân vật gập khuỷu tay, người dùng phải xác định phần nào của hình vẽ cần xoay, đặt tâm xoay ở đâu và xử lý phần tiếp giáp với tay áo. Nếu chỉ xoay toàn bộ ảnh, cả nhân vật sẽ nghiêng theo. Nếu cắt riêng cẳng tay rồi xoay quanh tâm ảnh cắt, bàn tay có thể di chuyển đúng hướng nhưng khuỷu tay lại rời khỏi cánh tay trên.

Đây là một trở ngại đối với người biết vẽ nhưng chưa quen dựng xương và thiết lập chuyển động trong phần mềm hoạt họa. Nghiên cứu của Smith và cộng sự (2023) về hoạt họa hình người do trẻ em vẽ cho thấy có thể khai thác mặt nạ và vị trí khớp để chuyển từ hình vẽ sang biểu diễn phục vụ chuyển động [\[1\]](#tl-1). Với SketchMotion, nhóm tập trung vào tình huống người dùng muốn điều khiển chính nhân vật mình vừa vẽ bằng cử động trước webcam.

Bài toán của đề tài là tạo một chuỗi khung hình từ **một ảnh nhân vật 2D** và **một nguồn chuyển động**. Ảnh có thể được vẽ trực tiếp, tải lên từ tệp ảnh số hoặc chụp từ giấy. Nguồn chuyển động có thể là tư thế của một người trước webcam hoặc một động tác tích hợp sẵn trong ứng dụng. Đầu ra là nhân vật đã đổi tư thế, được ghép lên nền ảo và có thể tương tác với đối tượng trong trò chơi.

Ba khó khăn chính chi phối thiết kế của hệ thống.

1.  **Tách đúng hình vẽ khỏi nền.** Vùng áo chưa tô có thể cùng màu với giấy. Quyết định xóa nền cần xét cả vị trí vùng đó so với đường viền nhân vật.

2.  **Giữ tỷ lệ riêng của nhân vật.** Người điều khiển và nhân vật có thể có chiều dài tay khác nhau. Khi người dùng gập tay, nhân vật cần thể hiện được góc gập trong khi vẫn giữ chiều dài cẳng tay của hình vẽ.

3.  **Giữ chuyển động và hình ảnh ổn định.** Điểm mốc từ webcam có thể dao động hoặc bị che khuất. Trên ảnh kết quả, sai lệch nhỏ ở vai có thể làm cổ tay lệch khỏi mục tiêu. Sai lệch giữa hai ảnh con còn có thể làm lộ nền tại khuỷu tay.

## 1.2. Mục đích, yêu cầu cần thực hiện

### 1.2.1. Mục đích

Đề tài hướng đến việc giúp người dùng đưa một nhân vật tự vẽ vào hoạt động tương tác. Người dùng được xem và sửa kết quả tách nền, điều chỉnh vị trí khớp, sau đó thử chuyển động trước khi tham gia trò chơi. Cách làm bán tự động cho phép người vẽ quyết định những chi tiết khó suy ra từ ảnh, chẳng hạn vị trí khuỷu tay nằm bên trong một tay áo rộng.

Về xử lý ảnh số, nhóm nghiên cứu mối liên hệ giữa phân vùng ảnh, biến đổi hình học, nội suy, biến dạng và tổng hợp ảnh. Mặt nạ quyết định điểm ảnh nào thuộc nhân vật. Cấu trúc xương xác định từng bộ phận dịch chuyển ra sao. Phép biến dạng đưa màu sắc và đường nét đến vị trí mới. Cuối cùng, thứ tự lớp và kênh alpha quyết định phần nào còn nhìn thấy tại vùng chồng lấp.

Hai trò chơi tạo ra hai tình huống kiểm tra khác nhau. Trong **đập chuột**, người chơi cần đưa tay nhân vật đến một mục tiêu cụ thể. Trong **vượt chướng ngại vật**, người chơi cần điều khiển vị trí hoặc tư thế của nhân vật để né vật cản. Tình huống thứ nhất giúp quan sát độ ổn định của đầu chi, còn tình huống thứ hai giúp kiểm tra sự phối hợp giữa thân và các chi khi toàn bộ nhân vật di chuyển.

### 1.2.2. Yêu cầu chức năng

<a id="bang-11"></a>

**Bảng 1.1. Yêu cầu chức năng và kết quả cần quan sát**

| **Mã** | **Yêu cầu chức năng** | **Kết quả cần quan sát** |
|----|----|----|
| CN01 | Vẽ nhân vật trực tiếp hoặc tải ảnh, kể cả ảnh chụp hình vẽ trên giấy. | Người dùng xem được ảnh đầu vào với đúng tỷ lệ hình vẽ. |
| CN02 | Tiền xử lý, tách nền, tạo mặt nạ và cho phép tô thêm hoặc xóa vùng. | Nền ảo hiện qua vùng đã xóa. Chi tiết được khôi phục lấy đúng màu từ hình vẽ. |
| CN03 | Gợi ý khớp, cho phép kéo thả, phân vùng bộ phận và dựng xương 2D. | Các ảnh con nối đúng tại khớp đã hiệu chỉnh và cùng thuộc cây xương gốc hông. |
| CN04 | Thu video và theo dõi các điểm mốc của một người dùng. | Mỗi khung hình có tọa độ chuẩn hóa và thông tin cho biết điểm mốc nào đủ tin cậy. |
| CN05 | Ánh xạ và làm mượt chuyển động, biến đổi và ghép các ảnh con. | Khi gập tay, cẳng tay đi theo khuỷu, vẫn giữ tỷ lệ và đường nét của hình vẽ. |
| CN06 | Hiển thị nhân vật trên nền ảo theo thời gian thực. | Người dùng quan sát được phản hồi của nhân vật khi thay đổi tư thế. |
| CN07 | Dùng tay nhân vật chạm mục tiêu trong trò chơi đập chuột. | Trò chơi nhận biết lần chạm hợp lệ, cập nhật mục tiêu, điểm số và trạng thái. |
| CN08 | Điều khiển nhân vật né hoặc vượt vật cản bằng cử động cơ thể. | Trò chơi phân biệt va chạm với vượt qua vật cản và cập nhật điểm số, trạng thái tương ứng. |

Động tác tích hợp sẵn cung cấp một cách xem thử nhân vật khi chưa sử dụng webcam. Cùng một động tác có thể được phát lại trước và sau khi chỉnh khớp, giúp người dùng nhận ra thay đổi do vị trí điểm neo.

## 1.3. Phạm vi và đối tượng

### 1.3.1. Phạm vi thực hiện

SketchMotion tập trung vào nhân vật dạng người nhìn chính diện trên mặt phẳng 2D. Điều kiện thuận lợi là hình vẽ có đường bao dễ nhận biết, phần đầu và thân phân biệt được, hai tay và hai chân ít chồng lên nhau. Với ảnh chụp giấy, ánh sáng không đều, bóng đổ và nếp gấp có thể gây nhầm lẫn giữa nét vẽ và nền. Người dùng được phép sửa mặt nạ và vị trí khớp ở bước chuẩn bị.

Ở nhánh webcam, hệ thống theo dõi một người trong mỗi khung hình. Các cử động được xem xét gồm giơ tay, gập khuỷu tay, nghiêng thân và dịch chuyển sang hai bên. Chuyển động hướng thẳng về phía máy ảnh có thể làm hình chiếu cẳng tay ngắn lại dù chiều dài thật không đổi. Vì vậy, đề tài ưu tiên chuyển động quan sát rõ trên mặt phẳng ảnh.

Đề tài giới hạn ở hoạt họa 2D có hiệu chỉnh của người dùng. Việc tái dựng hình thể 3D, mô phỏng vật lý phức tạp và tự động xử lý mọi kiểu hình vẽ nằm ngoài phạm vi nghiên cứu. Khi tay che kín một phần thân trong ảnh gốc, ảnh chỉ cung cấp màu của vùng đang nhìn thấy. Khả năng phục hồi chính xác họa tiết bị che vì thế cũng có giới hạn.

### 1.3.2. Đối tượng

- **Đối tượng nghiên cứu** gồm ảnh nhân vật 2D, mặt nạ nhân vật và bộ phận, cấu trúc xương, chuỗi điểm mốc từ webcam cùng các phép biến đổi và tổng hợp ảnh theo thời gian.

- **Đối tượng sử dụng** gồm học sinh, sinh viên, người yêu thích vẽ, người sáng tạo nội dung số và người muốn trải nghiệm điều khiển nhân vật bằng chuyển động cơ thể.

<a id="phan-2"></a>

# PHẦN 2. CƠ SỞ LÝ THUYẾT, CÔNG CỤ VÀ MÔI TRƯỜNG PHÁT TRIỂN

## 2.1. Ngôn ngữ, môi trường lập trình và thư viện

Nhóm sử dụng Python để tổ chức chương trình thành các mô-đun. Khâu chuẩn bị tạo ra dữ liệu có thể dùng lại trong suốt phiên hoạt họa, gồm ảnh con, vị trí khớp và chiều dài xương. Khâu xử lý theo thời gian thực tiếp nhận tư thế mới, cập nhật phép biến đổi và dựng khung hình. Cách phân chia này giúp tránh lặp lại việc tách nền và phân vùng nhân vật mỗi khi webcam cung cấp một ảnh mới.

<a id="bang-21"></a>

**Bảng 2.1. Vai trò của công cụ trong hệ thống**

| **Công cụ** | **Vai trò** | **Công việc trong SketchMotion** |
|----|----|----|
| Python | Ngôn ngữ lập trình | Tổ chức luồng dữ liệu, tính toán tọa độ, góc và ma trận biến đổi, phối hợp các mô-đun. |
| VS Code | Môi trường phát triển | Soạn thảo, tổ chức mã nguồn và kiểm tra giá trị trung gian khi gỡ lỗi. |
| OpenCV | Xử lý ảnh và thu nhận video | Đọc ảnh, thay đổi kích thước, xử lý mặt nạ, biến đổi hình học và đọc khung hình webcam [\[2\]](#tl-2), [\[3\]](#tl-3). |
| PyGame | Hiển thị và tương tác | Tiếp nhận sự kiện, hiển thị khung hình, cập nhật đối tượng và trạng thái trò chơi [\[4\]](#tl-4). |
| NumPy | Biểu diễn dữ liệu | Mảng pixel, mặt nạ, vectơ tọa độ, ma trận affine và tính toán vị trí gần nhất. |
| RTMPose-M Body7 và ONNX Runtime | Khớp trong hình tĩnh | Suy luận trên CPU từ ảnh đã tách nền, gợi ý tư thế ban đầu [10](#tl-10). |
| MediaPipe Pose Landmarker Lite | Tư thế người | Phát hiện và ước lượng điểm mốc của một người từ khung hình RGB [9](#tl-9). |
| Tk và PyGame | Giao diện | Tk mở hộp chọn tệp. PyGame quản lý nét vẽ, sửa mặt nạ, kéo khớp, sân khấu và phím tắt. |
| pytest và PyInstaller | Kiểm chứng và đóng gói | Thử từng phép biến đổi, mô phỏng sự kiện và tạo gói chạy ngoại tuyến cho Windows. |
| imageio-ffmpeg và FFmpeg | Xuất video | Mã hóa từng khung BGR thành H.264, đóng gói MP4 trong thư mục do người dùng chọn hoặc `outputs/videos/`. |

Khi trao đổi dữ liệu giữa các mô-đun, cần thống nhất thứ tự kênh màu, khoảng giá trị của alpha và hệ tọa độ. Ví dụ, một ảnh có thể hiển thị đúng hình dạng nhưng bị đổi màu đỏ thành xanh lam nếu nơi đọc và nơi hiển thị hiểu thứ tự kênh khác nhau. Tương tự, dùng tọa độ trong ảnh con như tọa độ màn hình sẽ làm sai tâm xoay dù góc tính được là chính xác.

## 2.2. Phương pháp và kỹ thuật xử lý ảnh sử dụng

Mục này trình bày các nguyên lý cần thiết để chuyển một ảnh tĩnh thành nhiều tư thế. Các công thức mô tả quan hệ giữa dữ liệu đầu vào và đầu ra. Việc lựa chọn thuật toán cụ thể cho từng khâu và giá trị tham số thuộc bước hiện thực hóa thiết kế.

### 2.2.1. Biểu diễn ảnh màu, mặt nạ và kênh alpha

Xét ảnh có chiều rộng $`W`$ và chiều cao $`H`$. Mỗi vị trí $`(x,y)`$ chứa một bộ màu $`C(x,y) = (R,G,B)`$. Khi bổ sung kênh alpha, mỗi điểm ảnh có dạng $`(R,G,B,\alpha)`$. Trong các công thức của báo cáo, $`\alpha`$ được chuẩn hóa về đoạn $`\lbrack 0,1\rbrack`$. Giá trị 0 biểu thị trong suốt hoàn toàn, giá trị 1 biểu thị che phủ hoàn toàn và các giá trị trung gian biểu thị che phủ một phần [\[5\]](#tl-5).

Mặt nạ nhị phân $`M`$ mô tả vùng cần giữ. Với ảnh đầu vào có độ đục $`\alpha_{0}`$, độ đục sau khi áp dụng mặt nạ là

```math
\alpha(x,y) = \alpha_{0}(x,y)\, M(x,y),\quad\quad M(x,y) \in \{ 0,1\}.
```

Với ảnh chụp thông thường không có kênh alpha, có thể xem $`\alpha_{0} = 1`$ trên toàn ảnh. Với hình vẽ đã có vùng trong suốt, biểu thức trên giữ được độ đục ban đầu ở phần người dùng chọn giữ lại. Việc lưu ảnh màu gốc riêng với mặt nạ còn cho phép phục hồi màu khi người dùng tô lại vùng đã xóa nhầm.

<a id="hinh-21"></a>

```text
    Ảnh trên giấy           Mặt nạ cần giữ          Ghép lên nền mới

      · · · · ·                0 0 0 0 0               + + + + +
      · ■ ■ ■ ·                0 1 1 1 0               + ■ ■ ■ +
      · ■ · ■ ·                0 1 1 1 0               + ■ · ■ +
      · ■ ■ ■ ·                0 1 1 1 0               + ■ ■ ■ +
      · · · · ·                0 0 0 0 0               + + + + +
```

**Hình 2.1. Phân biệt vùng trắng bên trong nhân vật với nền giấy**

Dấu · biểu diễn màu trắng, ■ là nét vẽ và + là nền ảo. Giả sử ô trắng ở giữa là phần áo chưa tô. Ô này và giấy bên ngoài có cùng màu nhưng cần nhận hai giá trị mặt nạ khác nhau. Nếu khoảng trắng lại là khe giữa cánh tay và thân, người dùng cần giữ khe đó trong suốt. Ý nghĩa của vùng ảnh quyết định kết quả hiệu chỉnh.

### 2.2.2. Chuẩn hóa kích thước, khử nhiễu và hiệu chỉnh độ sáng

Khi thay đổi kích thước, hai trục cần cùng tỷ lệ để tránh làm nhân vật cao hơn hoặc rộng hơn so với hình gốc. Nếu ảnh kích thước $`W \times H`$ cần nằm trọn trong vùng $`W_{d} \times H_{d}`$ với kích thước lớn nhất có thể, ta chọn tỷ lệ nhỏ hơn giữa hai tỷ lệ theo chiều rộng và chiều cao. Khi đó, hệ số $`s`$ và tọa độ mới được tính bằng

```math
s = \min\left( \frac{W_{d}}{W},\frac{H_{d}}{H} \right),\quad\quad(x',y') = (sx + d_{x},\mspace{6mu} sy + d_{y}).
```

Cặp $`(d_{x},d_{y})`$ là độ dời khi đặt ảnh đã đổi kích thước vào vùng đích. Ảnh, mặt nạ và các điểm khớp đã có phải dùng cùng phép đổi tọa độ. Chẳng hạn, ảnh $`800 \times 600`$ đặt giữa khung $`400 \times 400`$ sẽ có kích thước $`400 \times 300`$, chừa 50 điểm ảnh ở phía trên và phía dưới. Điểm $`(200,100)`$ trên ảnh gốc chuyển thành $`(100,100)`$ trong khung mới.

Đối với ảnh chụp giấy, nhiễu có thể tạo ra các đốm nhỏ rời rạc, còn ánh sáng không đều làm cùng một màu giấy có độ sáng khác nhau giữa các vùng. Khử nhiễu giúp giảm biến động cục bộ trước khi phân vùng. Nếu làm trơn quá mạnh, các nét mảnh như ngón tay hoặc đường viền cổ tay có thể bị mất [\[6\]](#tl-6). Việc hiệu chỉnh độ sáng cần hỗ trợ nhận biết nền mà vẫn giữ được màu sắc người dùng đã chọn cho nhân vật.

### 2.2.3. Phân vùng nhân vật và phân vùng bộ phận

Phân vùng nhân vật xác định tập điểm ảnh thuộc hình vẽ. Phân vùng bộ phận tiếp tục xác định nhóm điểm ảnh đi cùng mỗi xương khi nhân vật chuyển động. Ví dụ, đường viền ngoài của tay có thể đã tách khỏi nền chính xác nhưng ranh giới giữa cánh tay trên và cẳng tay vẫn cần vị trí khuỷu tay để xác định.

Gọi $`\Omega`$ là vùng nhân vật và $`\Omega_{i}`$ là vùng của bộ phận thứ $`i`$ trong tư thế ban đầu. Với mười bộ phận của SketchMotion, các vùng cần thỏa mãn điều kiện bao phủ

```math
\Omega_{i} \subseteq \Omega,\quad\quad\underset{i = 1}{\bigcup^{10}}\Omega_{i} = \Omega.
```

Điều kiện này cho phép hai vùng kề nhau cùng chứa một phần ảnh ở khớp. Nếu cắt sát hai bên khuỷu tay, hai mép cắt có thể tách ra khi xoay. Nếu phần giao quá rộng, họa tiết tay áo có thể xuất hiện hai lần. Vì vậy, cần xem cả tư thế ban đầu lẫn tư thế gập tay khi đánh giá đường phân chia.

### 2.2.4. Hệ tọa độ và cấu trúc xương 2D

Báo cáo dùng hệ tọa độ ảnh có gốc ở góc trên bên trái, trục $`x`$ hướng sang phải và trục $`y`$ hướng xuống dưới. Cùng một vị trí giải phẫu có thể mang nhiều cặp tọa độ tùy theo ảnh đang xét.

<a id="bang-22"></a>

**Bảng 2.2. Các hệ tọa độ trong quá trình hoạt họa**

| **Hệ tọa độ** | **Đơn vị và gốc tham chiếu** | **Mục đích** |
|----|----|----|
| Khung hình webcam | Tọa độ chuẩn hóa theo chiều rộng và chiều cao của khung hình | Lưu điểm mốc của người điều khiển theo thời gian. |
| Ảnh nhân vật | Điểm ảnh tính từ góc trên trái của hình đã chuẩn hóa | Đặt khớp, đo chiều dài xương và xác định vùng cắt ban đầu. |
| Ảnh con | Điểm ảnh tính từ góc trên trái của vùng cắt | Xác định điểm neo dùng để xoay từng bộ phận. |
| Màn hình | Điểm ảnh tính từ góc trên trái của vùng hiển thị | Đặt nhân vật, mục tiêu và vật cản vào cùng không gian tương tác. |

Cây xương lưu quan hệ cha – con giữa các đoạn nối khớp. Khi thân nghiêng, vai thay đổi vị trí và kéo theo cả cánh tay. Khi chỉ gập khuỷu, vai có thể giữ nguyên trong khi cổ tay thay đổi vị trí. Động học thuận (FK) mô tả cách tính lần lượt các vị trí này từ gốc của cây, góc tại khớp và chiều dài của từng đoạn [\[7\]](#tl-7).

### 2.2.5. Theo dõi tư thế và làm mượt theo thời gian

Tại thời điểm $`t`$, một điểm mốc của người dùng được mô tả bằng vị trí chuẩn hóa $`(u_{t},v_{t})`$ và độ tin cậy $`c_{t}`$. Hai điểm mốc ở hai đầu một đoạn xương cho biết hướng của đoạn đó trên mặt phẳng ảnh. Nếu một điểm bị che khuất, hướng suy ra có thể thay đổi đột ngột dù người dùng đứng yên.

Lọc theo độ tin cậy và làm mượt theo thời gian giải quyết hai vấn đề khác nhau. Lọc xác định phép đo nào có thể dùng để tính tư thế. Làm mượt giảm dao động giữa các phép đo hợp lệ kế tiếp. Làm mượt quá mạnh có thể khiến tay nhân vật đến mục tiêu trễ hơn tay người chơi. Khi chọn phương pháp, cần xét cả độ rung lúc đứng yên và khả năng theo kịp lúc đổi hướng.

### 2.2.6. Biến đổi hình học và nội suy ảnh

Phép biến đổi affine mô tả việc đưa một điểm $`p`$ của ảnh con sang vị trí $`p'`$ trên ảnh đích thông qua ma trận $`A`$ và vectơ tịnh tiến $`b`$ theo biểu thức

```math
p' = Ap + b,\quad\quad A = \begin{bmatrix}
a_{11} & a_{12} \\
a_{21} & a_{22}
\end{bmatrix}.
```

Trong SketchMotion, phần tuyến tính mô tả phép xoay và co giãn nhẹ khi cần. Thành phần tịnh tiến đưa điểm neo về đúng vị trí khớp. Mỗi bộ phận có một phép biến đổi riêng, nhờ đó cẳng tay có thể đổi hướng trong khi thân vẫn đứng yên.

Với $`A`$ khả nghịch, một điểm đích $`p'`$ tương ứng với vị trí nguồn $`p = A^{- 1}(p' - b)`$. Tọa độ nguồn thường không nguyên. Nội suy ước lượng giá trị tại vị trí này từ các mẫu trên lưới ảnh [\[2\]](#tl-2). Chẳng hạn, một vị trí nằm giữa hai điểm ảnh ở mép áo cần xét cả màu và độ đục. Nếu chỉ nội suy màu mà bỏ qua alpha, viền áo có thể mang theo màu của nền đã xóa.

### 2.2.7. Thứ tự lớp, hòa trộn alpha và làm mềm biên khớp

Thứ tự lớp quyết định bộ phận nào che bộ phận nào khi các ảnh con giao nhau. Với lớp trước có màu $`C_{s}`$, độ đục $`\alpha_{s}`$ và lớp phía sau có màu $`C_{b}`$, độ đục $`\alpha_{b}`$, quan hệ giữa màu và độ đục sau khi ghép được mô tả trong tiêu chuẩn W3C [\[8\]](#tl-8) bằng hai biểu thức

```math
\alpha_{o} = \alpha_{s} + (1 - \alpha_{s})\alpha_{b},
```

```math
\alpha_{o}C_{o} = \alpha_{s}C_{s} + (1 - \alpha_{s})\alpha_{b}C_{b}.
```

Khi $`\alpha_{o} > 0`$, chia vế phải cho $`\alpha_{o}`$ để thu được màu $`C_{o}`$. Khi cả hai lớp đều trong suốt, điểm kết quả cũng trong suốt. Với nền ảo hoàn toàn đục, công thức màu rút gọn thành $`C_{o} = \alpha_{s}C_{s} + (1 - \alpha_{s})C_{b}`$.

Ví dụ, nếu một kênh màu của tay áo có giá trị 200, nền có giá trị 40 và độ đục của tay áo là $`0,75`$, giá trị ghép theo công thức trên là $`0,75 \times 200 + 0,25 \times 40 = 160`$. Ví dụ dùng cùng thang giá trị màu cho cả hai lớp.

Tại khuỷu tay, làm mềm biên giúp giảm sự thay đổi đột ngột của độ đục ở đường cắt. Biện pháp này chỉ có tác dụng khi ảnh con đã phủ đến vùng cần nối. Nếu giữa hai mảnh tồn tại một khoảng trống, cả hai giá trị alpha tại đó đều bằng 0. Khi ấy cần kiểm tra lại điểm neo hoặc vùng cắt trước khi điều chỉnh độ mềm của biên.

<a id="bai-giang"></a>

## 2.3. Đối chiếu kỹ thuật với bài giảng môn Xử lý ảnh số

Các trang dưới đây tính theo số trang PDF của bộ bài giảng PGS.TS. Hoàng Văn Dũng. Cột cuối chỉ rõ điều kiện kiểm tra trong đồ án để phân biệt kiến thức nền, thuật toán được dùng trong ứng dụng và hướng chưa triển khai.

| Chương, trang | Nội dung liên quan | Áp dụng và cách kiểm chứng trong SketchMotion |
| --- | --- | --- |
| [Chương 1](https://drive.google.com/file/d/13-qENw_NPNlIM6SOxw6HqwwoQPBWeubm/view?usp=sharing), tr. 13–15, 32–36, 54 | Ảnh số, chuỗi xử lý, tách kênh, đổi mức xám | So điểm ảnh biết trước giữa BGR, RGBA và PyGame. Trên PNG có alpha một phần, kiểm tra màu biên khi thay kích thước. |
| [Chương 2](https://drive.google.com/file/d/1TdhXtbkq-xfH5Hi0ii4tOmKNui5KU-n4/view), tr. 65–68, 72–76 và [thực hành](https://drive.google.com/file/d/1y0nWtkFcfJ-MbR04qwzwTnOHEJZf9b8c/view), tr. 1–5 | Lọc lân cận, Gaussian, trung vị | Dùng ảnh có bóng và nhiễu để đo IoU trước và sau khi chia nền sáng. Đối chiếu nét mảnh với ảnh gốc bằng Tab. |
| [Chương 3](https://drive.google.com/file/d/1MeT-gLM2b6i-uYUgGGhShyf3y7wurhpE/view), tr. 41–44, 49, 59 | Lọc thông thấp và thông cao trong miền tần số | Là hướng đối chiếu nếu cần nghiên cứu nhiễu tuần hoàn. Bản hiện tại lọc trong miền không gian. Chưa đo hiệu quả lọc Fourier. |
| [Chương 4](https://drive.google.com/file/d/1Rt_LIyk32vXRko9dujTmcCWTQf8pEl_S/view), tr. 24, 31–35 | Mở, đóng, liên thông và lấp vùng | Phép mở theo bốn hướng bảo vệ nét. Phép đóng nối các đứt đoạn nhỏ trước khi đổ nước. Thử vùng áo trắng và khe chân. |
| [Chương 5](https://drive.google.com/file/d/1Lox7q6dVHN8o11sFSY1I_QAtqWyYrVtt/view), tr. 40–42, 54, 56–57 | Phân ngưỡng Otsu và phân vùng | Tìm nét tối, tách vùng thông ra biên. Khi chia ảnh con, so hợp các mặt nạ với ảnh gốc, cho phép chồng ở chỗ nối. |
| [Chương 6](https://drive.google.com/file/u/0/d/1k7mF2I9cOdOdeaacALSI3omq-cH8pMc4/view), tr. 4–5, 7–8 | Đặc trưng hình học, dịch, xoay và thay đổi tỷ lệ | Đo bề rộng từng hàng và tìm đoạn liên thông. So vị trí điểm neo trước và sau phép xoay 90°. Cách đo khớp ở đây dựa trên tọa độ và mặt nạ. |
| [Chương 7](https://drive.google.com/file/u/0/d/1TE82YQ-AviOWJkvMRZRHM9uihjnehZBl/view), tr. 4, 9, 70–74 | Lớp mẫu, SVM, CNN và đặc trưng học được | Cơ sở để hiểu mô hình huấn luyện sẵn. Đồ án dùng suy luận và hậu xử lý điểm mốc. Nhóm không huấn luyện CNN hay SVM từ đầu. |

<a id="phan-3"></a>

# PHẦN 3. PHÂN TÍCH, THIẾT KẾ GIẢI PHÁP

## 3.1. Sơ đồ khối / ý tưởng thuật toán

SketchMotion tách dữ liệu mô tả **hình dáng nhân vật** khỏi dữ liệu mô tả **tư thế tại từng thời điểm**. Hình dáng do người dùng cung cấp và hiệu chỉnh. Tư thế thay đổi theo webcam hoặc động tác có sẵn. Hai nhánh gặp nhau khi hệ thống áp chuyển động lên xương của nhân vật.

<a id="hinh-31"></a>

```text
      NHÁNH NHÂN VẬT                         NHÁNH CHUYỂN ĐỘNG

     Vẽ hoặc tải ảnh                         Khung hình webcam
             │                                        │
             ▼                                        ▼
  Tiền xử lý và tách nền                     Nhận diện tư thế
             │                                        │
             ▼                                        ▼
   Hiệu chỉnh mặt nạ                      Kiểm tra và làm mượt
             │                              các điểm mốc người
             ▼                                        │
  Gợi ý và chỉnh khớp                                 │
     và dựng xương 2D                                  │
             │                         Mẫu, chuột ──► ◇ Chọn nguồn
             │                                        │
             └──────────────────┐   ┌─────────────────┘
                                ▼   ▼
                         Ánh xạ chuyển động
                         và tính khớp bằng FK
                                  │
                                  ▼
                     Biến dạng và ghép ảnh con
                                  │
                                  ▼
                   Tương tác trò chơi và hiển thị
```

**Hình 3.1. Hai nhánh xử lý của SketchMotion**

Nhánh nhân vật chạy khi người dùng tạo hoặc chỉnh sửa hình vẽ. Sau khi xác nhận, mỗi bộ phận có ảnh con RGBA, khớp neo và thông tin hình học ở tư thế ban đầu. Nếu người dùng chỉ thay đổi động tác, hệ thống có thể dùng lại toàn bộ dữ liệu này.

Nhánh chuyển động cập nhật theo thời gian. Webcam và tệp video cung cấp điểm mốc người, động tác có sẵn cung cấp góc trực tiếp, còn chuột cung cấp đích của cổ tay. Bốn nguồn dùng cùng cấu trúc xương để dựng ảnh nhân vật.

Việc phân nhánh cũng giúp tìm nguyên nhân sai lệch. Nếu cẳng tay rời khỏi khuỷu ở cùng một tư thế khi dùng cả hai nguồn, cần kiểm tra vùng cắt, điểm neo và phép biến đổi. Nếu chỉ đầu vào webcam gây rung khi người dùng đứng yên, cần đối chiếu chuỗi tọa độ trước và sau khi làm mượt.

<a id="muc-32"></a>

## 3.2. Chi tiết các thuật toán chính

Các bước dưới đây mô tả luồng dữ liệu và quan hệ hình học. Các tham số dùng trong thực nghiệm được ghi riêng để nhóm đối chiếu trước khi chọn cấu hình mặc định.

### 3.2.1. Từ ảnh đầu vào đến nhân vật RGBA

**Đầu vào** là ảnh vẽ trên ứng dụng hoặc ảnh tải lên. **Đầu ra** là ảnh nhân vật có nền trong suốt và mặt nạ đã được người dùng kiểm tra.

1. Đọc ảnh xám, BGR hoặc BGRA bằng OpenCV. Đổi ảnh xám sang ba kênh và quy đổi ảnh 16 bit về 8 bit mỗi kênh. Lưu riêng ảnh nguồn. Ảnh vẽ trực tiếp có kích thước 400 × 500 px.
2. Dùng hệ số nhỏ hơn giữa 400/W và 500/H. Khi thu nhỏ, lấy trung bình theo diện tích. Khi phóng to, nội suy song tuyến tính. Với ảnh trong suốt, nhân màu với alpha trước nội suy rồi chia lại ở điểm có alpha dương để màu ẩn không lem ra biên. Ghi hệ số, độ dời và vùng nội dung, loại lề khỏi vùng xử lý.
3. Với PNG đã có độ trong suốt, đặt mặt nạ bằng 255 tại nơi alpha dương. Với ảnh giấy có bóng, chia từng kênh màu cho nền ước lượng bằng Gaussian (σ = 25 px), nhân 255 rồi lọc trung vị 3 × 3. Tìm điểm bị lọc làm sáng hơn 45 mức xám. Phép mở với đoạn dài 3 px theo phương ngang, dọc và hai đường chéo phát hiện chuỗi điểm cần phục hồi trước khi phân ngưỡng. Các giá trị này dùng thử trên ảnh mẫu.
4. Khi không có alpha hữu ích, lấy trung vị từng kênh BGR của bốn mép ảnh để ước lượng màu nền. Ở mỗi pixel, lấy hiệu tuyệt đối lớn nhất giữa ba kênh và màu nền. Ngưỡng thay đổi theo độ phân tán màu ở biên. Nếu màu mép quá khác nhau, chuyển về Otsu trên ảnh xám và đóng khe bằng nhân 5 × 5. [Bảng tham số và kết quả](../experiments/2026-12-22/mask_and_depth/ket_qua.md) nêu rõ mỗi nhánh.
5. Trên nền màu đều, giữ các điểm đủ khác nền. Với giấy sáng hoặc nhánh Otsu, tìm đoạn nét mảnh theo chiều ngang và dọc rồi nối khe ngắn. Đổ nước liên thông 4 từ viền phụ rộng 1 px và giữ phần không thông ra biên, kể cả áo trắng. Viền phụ tránh chọn nhầm nét vẽ ở góc làm điểm gieo.
6. Nếu ảnh không có nền trong suốt và màu dọc mép biến thiên mạnh, kiểm tra thêm tỷ lệ diện tích đã giữ, độ sáng và độ chênh giữa kênh màu. Khi có dấu hiệu phông phức tạp, chuyển sang [tách chủ thể bằng U²-NetP](../experiments/2026-12-22/subject_mask/ket_qua.md). Người dùng có thể nhấn `T` để thử trực tiếp hoặc `N` để về mặt nạ theo nét vẽ hay alpha.
7. Đổi tọa độ con trỏ về ảnh làm việc. Người dùng có thể sửa bằng cọ hoặc chọn một vùng liên thông theo màu. Công cụ giới hạn trong vùng nội dung và tôn trọng alpha nguồn. Lấy màu từ ảnh trước lọc, nhân alpha gốc với mặt nạ đã sửa rồi chia 255. Tạo ảnh RGBA để bàn giao và đổi sang BGRA khi đưa vào OpenCV. Mỗi lần sửa phải cập nhật lại ảnh con.

Tệp `character_transform.json` ghi tỷ lệ, độ dời và kích thước các khung. Cách bàn giao được mô tả trong [README](../../README.md#ban-giao).

### 3.2.2. Phân vùng bộ phận, xác định khớp và dựng cây xương

Hệ thống ưu tiên RTMPose-M cho ảnh ngoài. Khi kết quả thiếu tin cậy, hệ thống dựa vào hình học của mặt nạ để gợi ý vị trí đầu, thân và các chi. Người dùng kéo các điểm khớp về vị trí phù hợp với nét vẽ. Ranh giới hai đoạn của cùng một chi cần được xem lại sau khi chỉnh khuỷu tay hoặc đầu gối. Mục đích là để phần ảnh chuyển động theo một xương khớp với phần cơ thể mà xương đó đại diện.

<a id="bang-31"></a>

**Bảng 3.1. Ảnh con và các khớp tham chiếu**

| **Bộ phận** | **Số ảnh con** | **Điểm neo** | **Điểm tham chiếu ở đầu kia** |
|----|---:|----|----|
| Thân | 1 | Gốc hông | Vùng cổ |
| Đầu | 1 | Cổ | Điểm đại diện cho đầu |
| Cánh tay trên | 2 | Vai cùng bên | Khuỷu tay cùng bên |
| Cẳng tay | 2 | Khuỷu tay cùng bên | Cổ tay cùng bên |
| Đùi | 2 | Hông cùng bên | Đầu gối cùng bên |
| Cẳng chân | 2 | Đầu gối cùng bên | Cổ chân cùng bên |
| **Tổng cộng** | **10** |  |  |

Bên trái và bên phải được xác định theo cơ thể nhân vật. Gốc hông đại diện cho vị trí chung của cơ thể. Hai điểm hông trái và phải cho phép đặt hai chân ở các vị trí khác nhau so với gốc. Tương tự, hai vai có vị trí riêng trên thân. Sơ đồ dưới đây thể hiện quan hệ phụ thuộc khi cập nhật các khớp.

<a id="hinh-32"></a>

```text
Gốc hông
├── Thân
│   ├── Cổ → Đầu
│   ├── Vai trái  → Khuỷu tay trái  → Cổ tay trái
│   └── Vai phải  → Khuỷu tay phải  → Cổ tay phải
├── Hông trái     → Đầu gối trái    → Cổ chân trái
└── Hông phải     → Đầu gối phải    → Cổ chân phải
```

**Hình 3.2. Quan hệ giữa các khớp trên cây xương 2D**

Gọi $`A_{i}^{0}`$ và $`B_{i}^{0}`$ là hai đầu đoạn xương thứ $`i`$ trong ảnh nhân vật ban đầu. Nếu góc trên trái của ảnh con là $`O_{i}`$ trong cùng hệ tọa độ, chiều dài xương $`L_{i}`$ và điểm neo cục bộ $`a_{i}`$ được tính bằng

```math
L_{i} = \sqrt{(B_{ix}^{0} - A_{ix}^{0})^{2} + (B_{iy}^{0} - A_{iy}^{0})^{2}},\quad\quad a_{i} = A_{i}^{0} - O_{i}.
```

Ví dụ, khuỷu tay nằm ở $`(160,100)`$ và ảnh con cẳng tay bắt đầu tại $`(150,90)`$. Điểm neo trong ảnh con là $`(10,10)`$. Dùng trực tiếp $`(160,100)`$ làm tâm xoay cục bộ sẽ đặt tâm sai vị trí. Nếu hai đầu xương trùng nhau, hướng của xương không xác định và cần hiệu chỉnh khớp trước khi tiếp tục.

**Chia vùng trước khi xoay.** Với ảnh nhập từ ngoài, [bộ cắt](../../src/rigging/body_parts.py) chiếu từng điểm ảnh có alpha dương lên các đoạn xương tay và chân, giới hạn hình chiếu trong đoạn. Khoảng cách tới xương chỉ là một thông tin. [Bộ tạo mặt nạ](../../src/rigging/part_masks.py) đo bề ngang phần liên thông của thân ở bảy lát cắt giữa vai và hông. Từ cổ, vai và hông, chương trình tìm ranh giới màu liên tục để tránh lấy má, thân áo và gấu áo vào tay chân.

Trong dải tìm kiếm, chi phí tại một cột bằng khoảng cách tới đường dự kiến chia cho bán kính dải, trừ 1,4 lần điểm biên. Điểm biên dựa vào độ chênh màu và nét mực nằm giữa hai vùng. Với gấu áo, hai bên nét cùng màu được giảm ưu tiên để hạn chế chọn sọc trang trí. Từ mỗi hàng, đường cắt đi thẳng hoặc chéo một điểm sang hàng sau. Bước chéo có phạt 0,15. Quy hoạch động lưu hướng tốt nhất rồi truy ngược từ điểm có tổng chi phí thấp nhất. Với đường ngang, đổi vai trò hàng và cột.

**Tâm gập và bàn tay buông.** Sau khi [RTMPose-M](../../src/rigging/image_pose.py) nhận ra một chi gần thẳng, chương trình đo bề rộng qua năm lát cắt vuông góc với chi. Trung vị độ lệch giữa tâm các lát và trục xương cho biết nên dịch khuỷu hoặc gối bao nhiêu pixel. Nếu ba mốc của chi có điểm bị gắn cờ, nếu mép khuất hoặc các phép đo chênh nhau nhiều, giữ nguyên gợi ý. Bước này chạy trước khi người dùng chỉnh khớp.

Khi bàn tay buông thấp dưới hông, phân vùng theo khoảng cách có thể gán đầu ngón cho đùi. Chương trình thử bỏ dần các hàng trên vai để tìm vùng liên thông chứa cổ tay và tách khỏi thân. Khi tìm được, toàn bộ vùng này theo tay. Mép trong ở hàng đầu tiên nối với đường cắt tay áo. Nếu tay chạm hông, chương trình vẫn dựa vào ranh giới màu và khoảng cách tới xương.

**Ghép khớp.** Mỗi điểm có một lớp chính. Ở khuỷu và gối, phần chồng của hai đoạn cùng chi chỉ lấy điểm đục. Bán kính đĩa bị giới hạn bởi độ dày xương, 40% chiều dài đoạn ngắn hơn và khoảng cách tới nền cộng 0,5 px. Độ đục giảm tuyến tính ở 2 px phía trong mép đĩa. Lớp thân giữ thêm một phần cổ dưới cằm, đệm vai bằng màu áo và giữ phần cạp quần theo cung elip. Khi đổi mặt nạ hoặc khớp, các lớp được tạo lại từ ảnh ban đầu. Riêng mẫu Mochi chưa sửa mặt nạ dùng mười lớp vẽ sẵn.

### 3.2.3. Thu nhận và kiểm tra chuỗi điểm mốc

**Video của người dùng.** [VideoSource](../../src/motion/video.py) đọc tệp bằng OpenCV và chạy MediaPipe Pose Landmarker Lite trên máy. Với clip có N khung hình, tốc độ f khung/giây, một lượt phát ở tốc độ F của sân khấu có khoảng `round(N × F / f)` khung. Ở bước k, lấy khung nguồn `floor(k × f / F)`. Nếu khung đã có kết quả, dùng lại ảnh và tư thế để tránh lọc lặp. Một luồng chuẩn bị trước khung kế tiếp. Mốc thời gian của mô hình lấy từ clip, tăng qua các lần phát lại.

Ảnh video giữ đúng chiều gốc. Để người nhìn chính diện giơ tay phải thì nhân vật giơ tay ở bên trái màn hình, chương trình đổi nhãn hai phía sau khi nhận diện. [TrackedPose](../../src/motion/pose_mapping.py) tách mốc hiển thị khỏi mốc điều khiển đã làm mượt. Ngoài dịch hông theo chiều ngang, video còn dùng chênh lệch tung độ trung bình hai hông so với lần nhìn rõ đầu tiên để thể hiện bật nhảy. Độ dịch được giới hạn theo kích thước sân khấu. [Từng hàm và dữ liệu trung gian](huong_dan_ma_nguon.md#khung-hinh) mô tả bước dựng hình tiếp theo.

Một luồng đọc webcam và ghi đè ô ảnh chờ, một luồng chạy MediaPipe trên ảnh mới nhất. Vòng hiển thị lấy cùng lúc ảnh lật gương và mốc tương ứng. Giữa hai kết quả, chương trình giữ tư thế gần nhất và tránh lọc lặp. Mẫu quá 200 ms tính từ lúc đọc ảnh hoặc mất hình sẽ ngừng cung cấp tay, hông hợp lệ cho trò chơi. Hai vai, khuỷu tay, cổ tay, hông, đầu gối và cổ chân tạo thành 12 mốc điều khiển. Mũi, ngón trỏ và mũi chân bổ sung cho khung xem trước.

Nếu tọa độ $`(u,v)`$ được chuẩn hóa riêng theo chiều rộng $`W_{c}`$ và chiều cao $`H_{c}`$ của ảnh webcam, vectơ giữa hai điểm $`A`$ và $`B`$ trong cùng đơn vị điểm ảnh là

```math
\mathbf{v}_{AB} = \left( W_{c}(u_{B} - u_{A}),\mspace{6mu} H_{c}(v_{B} - v_{A}) \right).
```

Xét khung hình $`640 \times 480`$ và hai điểm có độ chênh tọa độ chuẩn hóa đều bằng $`0,1`$. Vectơ sau quy đổi là $`(64,48)`$, tạo góc xấp xỉ $`36,87^{\circ}`$ so với chiều dương trục $`x`$. Tính trực tiếp trên hai độ chênh chuẩn hóa sẽ cho $`45^{\circ}`$. Sai khác này xuất phát từ tỷ lệ khung hình và có thể làm hướng cẳng tay bị lệch.

Khi cổ tay bị che, có thể vẫn quan sát được vai và khuỷu tay. Khi đó đoạn vai – khuỷu còn đủ dữ liệu, còn đoạn khuỷu – cổ tay thiếu một đầu mút. Cần phân biệt trạng thái thiếu dữ liệu với tọa độ $`(0,0)`$ hợp lệ ở góc ảnh để tránh tạo chuyển động giả về góc màn hình.

**Bộ lọc theo thời gian.** Với mốc có tọa độ đo `pₜ`, giá trị làm mượt là `qₜ = αpₜ + (1 − α)qₜ₋₁`. Lần nhận hợp lệ đầu tiên dùng `q₀ = p₀`. Bảng 4.5 đo hệ số cố định. Bản webcam hiện tại lấy khoảng cách Euclid từ điểm đo đến điểm đã lọc trước đó trong hệ tọa độ chuẩn hóa. Khi khoảng cách không quá 0,02, dùng α = 0,5. Từ 0,02 đến 0,08, tăng tuyến tính lên 0,9 rồi giữ ở 0,9 để bám sát cử động nhanh. Mất mốc sẽ xóa trạng thái bộ lọc của mốc đó. Ảnh xem trước vẫn dùng điểm đo chưa làm mượt.

### 3.2.4. Ánh xạ góc và tính vị trí khớp bằng động học thuận

Với vectơ hợp lệ $`\mathbf{v}_{AB} = (\Delta x,\Delta y)`$ có độ dài khác 0, hướng của đoạn xương người điều khiển trong mặt phẳng ảnh là

```math
\beta_{AB} = atan2(\Delta y,\Delta x).
```

Hàm $`atan2`$ sử dụng dấu của cả hai thành phần để xác định góc phần tư. Theo quy ước trục $`y`$ hướng xuống, chiều góc dương trên màn hình là chiều kim đồng hồ. Khi so sánh hai hướng, cần xét tính tuần hoàn của góc. Chẳng hạn, từ $`179^{\circ}`$ sang $`- 179^{\circ}`$ chỉ cách nhau $`2^{\circ}`$ theo cung ngắn.

Đối với khuỷu tay, hướng của cẳng tay cần được xét trong quan hệ với hướng của cánh tay trên. Nếu người dùng nâng cả cánh tay trong khi giữ thẳng khuỷu, hai đoạn cùng xoay nhưng độ gập tại khuỷu gần như không đổi. Hệ thống ánh xạ chuyển động đó sang khớp tương ứng của nhân vật, có xét tư thế ban đầu và giới hạn góc cho phép.

Gọi $`\varphi_{i}`$ là góc tương đối của xương con sau ánh xạ và $`\theta_{i}`$ là góc tuyệt đối của xương đó trên màn hình. Với đoạn xương có cha, các đại lượng cần thỏa mãn

```math
\varphi_{i,\min} \leq \varphi_{i} \leq \varphi_{i,\max},\quad\quad\theta_{i} = \theta_{cha(i)} + \varphi_{i}.
```

Từ vị trí gốc hông, hệ thống cập nhật thân và các điểm neo của hai vai, hai hông, sau đó lần lượt tính đến các khớp xa hơn. Khi chiều dài xương được giữ nguyên, động học thuận [\[7\]](#tl-7) cho phép xác định điểm cuối $`B_{i}`$ từ điểm đầu $`A_{i}`$ theo công thức

```math
B_{i} = A_{i} + L_{i}\begin{bmatrix}
\cos\theta_{i} \\
\sin\theta_{i}
\end{bmatrix}.
```

Điểm cuối của cánh tay trên trở thành điểm đầu của cẳng tay. Nhờ dùng chung vị trí khuỷu, hai đoạn xương luôn nối nhau về mặt hình học. Để nhân vật có thể dịch chuyển sang hai bên, khâu ánh xạ còn phải cập nhật vị trí gốc trên màn hình theo chuyển động của người dùng. Nếu chỉ cập nhật góc, nhân vật có thể nghiêng thân nhưng vẫn đứng nguyên tại một vị trí.

**Ví dụ tính vị trí cổ tay.** Giả sử sau khi cập nhật thân, vai ở $`S = (100,100)`$, cánh tay trên dài 60 điểm ảnh và nằm ngang sang phải. Khi đó khuỷu tay là $`E = (160,100)`$. Cẳng tay dài 40 điểm ảnh, lúc đầu cùng hướng với cánh tay trên nên cổ tay ở $`W_{0} = (200,100)`$. Khi gập cẳng tay hướng lên trên với góc tuyệt đối $`- 90^{\circ}`$, ta được

```math
W_{1} = (160,100) + 40(0, - 1) = (160,60).
```

<a id="hinh-33"></a>

```text
                              W₁ (160,60)
                              ●
                              │
                              │ 40
                              │
 S (100,100)                  │                W₀ (200,100)
 ●────────────────────────────● · · · · · · · · · ●
              60              E (160,100)
```

**Hình 3.3. Vị trí cổ tay trước và sau khi gập khuỷu tay**

Đoạn chấm biểu diễn vị trí cẳng tay ban đầu. Sau khi gập, khoảng cách từ khuỷu đến cổ tay vẫn là 40 điểm ảnh. Tọa độ $`W_{1}`$ là một mốc để đối chiếu với vị trí tay trên ảnh đã ghép và trong trò chơi.

**Giới hạn và vị trí hông trên sân khấu.** Chênh lệch góc được chuẩn hóa vào khoảng (−180°, 180°]. Góc cẳng tay so với cánh tay trên được giới hạn trong ±150°. Hướng thân so với phương thẳng đứng lên trên được giới hạn trong ±25°. Trung điểm hai hông hợp lệ đầu tiên có hoành độ chuẩn hóa `u₀`. Tại bước t, vị trí đích trên cảnh rộng W là `xₜ = x_gốc + 1,5 × W × (uₜ − u₀)`. Dịch sang bên 0,1 bề rộng khung webcam tương ứng 120 px trên cảnh rộng 800 px khi chưa chạm giới hạn.

Khi dùng chuột hoặc webcam, khoảng cách tối thiểu từ hông tới từng cạnh sân khấu bằng số lớn hơn giữa 60 px và khoảng cách từ hông tới mép mặt nạ gốc cùng bên cộng 6 px. Nếu hai giới hạn giao nhau theo thứ tự ngược, đặt hông ở giữa. Theo chiều dọc, xét cổ chân thấp hơn cộng 20 px và đáy mặt nạ cộng 24 px, lấy vị trí thấp hơn để đặt gốc hông. Khoảng đệm giúp mũi giày còn nằm trong cảnh khi xoay cẳng chân.

**Động học nghịch cho chuột.** Cho vai S, mục tiêu T và hai chiều dài L₁, L₂. Khoảng cách d từ vai đến đích được giới hạn giữa |L₁ − L₂| và L₁ + L₂ với khoảng đệm 10⁻⁶ để tránh suy biến. Góc lệch của cánh tay trên so với hướng từ vai tới đích được tìm bằng định lý cos.

```math
a=\arccos\left(\frac{L_1^2+d^2-L_2^2}{2L_1d}\right).
```

[Hàm giải hai đoạn](../../src/motion/kinematics.py) chọn dấu của a theo bên ảnh để khuỷu gập xuống khi tay dang ngang. Tính vị trí khuỷu bằng động học thuận, sau đó lấy góc từ khuỷu tới đích đã giới hạn. Ví dụ L₁ = 60, L₂ = 40 và đích cách vai 150 px theo phương ngang. Cổ tay chỉ có thể ở gần mức 100 px tính từ vai. Mô hình vẫn bảo toàn chiều dài xương.

### 3.2.5. Biến dạng ảnh con quanh điểm neo và tổng hợp khung hình

Gọi $`\theta_{i}^{0}`$ là hướng ban đầu của xương trên hình vẽ, $`\theta_{i}`$ là hướng đích và $`\delta_{i} = \theta_{i} - \theta_{i}^{0}`$ là góc cần xoay ảnh con. Dùng độ chênh hướng giúp tránh xoay thêm một lần phần góc đã có sẵn trong hình vẽ. Ma trận xoay trong hệ tọa độ đã quy ước là

```math
R(\delta_{i}) = \begin{bmatrix}
\cos\delta_{i} & - \sin\delta_{i} \\
\sin\delta_{i} & \cos\delta_{i}
\end{bmatrix}.
```

Với $`p`$ là điểm trong ảnh con, $`a_{i}`$ là điểm neo cục bộ, $`A_{i}`$ là khớp đích trên màn hình và $`S_{i}`$ là ma trận tỷ lệ, phép biến đổi có dạng

```math
p' = A_{i} + R(\delta_{i})S_{i}(p - a_{i}).
```

Trước hết, hệ thống đưa điểm neo về gốc cục bộ. Sau khi co giãn nhẹ nếu cần và xoay ảnh, hệ thống đưa điểm neo đến khớp đích. Khi giữ nguyên kích thước, $`S_{i}`$ là ma trận đơn vị. Nếu có co giãn dọc xương, cần kiểm tra đầu mút ảnh con vẫn khớp với vị trí mà FK tính được.

Thay $`p = a_{i}`$ vào công thức luôn thu được $`p' = A_{i}`$. Đây là điều kiện kiểm tra tâm xoay. Trong ví dụ ở Hình 3.3, điểm neo cục bộ là $`(10,10)`$, cổ tay cục bộ ở $`(50,10)`$. Sau khi trừ điểm neo, vectơ còn lại là $`(40,0)`$. Xoay $`- 90^{\circ}`$ được $`(0, - 40)`$. Cộng vị trí khuỷu tay $`(160,100)`$ cho kết quả $`(160,60)`$, trùng với kết quả động học thuận.

Khi tạo một ảnh con, lớp `Part` giữ cả BGRA gốc và bản màu đã nhân alpha 8 bit. Mỗi khung hình, OpenCV nội suy bản đã nhân alpha trong hộp bao sau khi xoay. Trong vùng này, màu kết quả bằng màu đã nhân alpha cộng màu nền nhân phần trong suốt còn lại. Alpha toàn thân được tổng hợp theo cùng thứ tự. Trò chơi nhận alpha cẳng tay từ cùng phép xoay. Lấy mẫu từ tư thế gốc giúp tránh tích lũy sai số khi cánh tay liên tục xoay đi rồi xoay về.

**Góc nhìn 2.5D tùy chọn.** Từ một ảnh chính diện, chương trình gán độ sâu giả định cho 15 khớp theo chiều dài xương. Gốc tọa độ đặt ở hông, trục Z dương hướng về người xem. Mặt phẳng gắn xương có độ sâu thay đổi tuyến tính dọc xương. Bề mặt nổi và cạnh bên được tạo từ đường bao từng ảnh con. Hai ảnh con chung một khớp dùng cùng tọa độ không gian tại điểm neo.

Với góc xoay θ, đặt `c = cos(θ)`, `s = sin(θ)` và `w = 1 + (sX − cZ)/f`. Tọa độ chiếu tương đối là `u = (cX + sZ)/w`, `v = Y/w`. Tiêu cự mô phỏng `f` bằng 1.200 px trên sân khấu 800 × 600. Cộng lại tọa độ hông để đưa điểm về màn hình. Mỗi mặt phẳng có một ma trận phối cảnh 3 × 3. Chương trình nhân ma trận này với phép affine của bộ phận rồi chiếu phần mặt trước đã đánh sáng và nhân alpha bằng `warpPerspective`.

**Tạo độ nổi từ ảnh.** [Mô-đun dựng bề mặt](../../src/rendering/relief.py) đo khoảng cách từ mỗi điểm trong mặt nạ đến nền. Từ trường khoảng cách, chương trình tạo bề mặt cong, lọc Gaussian và lấy đạo hàm Sobel để ước lượng pháp tuyến. Tích vô hướng giữa pháp tuyến và hướng sáng quyết định độ sáng cục bộ. Họa tiết dịch theo độ cao bằng `remap`. Khi xoay góc θ, cạnh bên trải theo phương ngang một đoạn xấp xỉ độ dày nhân với |sin θ|. Màu cạnh lấy từ vùng bên trong hình và các điểm lân cận. Bóng đầu và tay chỉ làm tối các phần nhân vật nằm phía sau.

Trong mỗi nhóm tay hoặc chân, lớp xa được vẽ trước. Phông nền dịch theo góc nhìn. Bóng chân chỉ tác động đến ảnh nền. Khi dùng chuột, chương trình chiếu ngược điểm đích về mặt phẳng cổ tay trước khi giải động học nghịch. Hai trò chơi nhận khớp và alpha đã chiếu. Tọa độ trước chiếu được giữ riêng để nội suy khi đổi động tác. Góc thủ công giới hạn ±42° vì một ảnh vẽ thiếu dữ liệu phía sau nhân vật.

### 3.2.6. Liên kết chuyển động với hai trò chơi

**Đập chuột.** [Bộ ghép](../../src/rendering/compositor.py) giữ vùng alpha của từng cẳng tay sau biến đổi cùng vị trí góc trên trái. [Trò chơi](../../src/games/whack_a_mole.py) chiếu từng điểm lên hướng cẳng tay. Vùng bàn tay được ước lượng từ 15% cuối đoạn khuỷu → cổ tay đến hết ngón tay. Phép thử chỉ tính pixel có alpha lớn hơn 10/255 nằm trong mục tiêu bán kính 30 px, thuộc tay có dữ liệu hợp lệ. Đây là ngưỡng dùng thử trên nhân vật mẫu. Mỗi khung được chấm tối đa một lần. Nếu hình vẽ có bàn tay nhô ra khỏi cổ tay, chỉ dùng điểm cổ tay có thể bỏ sót trường hợp đầu ngón tay đã chạm mục tiêu. Vị trí sử dụng để xét chạm và hình ảnh người chơi nhìn thấy phải thuộc cùng một khung hình. Trò chơi cần phân biệt lần chạm mới với việc tay tiếp tục nằm trên cùng mục tiêu.

Một lượt kéo dài 1.350 bước, tương ứng 45 giây ở 30 bước/giây. Mục tiêu thường tồn tại tối đa 75 bước, giảm 5 bước sau mỗi 5 lần trúng. Cứ 5 mục tiêu thì có 1 mục tiêu vàng với thời hạn ngắn hơn 12 bước. Thời hạn tối thiểu là 30 bước. Điểm mỗi lần chạm bằng giá trị mục tiêu (1 hoặc 3) nhân với hệ số chuỗi (1, 2 từ lần thứ 3, 3 từ lần thứ 6). Hết hạn sẽ đứt chuỗi. Nếu webcam mất cả hai tay hợp lệ thì đồng hồ và mục tiêu cùng dừng.

**Vượt chướng ngại vật.** Hộp bao nhân vật giúp loại nhanh trường hợp không giao. Trò chơi kiểm tra vùng alpha sau biến đổi lớn hơn 10/255 trong ô 60 × 60 px. Khi thùng chưa chạm và cạnh trên đã qua đáy nhân vật, người chơi nhận một điểm. Mỗi năm điểm tăng một cấp, tối đa cấp 5. Tốc độ tăng từ 5 lên 9 px mỗi bước, khoảng cách giữa các lượt thả giảm từ 50 xuống 34 bước. Từ lần thả thứ hai, làn rơi được báo trước 21 bước.

Người chơi có 3 mạng và cần né 25 thùng. Mỗi lần thả thứ năm là một khiên thay cho thùng. Khiên chặn một lần va chạm, không cộng dồn. Sau va chạm, nhân vật có 27 bước bảo vệ. Bỏ qua khiên không cộng điểm né. Thiếu một hông khi dùng webcam sẽ dừng cả vật và bộ đếm. Các ngưỡng này đã được kiểm tra tự động và còn cần thử với người chơi thật.

**Mã giả mô tả luồng xử lý chung**

```text
Chuẩn bị nhân vật
    Nhận hình vẽ và chuẩn hóa ảnh
    Tách nền, hiển thị mặt nạ và nhận hiệu chỉnh
    Gợi ý khớp từ ảnh và mặt nạ, nhận hiệu chỉnh trước khi cắt lớp
    Cắt ảnh RGBA thành các lớp BGRA cho OpenCV, lưu điểm neo và quan hệ xương

Trong mỗi lần cập nhật
    Tiếp nhận sự kiện của ứng dụng
    Nếu dùng webcam
        Đọc khung hình và nhận diện tư thế của một người
        Kiểm tra độ tin cậy, làm mượt các điểm mốc hợp lệ
    Nếu dùng động tác có sẵn
        Đọc tư thế ứng với thời điểm hiện tại
    Nếu dùng chuột, chọn bên tay và giải động học nghịch hai đoạn
    Xác định các đoạn xương có đủ dữ liệu để ánh xạ
    Cập nhật gốc hông, ánh xạ và giới hạn góc từng xương
    Tính vị trí khớp theo thứ tự từ gốc đến các nhánh
    Biến đổi ảnh con gốc theo vị trí khớp và hướng xương mới
    Xử lý biên khớp, ghép các lớp nhân vật lên nền ảo
    Khi đập chuột, chỉ xét tay đủ dữ liệu vai, khuỷu và cổ tay
    Khi né vật cản, giữ lượt nếu webcam thiếu một trong hai hông
    Cập nhật mục tiêu, điểm và trạng thái hợp lệ
    Hiển thị khung hình cùng trạng thái tương ứng
```

## 3.3. Thiết kế giải pháp

Thiết kế gồm sáu khâu. Hai khâu đầu chuẩn bị nhân vật, khâu thứ ba cung cấp chuyển động từ webcam, ba khâu còn lại cập nhật và hiển thị nhân vật. Dữ liệu dùng chung giữa các khâu được mô tả trong Bảng 3.2.

<a id="bang-32"></a>

**Bảng 3.2. Dữ liệu trao đổi giữa sáu khâu xử lý**

| **Khâu** | **Đầu vào** | **Đầu ra cần bàn giao** |
|----|----|----|
| 1\. Nhập liệu và tiền xử lý | Ảnh vẽ trực tiếp hoặc ảnh tải lên, thao tác tô và xóa | Ảnh RGBA nền trong suốt, mặt nạ đã sửa và thông tin đổi tọa độ. |
| 2\. Phân vùng và dựng xương | Ảnh RGBA, mặt nạ, các khớp đã hiệu chỉnh | Cây xương gốc hông cùng ảnh con RGBA, điểm neo, hướng ban đầu và chiều dài từng xương. |
| 3\. Thu nhận và theo dõi | Khung hình webcam theo thời gian | Các mốc chuẩn hóa của một người, độ tin cậy, trạng thái hợp lệ và thời điểm đo. |
| 4\. Ánh xạ chuyển động | Cây xương và tư thế từ webcam hoặc động tác có sẵn | Vị trí gốc, góc đã giới hạn và tọa độ khớp của nhân vật tại thời điểm hiện tại. |
| 5\. Biến dạng và tổng hợp | Ảnh con gốc, tư thế đích, thứ tự lớp và nền ảo | Khung hình đã ghép và thông tin vị trí của các bộ phận sau biến đổi. |
| 6\. Trò chơi và hiển thị | Khung hình, vị trí tương tác, mục tiêu hoặc vật cản, trạng thái trò chơi | Hình ảnh hiển thị, sự kiện tương tác, điểm số và trạng thái được cập nhật. |

<a id="du-lieu"></a>

**Quy ước bàn giao ở Bảng 3.2.** Kích thước thiết kế ghi rộng × cao. Trong NumPy thứ tự là hàng, cột, kênh. Vị trí hình học dùng (x, y), truy cập pixel dùng `ảnh[y, x]`. Cùng một điểm có thể xuất hiện ở nhiều hệ tọa độ khác nhau.

| Bên tạo → bên sử dụng | Giá trị thực tế trong chương trình | Điều kiện cần giữ |
| --- | --- | --- |
| Nguyễn Quang Vinh → Ung Văn Trí | `PreparedImage.rgba` có dạng (500, 400, 4) uint8. `mask` dạng (500, 400) có giá trị 0 hoặc 255. `bounds` lưu x, y, rộng, cao. | Màu đến từ bản trước lọc. Vùng ngoài nhân vật trong suốt. Lề không được tô và phần có alpha gốc bằng 0 vẫn trong suốt. |
| Ung Văn Trí → Nguyễn Minh Huân | `Skeleton.rest` chứa 15 khớp, mỗi điểm là cặp số thực theo pixel khung làm việc. `Part` lưu ảnh BGRA đã cắt, vị trí gốc và neo cục bộ. | Dùng 10 xương. Bên trong OpenCV thứ tự B, G, R, A. `origin + anchor` phải trả đúng vị trí khớp đầu ở tư thế gốc. |
| Nguyễn Minh Huân → khâu ánh xạ | `PoseDetector` nhận khung BGR, nội bộ dùng RGB. `t_ms` tăng theo mili giây. Mỗi mốc có (u, v) và độ tin cậy. | Cặp mốc và ảnh lật cùng lúc. Điểm mất được loại hoặc đặt `None`. Vị trí (0, 0) có thể hợp lệ. |
| Nguyễn Minh Huân → Ung Văn Trí | Góc tuyệt đối theo độ, gốc hông theo pixel sân khấu, tập tay hợp lệ, trạng thái hai hông. `warp_part_roi` trả lớp BGRA và độ dời (x₀, y₀) hoặc `None` nếu ngoài khung. | Góc giữ tạm không tạo lại dữ liệu bị mất. Ảnh và alpha của cùng bộ phận đi qua cùng ma trận affine. |
| Ung Văn Trí → Nguyễn Quang Vinh | Khung BGR (600, 800, 3), alpha toàn thân (600, 800), hộp bao `last_box`, vị trí khớp và vùng cẳng tay cần xét. | Lấy alpha trước khi ghép mục tiêu. Alpha rỗng cho hộp bao `None`. Không dùng màu của phông làm vùng va chạm. |
| Hai trò chơi → giao diện | `StageSession.step` trả khung BGR và chuỗi trạng thái, giữ số bước `frame_no` cùng điểm. | Dùng một lần gọi đồng bộ cho mỗi tư thế. `frame_no` là bước của lượt chơi, không phải dấu thời gian camera. |

Trong ảnh chính diện, hậu tố `_l` chỉ trái ảnh, tương ứng bên phải cơ thể nhân vật. `_r` có nghĩa ngược lại. Trình sửa đổi nhãn sang tên bên cơ thể. Video lật gương tạo phản hồi như khi soi gương. Tay phải người chơi hiện bên phải màn hình và điều khiển nhánh `_r`. Quy ước này cần được kiểm tra khi so ảnh ngoài với camera.

### 3.3.1. Nhập liệu và tiền xử lý

Người dùng có thể bắt đầu từ vùng vẽ hoặc mở một ảnh có sẵn. Với hình vẽ đã có nền trong suốt đúng yêu cầu, khâu nhập liệu cần bảo toàn vùng trong suốt đó. Với ảnh chụp, người dùng cần quan sát được cả ảnh gốc và kết quả tách nền để nhận ra bóng giấy còn sót hoặc phần nét vẽ bị mất.

Khi ảnh xem trước có tỷ lệ khác ảnh làm việc, vị trí con trỏ cần được quy đổi về tọa độ ảnh trước khi tô hoặc xóa. Với phép đổi ở mục 2.2.2, điểm trên màn hình $`(x',y')`$ tương ứng với $`((x' - d_{x})/s,(y' - d_{y})/s)`$ trên ảnh gốc. Điểm thuộc phần lề ngoài ảnh không được làm thay đổi mặt nạ.

### 3.3.2. Phân vùng bộ phận và dựng xương 2D

Trên ảnh đã tách nền, người dùng cần nhìn thấy đồng thời đường viền nhân vật và các khớp được gợi ý. Khi kéo khuỷu tay, hệ thống cần cập nhật cả chiều dài cánh tay trên, chiều dài cẳng tay và vị trí điểm neo trong ảnh con liên quan. Nếu chỉ di chuyển ký hiệu khớp trên màn hình, nhân vật sẽ tiếp tục xoay quanh vị trí cũ.

Trước khi chuyển sang hoạt họa, có thể ghép lại mười ảnh con ở tư thế ban đầu và đối chiếu với ảnh RGBA đã xác nhận. Vệt thiếu màu cho thấy vùng ảnh chưa được bao phủ. Họa tiết xuất hiện hai lần cho thấy cần kiểm tra vùng giao hoặc thứ tự lớp. Khi ghép đúng ở tư thế ban đầu nhưng hở lúc gập tay, cần xem lại vùng tiếp giáp quanh khớp.

### 3.3.3. Thu nhận và theo dõi chuyển động

Khâu thu nhận gắn từng tập điểm mốc với khung hình và thời điểm tương ứng. Điều này giúp tránh tính hướng cẳng tay từ khuỷu của khung hình hiện tại và cổ tay của một khung hình khác. Trạng thái không nhận diện được người cũng cần được phân biệt với trạng thái chỉ mất một vài điểm mốc.

Khi một điểm mốc không đủ tin cậy, khâu theo dõi chuyển thông tin này đến khâu ánh xạ. Nhờ đó, phần xử lý tương tác có thể nhận biết trường hợp dữ liệu tay bị thiếu và tránh ghi nhận một lần chạm do tọa độ sai.

### 3.3.4. Ánh xạ chuyển động

Khâu ánh xạ ghép từng đoạn của người với đoạn tương ứng trên hình vẽ theo tên bộ phận và bên trái, phải. Khi người điều khiển có cẳng tay dài hơn nhân vật, chuyển động tay vẫn được truyền qua hướng xương. Độ dài dùng để dựng lại tư thế lấy từ hình vẽ ở khâu 2. Gốc hông mang phần dịch chuyển chung của nhân vật, còn các góc khớp mô tả thay đổi tư thế.

Cần thống nhất quy ước trái, phải giữa ảnh webcam, ảnh xem trước và nhân vật. Có thể kiểm tra bằng cách chỉ giơ một tay, sau đó chỉ dịch người sang một bên. Hai thao tác này giúp phân biệt lỗi ghép nhầm xương với lỗi đổi chiều tọa độ màn hình.

### 3.3.5. Biến dạng và tổng hợp ảnh

Với mỗi bộ phận, khâu dựng ảnh nhận vị trí neo và hướng xương đích, thiết lập ma trận biến đổi rồi lấy mẫu từ ảnh con gốc. Các điểm nằm ngoài phần có hình của ảnh con cần trong suốt để hình chữ nhật bao quanh ảnh không che nền hoặc các bộ phận khác.

Khâu tổng hợp đặt từng ảnh con theo thứ tự lớp, làm mềm biên tại vùng nối và hòa trộn alpha. Khi cánh tay đi qua trước ngực, phần áo phía sau phải được che theo đúng vùng tay. Khi tay rời đi, họa tiết áo đã có trong ảnh thân phải hiện lại. Vị trí khớp và vùng ảnh sau biến đổi được chuyển cùng khung hình cho khâu tương tác.

### 3.3.6. Trò chơi và hiển thị

PyGame tiếp nhận sự kiện và hiển thị kết quả đã ghép. Trong chế độ xem thử, người dùng quan sát tư thế và đường nối giữa các bộ phận. Trong chế độ chơi, chương trình còn cập nhật mục tiêu hoặc vật cản, kiểm tra tương tác và hiển thị điểm số cùng trạng thái của lượt chơi.

Ở trò chơi đập chuột, dữ liệu cần đối chiếu là vị trí tay và mục tiêu đang xuất hiện. Ở trò chơi vượt chướng ngại vật, dữ liệu cần đối chiếu là vùng nhân vật và vị trí vật cản. Cả hai sử dụng tọa độ màn hình sau khi nhân vật đã được đặt lên nền ảo. Nhờ vậy, khi người dùng đổi hình vẽ, phần xử lý trò chơi vẫn có thể nhận dữ liệu từ cùng một khâu dựng ảnh.

### 3.3.7. Kiểm tra tính nhất quán của thiết kế

Bảng 3.3 nêu các tình huống dự kiến dùng để kiểm tra từng khâu khi triển khai. Các kết quả trong bảng là tiêu chí cần đạt, chưa phải số liệu thực nghiệm.

<a id="bang-33"></a>

**Bảng 3.3. Tình huống kiểm tra thiết kế**

| **Tình huống** | **Kết quả mong đợi** | **Khâu cần kiểm tra nếu sai** |
|----|----|----|
| Đặt hình vẽ có áo trắng trên nền ảo tối. | Phần áo còn nguyên, bên ngoài nhân vật và khe giữa hai chân hiện nền ảo. | Tách nền, mặt nạ và alpha. |
| Tô lại đầu ngón tay bị xóa khi ảnh xem trước đã thu nhỏ. | Phần được khôi phục trùng vị trí con trỏ và còn xuất hiện khi tay chuyển động. | Đổi tọa độ, cập nhật mặt nạ và ảnh con. |
| Ghép các bộ phận ở tư thế gốc. | Hình dáng, màu sắc và họa tiết khớp với ảnh đã tách nền. | Phân vùng, vị trí cắt và thứ tự lớp. |
| Gập khuỷu theo ví dụ ở Hình 3.3. | Khuỷu ở $`(160,100)`$, cổ tay đến $`(160,60)`$ và cẳng tay vẫn dài 40 điểm ảnh. | FK, góc xoay và điểm neo cục bộ. |
| Giữ yên người rồi che một cổ tay. | Tay không đột ngột nhảy về góc ảnh và không sinh lần chạm giả. | Độ tin cậy, dữ liệu thiếu và làm mượt. |
| Phát lại cùng một động tác sau khi chỉnh khuỷu. | Cẳng tay xoay quanh khớp mới và không để lộ nền ở vùng nối. | Dữ liệu xương, độ phủ và biên khớp. |
| Đưa tay đến mục tiêu rồi giữ tay tại đó. | Lần chạm hợp lệ được ghi nhận, điểm không tự tăng lặp lại cho cùng lần chạm. | Đồng bộ tọa độ tay, mục tiêu và trạng thái. |
| Dịch người sang bên để né một vật cản. | Vùng xét va chạm đi cùng nhân vật, kết quả phù hợp với vị trí đang hiển thị. | Dịch chuyển gốc, cập nhật vùng tương tác và hiển thị. |

Ba phép đối chiếu giúp phân biệt lỗi ở các khâu. Đầu tiên, ghép lại tư thế gốc để kiểm tra phân vùng. Tiếp theo, phát một chuyển động có sẵn để kiểm tra xương và phép biến dạng. Cuối cùng, dùng webcam để quan sát ảnh hưởng của chất lượng điểm mốc đến chuyển động và tương tác. Trình tự này giúp tìm đúng nguyên nhân khi hình ảnh hoặc điểm số chưa khớp với thao tác của người dùng.

<a id="phan-4"></a>

# PHẦN 4. THỰC NGHIỆM VÀ ĐÁNH GIÁ

## 4.1. Cài đặt và cách đánh giá

### 4.1.1. Cài đặt hệ thống

SketchMotion được cài đặt bằng Python với NumPy, OpenCV và PyGame. Hệ thống dùng ba mô hình đã huấn luyện sẵn. [Trình tải](../../tools/download_models.py) kiểm tra SHA-256 và lưu ba tệp vào `assets/models/`. Sau bước tải, chương trình xử lý ảnh và video trên máy.

**Tách chủ thể trên ảnh nhiều chi tiết.** [Mã tách chủ thể](../../src/character/subject_mask.py) đưa dữ liệu RGB vào U²-NetP chạy trên CPU qua ONNX Runtime. Trọng số lấy từ [bản phát hành rembg](https://github.com/danielgatis/rembg/releases/tag/v0.0.0). Mô hình dự đoán vùng nổi bật. OpenCV lọc bám biên, định vị vùng liên thông lớn nhất và tinh chỉnh bằng GrabCut. Nếu suy luận thất bại, ứng dụng giữ mặt nạ hiện tại và thông báo cho người dùng.

**Dựng tư thế gốc từ hình vẽ.** [`Project.detect()`](../../src/character/project.py) chuyển ảnh màu và mặt nạ đã chỉnh cho [`src/rigging/image_pose.py`](../../src/rigging/image_pose.py). Tệp này nạp [RTMPose-M](https://github.com/open-mmlab/mmpose/blob/main/configs/body_2d_keypoint/rtmpose/README.md) từ `rtmpose-m.onnx` bằng ONNX Runtime trên CPU. Từ 17 mốc dự đoán, ứng dụng giữ 12 mốc ở các chi và tính thêm tâm hông, cổ và đỉnh đầu. Sau khi người dùng chỉnh 15 khớp, [`Skeleton`](../../src/rigging/skeleton.py) xác định chiều dài và hướng gốc của 10 xương. Chế độ mẫu Mochi dùng bộ khớp đã đặt sẵn trong [`src/character/mochi.py`](../../src/character/mochi.py).

**Đo chuyển động của người chơi.** [`src/motion/webcam_tracking.py`](../../src/motion/webcam_tracking.py) nạp `pose_landmarker_lite.task` bằng MediaPipe Pose Landmarker Lite [\[9\]](#tl-9) và theo dõi một người trong chế độ video. Trong 33 mốc đầu ra, ứng dụng chọn tối đa 17 mốc để [vẽ xương lên ảnh lật gương](../../src/stage/webcam_preview.py). [`WebcamSource.get()`](../../src/motion/webcam.py) lọc và làm mượt 12 mốc gồm hai vai, hai khuỷu, hai cổ tay, hai hông, hai đầu gối và hai cổ chân. [`pose_mapping.py`](../../src/motion/pose_mapping.py) tính góc tay và chân, độ nghiêng thân và độ dịch ngang của hông. Hướng hông → gối điều khiển đùi, hướng gối → cổ chân điều khiển cẳng chân. Mỗi đoạn dùng chiều dài trên hình vẽ.

**Ghép chuyển động với nhân vật.** [`StageSession.step()`](../../src/stage/session.py) áp các góc vừa tính lên cây xương của hình vẽ. Chẳng hạn, khi người chơi gập khuỷu, hướng cẳng tay lấy từ webcam còn chiều dài cẳng tay và điểm neo lấy từ nhân vật. Xem [từng tệp, hàm và thứ tự gọi](huong_dan_ma_nguon.md#khung-hinh) và [cấu trúc dữ liệu lưu](huong_dan_ma_nguon.md#luu) để đối chiếu với Bảng 4.1.

Nhóm cài đặt quy trình tách nền từ viền phụ, ma trận biến đổi quanh điểm neo, động học thuận và nghịch, làm mượt, hòa trộn alpha và thứ tự lớp. Ngưỡng Otsu, đổ nước (`floodFill`), lọc và `warpAffine` dùng hàm của OpenCV. Nhóm viết thêm bản ánh xạ ngược với nội suy song tuyến tính bằng NumPy để đối chiếu.

<a id="bang-41"></a>

**Bảng 4.1. Các mô-đun đã cài đặt theo sáu khâu xử lý**

| **Khâu** | **Mô-đun chính** | **Nội dung cài đặt** |
|----|----|----|
| Nhập liệu và tiền xử lý | character/, editor/ | Chuẩn hóa ảnh, hiệu chỉnh ánh sáng, lọc trung vị bảo vệ nét, ước lượng màu nền ở biên, Otsu dự phòng, đóng khe, lấp vùng và sửa mặt nạ bằng cọ hoặc theo màu. |
| Phân vùng và dựng xương | rigging/image_pose.py, mask_pose.py, skeleton.py, body_parts.py, part_masks.py | Gợi ý 15 khớp bằng mô hình hoặc hình dạng mặt nạ, cây xương 10 xương, cắt 10 ảnh con có vùng chồng lấn và biên mềm. |
| Theo dõi chuyển động | motion/webcam_tracking.py, webcam.py | Đọc webcam, lật gương điểm mốc, làm mượt hàm mũ, bỏ điểm mốc kém tin cậy. |
| Ánh xạ chuyển động | motion/kinematics.py, pose_mapping.py | Góc xương bằng atan2, giới hạn góc khuỷu và độ nghiêng thân, giữ góc cũ khi mất dữ liệu ngắn, động học thuận, động học nghịch cho điều khiển bằng chuột. |
| Biến dạng và tổng hợp | rendering/affine.py, interpolation.py, compositor.py | Biến đổi affine quanh điểm neo chỉ trong hộp bao ảnh con, hòa trộn alpha theo thứ tự lớp. Có thêm bản ánh xạ ngược viết tay để đối chiếu với warpAffine. |
| Trò chơi và hiển thị | games/, stage/, ui/, main.py | Hai trò chơi, vòng lặp thời gian thực, bốn nguồn điều khiển (chuột, động tác mẫu, webcam, tệp video) và người chơi tự động để kiểm thử. |

### 4.1.2. Dữ liệu và chỉ số đánh giá

Các thực nghiệm định lượng ban đầu trong mục 4.2 dùng **nhân vật mẫu do mã nguồn tự vẽ** (ảnh 400 × 500 điểm ảnh, áo trắng trên giấy trắng, đủ 15 khớp) vì có đáp án chuẩn để chấm điểm. Ảnh chụp giấy được **mô phỏng** bằng bóng đổ chéo cộng nhiễu Gaussian có độ lệch chuẩn 8 mức xám. Nét bút chì nhạt được mô phỏng bằng mực màu xám 110/255. Điểm mốc webcam trong thực nghiệm làm mượt cũng là **dữ liệu mô phỏng**. Các chỉ số gồm IoU giữa mặt nạ và đáp án (1,0 là trùng khớp), sai số vị trí tính bằng điểm ảnh, phương sai của ảnh Laplacian làm thước đo độ sắc nét, và thời gian xử lý một khung hình. Lần đo ngày 20/12/2026 dùng Windows, Python 3.12.10, NumPy 2.5.4 và OpenCV 5.0.0. Chạy `python -m tools.experiments.benchmark` và `python -m tools.experiments.mask_and_collision` để lặp lại. Xem [số liệu](../experiments/ket_qua_tong_hop.json) và [minh chứng KT01, KT02, KT08](../experiments/2026-12-20/mask_and_collision/ket_qua.md).

## 4.2. Kết quả thực nghiệm

### 4.2.1. Tách nền, giữ áo trắng và khôi phục đầu ngón tay (KT01, KT02)

**Phông cảnh vật.** Trên [sáu ảnh ghép kiểm tra](../experiments/2026-12-22/subject_mask/ket_qua.md), IoU đạt 0,8646–0,9794. Khi thử một vùng ảnh chụp màn hình sân bóng, tỷ lệ diện tích được giữ giảm từ 98,93% xuống 20,86%. Khán đài, bóng và sân cỏ bị loại, hai tay và hai giày còn hiện. Tỷ lệ diện tích chỉ mô tả mặt nạ, chưa đo được độ chính xác cho ảnh chụp này.

**Kết quả sau khi sửa.** [Thử nghiệm trên 15 ảnh và biến thể](../experiments/2026-12-22/mask_and_depth/ket_qua.md) cho IoU trung bình tăng từ 0,7295 lên 0,9970. Ở hình chì nhạt, số pixel nhân vật bị mất giảm từ 17.062 xuống 0. Ảnh Mochi trên nền xanh còn 62 pixel thừa so với 136.520 trước đây. Ảnh nền trắng vẫn có thể giữ khoảng trống kín giữa hai chân. Dùng **Theo màu → Xóa bớt** để bỏ riêng vùng này. Đây là kết quả trên dữ liệu mẫu, cần đối chiếu thêm ảnh chụp thật.

**Mốc trước khi đổi thuật toán.** Bảng 4.2 giữ kết quả lịch sử. M1 giữ các điểm có mức xám dưới 240. M2 dùng Otsu, phép đóng và đổ nước từ viền phụ. M3 bổ sung hiệu chỉnh độ sáng và lọc trung vị có bảo vệ nét trước M2. Mỗi dòng lấy trung bình năm lần chạy, các ảnh có nhiễu dùng seed từ 0 đến 4. Chạy lại mã hiện tại sẽ dùng phương pháp ở mục 3.2.1 cho M2 và M3.

<a id="bang-42"></a>

**Bảng 4.2. IoU giữa mặt nạ và đáp án theo phương pháp tách nền**

| **Bộ dữ liệu**                                       | **M1** | **M2** | **M3** |
|------------------------------------------------------|--------|--------|--------|
| Ảnh sạch, mực đậm                                    | 0,773  | 0,999  | 0,999  |
| Ảnh chụp có bóng đổ + nhiễu, mực đậm                 | 0,210  | 0,999  | 0,999  |
| Ảnh chụp có bóng đổ + nhiễu, bút chì nhạt            | 0,210  | 0,999  | 0,968  |
| Bóng đổ rất mạnh (tối còn 40%) + nhiễu, bút chì nhạt | 0,194  | 0,299  | 0,968  |

M1 làm mất toàn bộ áo trắng ở ảnh sạch. M2 giữ đúng áo và khe chân khi giấy sáng đều. Với bóng mạnh, M2 giữ nhầm cả giấy vùng tối. M3 tăng IoU trung bình từ 0,299 lên 0,968 và giữ đúng khe chân ở cả năm ảnh. Với bút chì nhạt và bóng vừa, M2 đạt 0,999 so với 0,968 của M3. Vì vậy người dùng chỉ cần bật `--photo` khi ánh sáng không đều.

Trên cùng hình bút chì dưới hai điều kiện sáng, cả 7.168 điểm trong vùng áo giữ nguyên màu nguồn và cả 700 điểm trong khe chân hiện nền tối. Khi thêm nét ngang rộng 1 px, dài 20 px vào đầu tay, lọc trung vị thông thường chỉ giữ 1 điểm. Sau bước bảo vệ nét, mặt nạ giữ đủ 20 điểm. Nét cong rất ngắn hoặc đường viền hở vẫn có thể cần tô lại.

Với KT02, ảnh xem trước thu còn 50%, lề (20, 10) px. Tô ở (208, 103) phục hồi điểm (376, 186). Sau khi xoay −90° quanh khuỷu (292, 186), điểm màu RGB (200, 42, 5) đến (292, 102), alpha bằng 255 và vị trí cũ trong suốt. [Ảnh các bước và cách tái hiện](../experiments/2026-12-20/mask_and_collision/ket_qua.md) ghi cả ca nhấp ngoài lề.

<a id="hinh-41"></a>

![Hình 4.1. Kết quả tách nền khi bóng đổ rất mạnh: ảnh gốc, M1, M2 và M3](../experiments/2026-12-20/background_removal/so_sanh_tach_nen.png)

**Hình 4.1. Kết quả tách nền khi bóng đổ rất mạnh: ảnh gốc, M1, M2 và M3**

### 4.2.2. Biến dạng ảnh con quanh điểm neo (KT04)

Để kiểm tra phép biến đổi ở mục 3.2.5, một ảnh con tổng hợp có chấm đỏ đánh dấu cổ tay được xoay quanh điểm neo ở 25 góc từ −180° đến 180°. Vị trí chấm đỏ tìm lại từ ảnh kết quả so với vị trí tính bằng động học thuận cho sai số lớn nhất 0,30 điểm ảnh, trung bình 0,14 điểm ảnh. Hàm ánh xạ ngược với nội suy song tuyến tính do nhóm tự cài đặt cho kết quả khác cv2.warpAffine tối đa một mức xám ở vùng bên trong ảnh.

Thực nghiệm thứ hai kiểm tra lý do luôn biến dạng từ ảnh gốc. Xoay tổng cộng 37° theo hai cách: một lần từ ảnh gốc, và 37 lần xoay 1° liên tiếp, mỗi lần lấy mẫu lại từ ảnh vừa tạo.

<a id="bang-43"></a>

**Bảng 4.3. Độ sắc nét của ảnh sau khi xoay**

| **Ảnh**                 | **Độ sắc nét (phương sai Laplacian)** |
|-------------------------|---------------------------------------|
| Ảnh gốc                 | 1893                                  |
| Xoay một lần từ ảnh gốc | 1202                                  |
| Xoay 37 lần liên tiếp   | 12                                    |

Mỗi lần nội suy song tuyến tính làm mờ ảnh một chút, nên sau 37 lần chỉ còn 1,0% độ sắc nét của cách xoay một lần. Trong hoạt họa, nếu khung hình sau được tạo từ khung hình trước thì nhân vật sẽ mờ dần. Thiết kế của SketchMotion luôn lấy ảnh con gốc làm nguồn nên không gặp hiện tượng này.

<a id="hinh-42"></a>

![Hình 4.2. Ảnh gốc, xoay một lần từ ảnh gốc và xoay 37 lần liên tiếp](../experiments/2026-12-20/arm_rotation/xoay_lien_tiep.png)

**Hình 4.2. Ảnh gốc, xoay một lần từ ảnh gốc và xoay 37 lần liên tiếp**

### 4.2.3. Ghép lớp tại khớp (KT03 và KT06)

Tham số overlap là số điểm ảnh vùng cắt kéo dài qua khớp để hai ảnh con chồng nhau. Bảng 4.4 so sánh tư thế gốc với ảnh toàn thân và tư thế gập 90° với hình chuẩn của cánh tay. Để tránh tính nhầm mép quần, phép đo IoU chỉ dùng hai lớp cánh tay trên và cẳng tay, lấy điểm có alpha > 128 từ x = 240 px trở đi. Kết quả này dùng vùng đo khác lần chạy ngày 19/12/2026.

<a id="bang-44"></a>

**Bảng 4.4. Ảnh hưởng của vùng chồng lấn giữa các ảnh con**

| **overlap (điểm ảnh)** | **Sai khác ở tư thế gốc (mức xám)** | **Điểm ảnh hở nền tại khuỷu** | **IoU của cánh tay khi gập 90°** |
|----|----|----|----|
| 0 | 0,0008 | 0 | 0,902 |
| 3 | 0,0009 | 0 | 0,920 |
| 6 | 0,0011 | 0 | 0,915 |
| 10 | 0,0009 | 0 | 0,870 |

Không thấy điểm hở nền trong vùng đo tại khuỷu với bốn mức chồng lấn. Ở tư thế gốc, sai khác trung bình dưới 0,002 mức xám. Sau khi gập 90°, mức chồng lấn 3 px đạt IoU cao nhất trong bốn cấu hình thử. Phép đo này chỉ xét một khớp ở một góc gập.

<a id="hinh-43"></a>

![Hình 4.3. Khuỷu tay phải gập 90° với overlap bằng 0, 3, 6 và 10 điểm ảnh](../experiments/2026-12-20/character_compositing/khuyu_gap_90_do.png)

**Hình 4.3. Khuỷu tay phải gập 90° với overlap bằng 0, 3, 6 và 10 điểm ảnh**

Xem thêm [10 mặt nạ bộ phận, cẳng tay trước và sau xoay, biên khuỷu và chuỗi tọa độ](../experiments/2026-12-22/motion_details/ket_qua.md).

### 4.2.4. Làm mượt và xử lý mất điểm mốc (KT05)

Do chưa thu được dữ liệu từ webcam thật, phần này dùng điểm mốc mô phỏng. Một điểm đứng yên với nhiễu Gaussian độ lệch chuẩn 0,01 (tương đương 6,4 điểm ảnh trên khung hình rộng 640) được làm mượt với các hệ số alpha khác nhau. Độ trễ đo bằng số khung hình để đạt 90% bước nhảy 64 điểm ảnh.

<a id="bang-45"></a>

**Bảng 4.5. Độ rung và độ trễ theo hệ số làm mượt alpha**

| **alpha** | **Độ rung (điểm ảnh)** | **Độ trễ (khung hình)** | **Độ trễ ở 30 khung/giây (ms)** |
|----|----|----|----|
| 0,2 | 2,0 | 11 | 366 |
| 0,35 | 3,0 | 6 | 200 |
| 0,5 | 3,8 | 4 | 133 |
| 0,8 | 5,3 | 2 | 66 |
| 1,0 | 6,2 | 1 | 33 |

Alpha càng nhỏ thì càng mượt nhưng càng trễ. Giá trị 0,5 làm giảm độ rung khoảng 39% so với không làm mượt và trễ 4 khung hình, nhóm chọn làm giá trị mặc định. Bảng 4.6 so sánh ba cách xử lý khi cổ tay bị che: độ lệch hướng cẳng tay ngay khi mất dữ liệu.

<a id="bang-46"></a>

**Bảng 4.6. Độ lệch hướng cẳng tay khi mất điểm mốc cổ tay**

| **Cách xử lý**                                 | **Độ lệch hướng (độ)** |
|------------------------------------------------|------------------------|
| Gán (0, 0) khi mất dữ liệu                     | 84                     |
| Bỏ xương (đi theo xương cha)                   | 66                     |
| Giữ góc cũ tối đa 10 khung (thiết kế hiện tại) | 0                      |

Gán tọa độ (0, 0) khi mất dữ liệu kéo cẳng tay về góc ảnh. Chỉ bỏ xương mất dữ liệu thì cẳng tay đổi hướng theo cánh tay trên. Nhóm chọn giữ góc cũ tối đa 10 khung hình (khoảng 1/3 giây), sau đó thả ra để xương đi theo xương cha. Trong lúc đó trò chơi không nhận tay đó (valid_hands) nên không sinh lần chạm giả.

### 4.2.5. Gợi ý khớp tự động

**Nhánh hình học trong lần đo ban đầu.** Trên nhân vật mẫu dang tay, các khớp gợi ý từ hình dạng mặt nạ lệch trung bình 1,3 điểm ảnh và lớn nhất 2,8 điểm ảnh (khuỷu trái) so với vị trí chọn tay. Kết quả gần như không đổi ở ba điều kiện ảnh vì phép đo chỉ dựa vào hình bao của mặt nạ. Phương pháp giả định nhân vật nhìn chính diện, đối xứng và dang hai tay, nên chỉ phù hợp tư thế này. Khi không tìm thấy khe giữa hai chân, bản tích hợp đặt khung mẫu vào hộp bao để người dùng kéo sửa.

**Nhánh mô hình trên ảnh tĩnh.** Ứng dụng đặt nhân vật trên nền trắng theo mặt nạ, lấy vùng bao và đưa về đầu vào RGB 192 × 256 điểm ảnh. Với hình có đầu lớn, chương trình thử thu nhỏ phần đầu trên bản dùng để suy luận, giữ nguyên tọa độ của thân và chi. Mô hình trả hai phân bố vị trí theo trục x và y cho mỗi mốc. Chương trình lấy cực đại trên hai trục rồi đổi ngược về tọa độ ảnh làm việc. Mười hai mốc ở vai, khuỷu tay, cổ tay, hông, gối và cổ chân được bổ sung tâm hông, cổ và đỉnh đầu để khớp với cây 10 xương.

Khi điểm tin cậy trung bình của 12 mốc dưới 0,24 hoặc một trong bốn mốc vai và hông dưới 0,15, ứng dụng thử đầu vào tiếp theo hoặc chuyển sang nhánh hình học. Các điểm có điểm tin cậy dưới 0,32 hoặc phải dời vào vùng mặt nạ được tô cam. Đây là ngưỡng thực nghiệm. Trong [lần kiểm tra bổ sung](../experiments/2026-12-20/editor_and_webcam/ket_qua.md), hệ thống tạo đủ 15 vị trí trên ảnh minh họa WebP 474 × 474 điểm ảnh và đánh dấu một cổ tay cần xem lại. Chưa có tọa độ chuẩn cho ảnh này. Sai số và thời gian đo ở nhánh hình học không dùng để đánh giá RTMPose.

**Cách đưa ảnh vào mạng.** Với hộp bao (x, y, w, h), tỉ lệ là `s = min(192/w, 256/h) / 1,25`. Độ dời là `b = (96, 128) − s × (x + w/2, y + h/2)`. Tọa độ đầu vào mạng bằng `s × p + b`. Sau khi chuyển BGR thành RGB, từng kênh trừ trung bình (123,675 · 116,28 · 103,53) và chia cho độ lệch chuẩn (58,395 · 57,12 · 57,375). Mảng `float32` có dạng (1, 3, 256, 192).

**Giải mã SimCC.** Với mỗi mốc, mạng trả 384 giá trị trên trục ngang và 512 giá trị trên trục dọc. Ứng dụng lấy chỉ số lớn nhất ở từng trục, chia 2 rồi trừ độ dời b và chia cho s. Điểm dùng để sàng lọc là giá trị nhỏ hơn của hai cực đại. Điểm này không phải xác suất khớp đúng. Hệ thống kiểm tra cả hình học trước khi nhận kết quả.

**Vì sao phải xử lý hình đầu to?** Trên hình có tai hoặc găng tay, hàng nhìn rộng nhất có thể cắt qua đầu hay tay áo. Cách cũ lấy vùng hẹp xuống tới 58% chiều cao nên có lúc chọn bụng làm cổ. Bản sửa lấy trung vị bề rộng 30% phần trên, ước lượng trục đầu, đo dải pixel liên tục qua trục ấy từ 30% đến dưới 50% chiều cao. Phần đầu của bản phân tích lần lượt được thử với chiều cao bằng 35% và 43% phần còn lại. Một lượt thử khác dịch đường cắt lên khoảng 3% chiều cao. Nếu các phương án chưa hợp lệ, chương trình thử ảnh có tỷ lệ gốc. Các phép thu này giữ nguyên ảnh nguồn dùng để hiển thị.

**Sàng lọc sai khớp.** Dự đoán có một đoạn tay dài quá ba lần đoạn còn lại bị loại. Nếu hông và cổ chân cùng bên có điểm từ 0,15, chân có hình chiếu gần thẳng đứng và đầu gối nằm ngoài khoảng giữa 12% đến 88% chiều cao chân, chương trình thử đặt gối ở trung điểm rồi đánh dấu để chỉnh. Điều kiện gần thẳng đứng yêu cầu độ cao chân trên 15% chiều cao hộp và độ lệch ngang dưới 35% độ cao chân. Mốc ngoài mặt nạ chỉ được kéo về điểm gần nhất trong bán kính 12% chiều cao hộp. Các tham số này được thử trên hình mẫu chính diện. Cần kiểm tra lại với dáng ngồi, giơ gối và chi bị che.

### 4.2.6. Hiệu năng

<a id="bang-47"></a>

**Bảng 4.7. Thời gian xử lý từng khâu**

| **Khâu**                                             | **Thời gian (ms)** |
|------------------------------------------------------|--------------------|
| Một khung hình hoạt họa (cảnh 800 × 600)             | 8,1 |
| Biến dạng và trộn trên toàn khung (cách làm ban đầu) | 353,3 |
| Tách nền ảnh 400 × 500 (một lần)                     | 0,9 |
| Cắt 10 ảnh con (một lần)                             | 14,8 |
| Gợi ý khớp theo mặt nạ (một lần)                         | 2,0 |

Biến dạng và hòa trộn từng ảnh con trên toàn khung mất trung bình 353,3 ms. Giới hạn xử lý trong hộp bao từng ảnh con giảm thời gian xuống 8,1 ms. Đây là thời gian xử lý ảnh bằng động tác mẫu, chưa tính thu webcam, nhận diện tư thế và hiển thị.

### 4.2.7. Hai trò chơi

Trước khi thêm giới hạn thời gian và hệ số nhân, [lần chạy ngày 22/12/2026](../experiments/2026-12-22/gameplay/ket_qua.md) ghi nhận bot đập trúng 153 mục tiêu trong 600 khung và né 14 vật, va chạm 2 lần trong 900 khung. Hình 4.4 minh họa bản thử này.

Với luật mới và nhân vật Mochi, [lần chạy hết lượt](../experiments/2026-12-22/character_editor/ket_qua.md#chuyen-dong) có 265 lần trúng, 1.104 điểm sau 1.350 bước. Ở trò né, bot đạt cấp 5, né 23/25 thùng và mất mạng cuối ở bước 1.704. Có thể kiểm tra riêng điều kiện thắng trong [kiểm thử luật chơi](../../tests/games/test_rounds.py). Những kết quả này cho thấy chương trình cập nhật và kết thúc lượt theo luật. Bot biết tọa độ mục tiêu nên không đại diện cho người chơi thật.

Ở KT08, cùng một vật cản rơi qua thân nhân vật. Đứng yên ghi nhận một va chạm và không có điểm né. Giữ phím phải 20 khung làm mép trái vùng tương tác dịch từ 350 đến 510 px, kết quả là một điểm né và không va chạm. Một vật thử rộng 4 px đi trong khe chân không bị tính là chạm. Xem [ảnh đối chiếu](../experiments/2026-12-20/mask_and_collision/va_cham_va_ne.png).

<a id="hinh-44"></a>

![Hình 4.4. Màn hình trò chơi đập chuột (trái) và vượt chướng ngại vật (phải)](../experiments/2026-12-22/gameplay/man_hinh_game.png)

**Hình 4.4. Màn hình trò chơi đập chuột (trái) và vượt chướng ngại vật (phải)**

### 4.2.8. Thử nghiệm với webcam và hình vẽ tay thật

Chưa có kết quả đo từ webcam hay ảnh chụp giấy thật. Cần kiểm tra độ rung cổ tay, độ trễ, tỷ lệ mất mốc và hiệu năng toàn hệ thống với webcam. Cần thử tách nền và gợi ý khớp trên ít nhất năm hình vẽ tay hoặc ảnh chụp thật.

<a id="kiem-tra-mo-hinh"></a>

### 4.2.9. Kiểm tra nguồn trọng số và sai số khớp trên mẫu

**Thông tin lần đo.** Ngày 22/12/2026, kiểm tra tự động CN03–CN05 bằng Python 3.12.10, NumPy 2.5.4, OpenCV 5.1.0, ONNX Runtime 1.32.0 và MediaPipe 1.5.0 trên CPU. Đối chiếu Chương 5 trang 56–57, Chương 6 trang 4–8 và Chương 7 trang 70–74. Tiêu chí đầu tiên là mô hình chạy được, không đổi bên và có đủ mốc cần dùng. Để phát hiện lỗi tái xuất hiện trên năm dáng Mochi, [kiểm thử hồi quy](../../tests/rigging/test_image_pose.py) đặt mốc trung bình dưới 20 px và lớn nhất dưới 45 px sau khi khảo sát. Đây là ngưỡng thử cho bộ mẫu này. Các mốc trên ảnh người được báo cáo riêng theo độ lệch so với dữ liệu Google.

**Câu hỏi đánh giá.** Đúng tệp, chạy được mạng và dự đoán đúng vị trí là ba điều kiện riêng. Ngày 22/12/2026, nhóm đối chiếu byte với gói phát hành tải lại trực tiếp từ [OpenMMLab](#tl-10) và [Google](#tl-9). Cả hai tệp trùng khớp. Mã SHA-256 được tính trên đúng tệp đưa vào suy luận. Với RTMPose, dùng tệp ONNX đã giải nén.

| Mô hình | Kích thước | SHA-256 |
| --- | ---: | --- |
| U²-NetP, RGB 320 × 320 | 4.574.861 byte | `309c8469258dda742793dce0ebea8e6dd393174f89934733ecc8b14c76f4ddd8` |
| RTMPose-M Body7, 256 × 192 theo cao × rộng | 54.330.655 byte | `5c0a4bf67953e6d2ac43ce15e77dc9d5d354ae18430a47d2c5963a7bc5683e3c` |
| MediaPipe Pose Landmarker Lite, float16 v1 | 5.777.746 byte | `59929e1d1ee95287735ddd833b19cf4ac46d29bc7afddbbf6753c459690d574a` |

[Trình nạp](../../src/model_files.py) từ chối tệp sai mã trước khi tạo bộ suy luận. [Công cụ đo](../../tools/experiments/pose_models.py) lấy mốc tham chiếu từ `REST_JOINTS` cho hình áo trắng và `MOCHI_JOINTS` cho Mochi. Các tư thế bổ sung dùng `Skeleton.pose` để tính tọa độ đích trước khi kết xuất ảnh và nhận diện lại. Phép thử đưa PNG Mochi vào như ảnh người dùng mở, tránh lấy khớp từ chế độ mẫu để tự so với chính nó.

Với mỗi khớp i, độ lệch `dᵢ = √((xᵢ − xᵢ*)² + (yᵢ − yᵢ*)²)`. Dấu `*` chỉ vị trí tham chiếu. Trung bình bằng tổng dᵢ chia số khớp, đơn vị px. Bảng 4.9 đo toàn bộ 15 khớp sau xử lý trên ảnh 400 × 500. Các điểm đầu, cổ, hông giữa là kết quả suy ra. Giá trị trước sửa dùng mã nhận khớp ở `ec3c46d` cùng bộ ảnh và trọng số.

<a id="bang-49"></a>

**Bảng 4.9. Sai số khớp trước và sau khi sửa, đơn vị px**

| Ảnh | Nguồn trước → sau | Trung bình trước | Trung bình sau | Lớn nhất trước → sau | Điểm lệch nhất sau sửa |
| --- | --- | ---: | ---: | ---: | --- |
| Áo trắng, ảnh sạch | Mặt nạ → Mặt nạ | 1,28 | 1,28 | 2,75 → 2,75 | Khuỷu trái ảnh |
| Áo trắng, có bóng | Mặt nạ → Mặt nạ | 1,28 | 1,28 | 2,75 → 2,75 | Khuỷu trái ảnh |
| Áo trắng, nét chì | Mặt nạ → Mặt nạ | 1,28 | 1,28 | 2,75 → 2,75 | Khuỷu trái ảnh |
| Mochi nhập PNG | RTMPose → RTMPose | 14,15 | 11,83 | 20,01 → 25,17 | Đỉnh đầu |
| Gập tay bên phải ảnh | Khung mẫu → RTMPose | 66,31 | 12,02 | 105,60 → 26,68 | Cổ tay bên phải ảnh |
| Hạ một cẳng tay | RTMPose → RTMPose | 24,20 | 13,33 | 119,02 → 25,01 | Đỉnh đầu |
| Hai tay chếch xuống | RTMPose → RTMPose | 10,12 | 10,12 | 25,00 → 25,00 | Đỉnh đầu |
| Hai tay thả dọc thân | Khung mẫu → RTMPose | 82,19 | 10,32 | 206,07 → 22,36 | Đỉnh đầu |

<a id="hinh-45"></a>

![Đối chiếu tám hình. Vòng xanh là tham chiếu, chấm cam là kết quả.](../experiments/2026-12-22/pose_models/khop.png)

**Hình 4.5.** Đọc từ trái sang phải, hàng trên rồi hàng dưới theo thứ tự Bảng 4.9. Vòng xanh là khớp tham chiếu, chấm cam là gợi ý. Trong ảnh so sánh này, màu cam biểu thị tất cả dự đoán. Trên màn hình biên tập, màu cam chỉ những mốc được cảnh báo.

Sai số trung bình của năm tư thế Mochi giảm từ 39,39 xuống 11,52 px. Phần cải thiện lớn nhất đến từ hai dáng trước đây rơi về khung dang tay. Trên PNG gốc, sai số trung bình giảm nhưng sai số lớn nhất tăng 5,16 px tại phần đầu. Vị trí đỉnh đầu của mẫu do người vẽ chọn khác với đỉnh đường bao theo cột giữa. Mẫu gập tay vẫn có cổ tay lệch 26,68 px dù chưa bị gắn cờ. Khi khớp gần mặt hoặc tay áo, cần xem cả vai, khuỷu và cổ tay trước khi xác nhận.

Các mẫu này cùng một số ít hình gốc và được dùng để hiệu chỉnh thuật toán. Số đo thể hiện kết quả trên chính bộ mẫu, chưa cho biết độ chính xác trên tập tranh độc lập. Ba hàng đầu đi qua nhánh mặt nạ nên không thể dùng làm kết quả của riêng RTMPose.

<a id="bang-410"></a>

**Bảng 4.10. Đối chiếu với mẫu kiểm thử MediaPipe trên ảnh người 1.000 × 667 px**

| Nhóm mốc | Số điểm đủ điều kiện | Trung bình | Lớn nhất | Vị trí lệch nhất |
| --- | ---: | ---: | ---: | --- |
| Xương xem trước | 17/17 | 5,92 px | 13,97 px | Mũi chân trái người |
| Điều khiển | 12/12 | 5,34 px | 10,74 px | Cổ chân trái người |

[Ảnh và tọa độ đối chiếu của Google](#tl-11) được đọc vào bộ nhớ. Hai phía cùng đổi hoành độ thành `1 − x` rồi nhân kích thước ảnh trước khi đo. Cổ tay phải lệch 3,01 px và cổ tay trái lệch 3,44 px. Hai nhóm mốc chồng nhau, 12 mốc điều khiển thuộc 17 mốc xem trước. Tọa độ kiểm thử do dự án MediaPipe cung cấp là mốc so sánh giữa các kết quả phần mềm, không phải nhãn giải phẫu đo bằng thiết bị. Phép thử chỉ dùng một ảnh, chưa đo được chuyển động, độ trễ hoặc tỉ lệ mất dấu do che khuất.

[Chi tiết sai số từng điểm, phiên bản và mã băm](../experiments/2026-12-22/pose_models/sai_so.json) · [Cách tái hiện](huong_dan_ma_nguon.md#cong-cu).

### Kiểm tra lại đường cắt và tốc độ ngày 22/12/2026

Các bảng đo chồng lấn, hệ số lọc cố định và tốc độ trước đó ghi nhận phiên bản ban đầu. Với bộ cắt hiện tại, số điểm áo trắng đi theo tay giảm từ 638 xuống 0, theo chân từ 816 xuống 0. Khi nhập Mochi PNG qua RTMPose, số điểm thân hoặc đầu lọt vào lớp tay giảm từ 1.204 xuống 15, vào chân từ 1.696 xuống 290, gồm cả viền đen. Mẫu có tay che mặt hoặc áp sát quần vẫn có thể để lộ vùng thiếu khi xoay.

![Đối chiếu trước và sau khi xoay tay, chân trên cùng một ảnh](../experiments/2026-12-22/realtime_rigging/so_sanh.png)

Trên 180 khung nhảy, trung vị thời gian dựng Mochi nhập ngoài giảm từ 21,60 xuống 2,36 ms/khung. Đo riêng giao diện 1500 × 960 với dữ liệu webcam giả lập, trung vị giảm từ 30,62 xuống 9,89 ms/vòng. Chưa đo độ trễ từ cử động thật đến màn hình. Xem [ảnh từng lớp, thông số, phân vị 95 và cách tái hiện](../experiments/2026-12-22/realtime_rigging/ket_qua.md).

### Đối chiếu chỗ gập tay chân

Trên ảnh Mochi đã gộp lớp, khi đặt cổ tay hơi cao và giơ tay, bản thử đầu để lại bốn mảnh rời, tổng cộng 470 px ở ngưỡng alpha 128. Sau khi sửa cách nhận diện bàn tay buông, chỉ còn một vùng nhân vật. Khi ghép lại tám ảnh mẫu ở tọa độ gốc, kênh alpha trùng từng điểm với ảnh bàn giao.

Trên một ảnh người toàn thân có phông sân bóng, cả 1.080 khung 2D và 2.5D đều phủ kín ô 5 × 5 px quanh các mốc cổ, vai, khuỷu, hông và gối ở ngưỡng alpha 128. Phép đo đánh giá độ liền tại khớp. Ảnh phẳng có tay che mặt, quần áo rộng hoặc chi đè lên nhau vẫn có thể lộ phần ảnh bị khuất. Xem [ảnh đối chiếu, tham số và cách thử](../experiments/2026-12-22/limb_joints/ket_qua.md).

## 4.3. Giao diện và hướng dẫn sử dụng

**Làm theo video.** Bấm **Mở video** hoặc `O` trên sân khấu, chọn clip hoặc thả tệp trực tiếp. Khung góc phải hiện ảnh, xương và tiến độ. Với [clip nhảy dang tay chân](../../test-app/README.md), MediaPipe trả đủ 12 mốc điều khiển trên 225 khung hiển thị từ 180 khung nguồn. Đây là phép đếm mốc đủ điều kiện, chưa đo sai số vị trí trên từng khung. [Ảnh màn hình và kết quả kiểm tra](../experiments/2026-12-22/video_motion/ket_qua.md) gồm cả ca mất dấu và đọc lại MP4.

**Sân khấu 2.5D.** Chọn **2.5D** hoặc `V` để chuyển qua lại giữa hai cách hiển thị. Dùng `A`, `D` để đổi góc theo bước 5°, nhấn `0` để tự xoay. Nhấn `R` để quay và lưu hiệu ứng vào MP4. [Kiểm tra độ nổi và 1.920 khung hình](../experiments/2026-12-22/character_relief/ket_qua.md) với hai nhân vật và 12 lựa chọn chuyển động cho thấy mỗi ô 7 × 7 px quanh khớp được chiếu có ít nhất một pixel alpha dương. Phép kiểm tra đánh giá vị trí khớp so với vùng hiển thị, chưa đánh giá độ tự nhiên của chuyển động.

Cài các thư viện và chạy `python -m tools.download_models` một lần. Mở `python main.py` hoặc nhấp đúp `SketchMotion.cmd` trên Windows. Người dùng có thể vẽ bằng bảng màu, mở tệp, thả ảnh vào cửa sổ hoặc bấm vào hình mèo Mochi để thử mẫu. Bảng công cụ bên phải thay đổi theo bước xử lý. Dòng cuối cửa sổ hiển thị kích thước vùng làm việc và phím tắt. Ảnh giấy có bóng được lọc trước khi tính mặt nạ. Khi vùng biên ảnh gần như trắng, các điểm có chênh lệch kênh màu lớn hơn 42 mức xám được bổ sung vào vùng nét để giữ các màu sáng.

Cuối trang chủ, tên đề tài nằm bên trái, họ tên và MSSV của ba thành viên nhóm 6 nằm bên phải. [Bảng thông tin](../../src/ui/project_info.py) chỉ hiển thị ở bước chọn nhân vật. Các bước chỉnh sửa, sân khấu và video MP4 không chứa bảng này.

![Màn hình chọn nhân vật và thông tin đề tài của nhóm 6](../experiments/2026-12-22/character_editor/welcome.png)

Dùng Tab để đối chiếu ảnh gốc và mặt nạ. Chuột trái dùng công cụ đang chọn, chuột phải xóa nhanh. Nhấn Z để hoàn tác hoặc Y để làm lại. Chọn **Tự nhận khớp**, kiểm tra các điểm cam, kéo khớp để sửa rồi xác nhận. Mochi dùng bộ khớp và mười lớp vẽ có sẵn. Khi mặt nạ mẫu thay đổi, ứng dụng cắt lại các phần từ ảnh.

Trên sân khấu, phím 1, 2, 3 lần lượt mở xem thử, đập chuột và né vật cản. Tab chuyển nguồn điều khiển. Khi chọn Webcam, ảnh lật gương và khung xương xuất hiện ở góc trên bên phải, ngoài vùng trò chơi. Các mốc trên ảnh lấy từ cùng khung hình trước khi làm mượt. Những điểm có độ tin cậy dưới 0,5 hoặc nằm ngoài khung được bỏ qua cùng đoạn xương liên quan. Khi dùng chuột, phím mũi tên trái và phải di chuyển nhân vật. Có ba phông nền gồm thung lũng ban ngày, hoàng hôn và đêm trăng. Phím cách tạm dừng, Backspace quay lại chỉnh khớp, F1 mở trợ giúp. Nút **Trang chủ** trên thanh trên cùng hoặc phím Home đưa người dùng về màn hình chọn nhân vật. Khi tạm dừng, người dùng có thể chọn **Trang chủ** hoặc **Tiếp tục** ngay trong hộp thoại. Xem [hướng dẫn xuất dữ liệu](../../README.md) và [ảnh các bước](../experiments/2026-12-20/editor_and_webcam/ket_qua.md).

**Chọn động tác.** Chọn **Mẫu** hoặc nhấn **M** trên sân khấu để xem [12 động tác](../experiments/2026-12-22/character_editor/motions.png). Người dùng có thể lặp một bài hoặc phát lần lượt. Chương trình tính góc tay, chân và vị trí hông theo thời gian. Khi bật nhảy, gối gập lúc lấy đà, hông đi theo quỹ đạo parabol khi rời đất. Với chế độ phát lần lượt, 0,35 giây cuối mỗi đoạn 3 giây dùng trọng số `3u² − 2u³` với `u` tăng từ 0 đến 1. Góc được nội suy theo cung ngắn rồi tính lại khớp bằng động học thuận. Bấm **1×** để thay đổi tốc độ.

**Quay video.** Bấm [**Quay MP4**](../experiments/2026-12-22/character_editor/recording.png) hoặc nhấn **R**, thực hiện động tác rồi chọn **Dừng & lưu**. Chương trình chuyển khung BGR 800 × 600 sang FFmpeg trước khi vẽ các điều khiển, bảng điểm và webcam. MP4 H.264 có tốc độ 30 khung/giây và không có âm thanh. Mỗi bước phát tạo một khung, bỏ qua thời gian tạm dừng, xem trợ giúp hoặc chọn bài. Nếu vòng lặp dựng ảnh chậm thì thời lượng video có thể ngắn hơn thời gian thực. [Đoạn thử](../experiments/2026-12-22/character_editor/ket_qua.md#chuyen-dong) giải mã được đủ 1.080 khung trong 36 giây.

**Thêm phông riêng.** Ngoài ba phông có sẵn, người dùng có thể bấm [**Thêm ảnh**](../experiments/2026-12-22/character_editor/stage.png), nhấn **B** hoặc thả ảnh PNG, JPG, BMP hay WebP vào cửa sổ sân khấu. Ảnh thu nhỏ cho phép đổi phông trong lúc xem và chơi. Khi người dùng trở lại chỉnh khớp, danh sách phông của nhân vật vẫn được giữ trong bộ nhớ.

Với ảnh rộng `w` và cao `h`, [hàm đọc phông](../../src/rendering/scenery.py) lấy vùng chữ nhật giữa ảnh, rộng tối đa `min(w, 4h/3)` và cao tối đa `min(h, 3w/4)`, làm tròn theo pixel. Cách cắt này giữ tỉ lệ nhân vật và đồ vật trong phông, nhưng có thể mất chi tiết ở hai mép ảnh. Chương trình ghép vùng có alpha lên màu trắng rồi dùng nội suy theo diện tích khi thu nhỏ hoặc song tuyến tính khi phóng to. Kết quả là ảnh BGR `uint8` kích thước 800 × 600 px. Mặt nạ tính điểm chỉ lấy từ các bộ phận nhân vật.

Ở sân khấu, nhấn **Ctrl+S** để lưu một bản `.sketchmotion` trong `outputs/characters/`. Phím **L** trên màn hình đầu cho phép mở lại ảnh gốc, mặt nạ, khớp và phông nền. Với phông riêng, chỉ ảnh đang dùng sau khi cắt được nhúng vào tệp. Việc di chuyển ảnh nguồn không ảnh hưởng đến phông đã lưu. Không lưu video hoặc tự khởi động lại webcam. [Minh chứng giao diện và cách kiểm tra](../experiments/2026-12-22/character_editor/ket_qua.md#phong-rieng).

Khi sửa khớp, Tab chọn lần lượt với các mốc cảnh báo xếp trước. Mũi tên dịch 1 px. Giữ Shift để dịch 5 px. Z và Y hoàn tác hoặc làm lại một lần kéo, dịch hoặc đặt lại. Quay lại mặt nạ giữ những điểm đã chỉnh vẫn nằm trong vùng nhân vật. Khi chọn lại sân khấu, ứng dụng cắt lại các lớp theo dữ liệu đã xác nhận.

<a id="hinh-46"></a>

![Khung webcam lật gương và xương mô phỏng ở góc trên bên phải](../experiments/2026-12-22/character_editor/webcam_simulated.png)

**Hình 4.6.** Ảnh xem trước và điểm mốc mô phỏng trên giao diện. Khung 264 × 166 nằm ngoài vùng sân khấu nên không che mục tiêu trò chơi. Ảnh này minh họa bố cục và cách nối mốc. Phép đo MediaPipe trên ảnh người được trình bày riêng ở Bảng 4.10.

### 4.3.1. Tổ chức phiên làm việc

Nguồn ảnh có thể là bản vẽ trong ứng dụng, ảnh đã có, mẫu Mochi hoặc tệp lưu. `Project` tách riêng gợi ý ban đầu và tọa độ đã chỉnh. Mở lại nhân vật cho phép khôi phục phông và sửa tiếp. Điểm số, khung webcam, thời gian chơi và nguồn điều khiển không được ghi vào tệp. Đổi chế độ hoặc dựng lại sân khấu bắt đầu lượt chơi mới. Về trang chủ kết thúc phiên hiện tại. Người dùng cần lưu trước nếu muốn giữ thay đổi.

Dữ liệu nhân vật lưu bằng JSON UTF-8 phiên bản `SketchMotion/1`. Ảnh gốc và mặt nạ được mã hóa PNG rồi chuyển sang Base64. Trước khi dựng lại, chương trình kiểm tra định dạng, số kênh, miền ảnh, bảng 15 khớp và sự hợp lệ của hai đầu mỗi xương. Tệp quá 128 MiB hoặc ảnh vượt 50 triệu pixel bị từ chối. Khi lưu, tệp tạm được đổi tên sau khi ghi xong. Người dùng có thể xuất riêng ảnh và tọa độ để phân tích theo [cấu trúc sáu tệp bàn giao](huong_dan_ma_nguon.md#luu).

### 4.3.2. Xử lý mất tín hiệu và giới hạn tính điểm

| Tình huống | Cách xử lý | Kiểm tra |
| --- | --- | --- |
| Ảnh rỗng, toàn trong suốt hoặc mặt nạ quá nhỏ | Yêu cầu chọn lại hoặc tô đủ vùng nhân vật. | [Kiểm thử màn hình](../../tests/editor/test_character_screens.py) và [nhận khớp](../../tests/rigging/test_image_pose.py) |
| Thiếu RTMPose hoặc suy luận không đạt | Dùng hình học, sau đó khung mẫu nếu cần. Màn hình hiện nguồn gợi ý. | [Kiểm thử ảnh tĩnh](../../tests/rigging/test_image_pose.py) |
| Tệp MediaPipe hỏng | Từ chối trước khi mở thiết bị. Trên sân khấu quay về chuột. | [Kiểm thử nguồn webcam](../../tests/stage/test_webcam_preview.py) |
| Điểm nằm ngoài ảnh hoặc độ hiện diện hay khả năng quan sát dưới 0,5 | Loại khỏi xem trước và làm mượt, quên trạng thái lọc của mốc đó. Giữ hướng xương tối đa 10 lượt để hình bớt giật. | [Mất cổ tay](../../tests/motion/test_missing_wrist.py) |
| Mất vai, khuỷu hoặc cổ tay một bên | Bỏ chấm điểm cho tay đó ngay, dù hình hiển thị còn giữ góc cũ. Bên còn đủ dữ liệu vẫn được xét. | [Ánh xạ](../../tests/motion/test_pose_mapping.py) |
| Thiếu ít nhất một hông trong trò né | Vẫn cập nhật ảnh và báo người chơi trở lại khung. Giữ nguyên số bước, vị trí vật, điểm và số lần va chạm. Khi thấy đủ hông thì tiếp tục. | [Kiểm thử mất và nhận lại hông](../../tests/stage/test_webcam_preview.py) |
| Không thu được ảnh 30 lần liên tiếp hoặc gặp lỗi nguồn | Đóng thiết bị và chuyển về chuột. Có thể chọn lại Webcam. Nhận được ảnh nhưng không thấy người là tình huống riêng, không tự đóng thiết bị. | [Kiểm thử phục hồi](../../tests/stage/test_webcam_preview.py) |

## 4.4. Tổng hợp theo yêu cầu chức năng

<a id="bang-48"></a>

**Bảng 4.8. Mức độ đáp ứng các yêu cầu chức năng**

| **Mã** | **Tình trạng** | **Bằng chứng và hạn chế** |
|----|----|----|
| CN01 | Đã cài đặt | Vẽ bằng chuột và nạp ảnh được kiểm thử bằng sự kiện giả lập. Chưa thử với ảnh chụp giấy thật. |
| CN02 | Đạt | KT01 và KT02 trên dữ liệu mẫu (mục 4.2.1). |
| CN03 | Đạt | KT03 và KT06 (mục 4.2.3), gợi ý khớp (mục 4.2.5 và Bảng 4.9), kéo thả khớp kiểm thử bằng sự kiện giả lập. |
| CN04 | Đã chạy mô hình trên mẫu | Nhận đủ 17 mốc xem trước và 12 mốc điều khiển trên ảnh người của Google (Bảng 4.10). Chưa đo với thiết bị thật. |
| CN05 | Đạt trên dữ liệu mô phỏng | KT04 và KT05 (mục 4.2.2 và 4.2.4). |
| CN06 | Đạt về xử lý ảnh | 8,1 ms mỗi khung hình (mục 4.2.6). Chưa đo toàn hệ thống với webcam. |
| CN07 | Đạt | KT07 và chạy tích hợp (mục 4.2.7). |
| CN08 | Đạt | KT08 và chạy tích hợp (mục 4.2.7). |

Trong [lần kiểm tra toàn ứng dụng ngày 22/12/2026](../experiments/2026-12-22/app_review/ket_qua.md), 194 kiểm thử tự động đều đạt khi có đủ mô hình. Trên tám ảnh, 13 lựa chọn phát và 24 thời điểm mỗi lựa chọn, số khung chạm biên giảm từ 84 xuống 0 trên tổng 2.496 khung. Đã thử cả trường hợp nhả cọ trong bảng trợ giúp, mở rồi đóng nhanh danh sách động tác, tệp động tác hỏng và lỗi lưu video khi rời sân khấu. Chưa kiểm chứng với webcam và hình vẽ tay thật.

<a id="ban-giao"></a>

## 4.5. Tái hiện kết quả và bàn giao

### 4.5.1. Trình tự kiểm tra

| Lệnh từ gốc dự án | Nội dung cần xác nhận | Kết quả ghi nhận ngày 22/12/2026 |
| --- | --- | --- |
| `python -m tools.download_models` | Gói đúng phiên bản và mã băm | Ba tệp trọng số khớp mã SHA-256 được ghi trong mã nguồn. |
| `python main.py --check-models` | Khởi tạo riêng từng mô hình, không yêu cầu thiết bị | Tách Mochi khỏi nền trắng, nhận 15 khớp trên Mochi và không phát hiện người trên ảnh đen. |
| `python -m tools.experiments.pose_models --reference` | Tám ảnh nhân vật và ảnh người công khai | [Ảnh đối chiếu](../experiments/2026-12-22/pose_models/khop.png), [số đo](../experiments/2026-12-22/pose_models/sai_so.json). Chỉ tùy chọn `--reference` cần mạng để lấy mẫu Google. |
| `python -m pytest -q` | Ca tính toán, giao diện giả lập và kiểm tra mô hình có điều kiện | Sau khi thêm [điều khiển bằng video](../experiments/2026-12-22/video_motion/ket_qua.md), 248 ca đạt với trọng số. Bản sao không có trọng số đạt 243 ca, bỏ qua 1 ca U²-NetP, 2 ca RTMPose và 2 ca MediaPipe. |
| `python -m tools.build_windows` | Đóng gói từ môi trường riêng có PyInstaller 6.22.3 | EXE kiểm tra được ba mô hình, xuất khung thử ở cả ba chế độ. Đã thử giải nén vào đường dẫn tiếng Việt, xuất dữ liệu và khởi động sân khấu với SDL giả lập. |

Bản chạy Windows được thử với Python 3.12.10, NumPy 2.5.5, OpenCV contrib 5.1.0.95, PyGame 2.6.1, ONNX Runtime 1.32.0 và MediaPipe 1.5.0 trong môi trường đóng gói. Có thể dựng lại theo [hướng dẫn từng bước](huong_dan_ma_nguon.md#dong-goi). Thư viện dựng lại đồ họa `resvg-py` và trình đóng gói PyInstaller chỉ cần cho phần công cụ tương ứng.

### 4.5.2. Đối chiếu theo nhóm thực hiện

| Thành viên | Sản phẩm chính | Ca và minh chứng |
| --- | --- | --- |
| [Nguyễn Quang Vinh](../../tasks/01_Nguyen_Quang_Vinh.md) · 24110385 | Nhập hình, lọc ảnh, tạo và sửa mặt nạ, giao diện, né vật cản. | [KT01, KT02, KT08](../experiments/2026-12-20/mask_and_collision/ket_qua.md), [lưu và mở nhân vật](../experiments/2026-12-22/character_editor/ket_qua.md). |
| [Nguyễn Minh Huân](../../tasks/02_Nguyen_Minh_Huan.md) · 24110220 | Thu nhận tư thế, làm mượt, ánh xạ, xoay và nội suy. | [KT04](../experiments/2026-12-20/arm_rotation/ket_qua.md), [KT05 mô phỏng](../experiments/2026-12-20/wrist_tracking/ket_qua.md), [đối chiếu MediaPipe](#bang-410). |
| [Ung Văn Trí](../../tasks/03_Ung_Van_Tri.md) · 24110361 | Gợi ý khớp, dựng xương, phân vùng, ghép ảnh và đập chuột. | [KT03, KT06](../experiments/2026-12-22/motion_details/ket_qua.md), [KT07](../../tests/games/test_whack_a_mole.py), [khớp ảnh](#bang-49). |

### 4.5.3. Việc cần xác nhận trước khi đánh giá trên người dùng

1. **Webcam vật lý.** Chọn nguồn Webcam, đứng cách máy đủ thấy hai bên hông và cổ tay. Giơ lần lượt từng tay, giữ tay yên, che cổ tay và bước ra ngoài. Đối chiếu đúng bên, mốc biến mất, trò chơi không cộng điểm giả và phục hồi khi quay lại. Đo thời gian toàn vòng lặp riêng với thời gian dựng ảnh ở Bảng 4.7.
2. **Hình vẽ trên giấy.** Chuẩn bị tối thiểu năm hình vẽ tay hoặc ảnh chụp thật. Thử ánh sáng đều và có bóng. So bật, tắt lọc trên cùng hình. Vẽ mặt nạ tham chiếu và đánh dấu khớp độc lập để đo IoU và sai số. Ghi cả số khớp người dùng phải chỉnh.
3. **Tham số thử.** Nhóm cần xác nhận ngưỡng nhận khớp trên hình khác, hệ số lọc, vùng chồng lấn và luật chấm điểm với người chơi. Tham số trong mã mô tả bản chạy ngày 22/12/2026. Không suy rộng kết quả của bot hoặc tốc độ dựng hình thành số liệu sử dụng thực tế.

<a id="phan-5"></a>

# PHẦN 5. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

## 5.1. Kết quả đạt được

SketchMotion chuyển hình vẽ tĩnh thành nhân vật 2D có thể hiệu chỉnh và điều khiển trong hai trò chơi. Đổ nước từ biên giữ được phần áo trắng. Lọc có bảo vệ nét khôi phục chi tiết mảnh trên ảnh thử. Việc dựng ảnh từ các bộ phận gốc hạn chế mờ tích lũy. Khâu tương tác dùng cùng vùng hiển thị với khung hình hiện tại và bỏ qua tay mất dữ liệu khi xét chạm.

## 5.2. Hạn chế

- Đã chạy mô hình trên một ảnh người công khai và các hình mẫu do chương trình tạo. Chưa có số liệu từ webcam vật lý, tập tranh độc lập hoặc ảnh giấy chụp thật (mục 4.2.8).

- Nhánh mặt nạ phù hợp nhất với nhân vật nhìn chính diện, đối xứng và dang tay. RTMPose có thể bỏ sót hoặc đặt sai điểm trên tranh cách điệu, nhất là khi chi bị che hoặc dính vào thân.

- Hệ thống 2D không biểu diễn được chuyển động hướng về phía camera và không che khuất đúng khi tay vắt qua thân.

- Hiệu chỉnh ánh sáng có thể làm giảm độ chính xác với nét chì nhạt khi bóng nhẹ.

- Vùng chồng lấn cố định có thể để lộ mép ghép ở khớp gập mạnh.

- Kết quả của người chơi tự động không thay thế thử nghiệm với người chơi thật.

## 5.3. Hướng phát triển

- Bổ sung thực nghiệm với webcam và hình vẽ tay thật, đo độ rung, độ trễ và tỷ lệ mất điểm mốc.

- Chọn ngưỡng và có hoặc không chia nền sáng tự động theo mức bóng đổ của ảnh.

- Thay đường cắt cứng tại khớp bằng biến dạng lưới tam giác để biên khớp liền mạch hơn.

- Dùng bộ lọc thích ứng tốc độ (như bộ lọc One Euro) thay cho làm mượt hàm mũ cố định để giảm đồng thời độ rung và độ trễ.

- Mở rộng gợi ý khớp cho các tư thế và dáng nhân vật khác.

- Bổ sung thêm trò chơi và đánh giá khả năng sử dụng với người chơi thật.

<a id="tai-lieu"></a>

# TÀI LIỆU THAM KHẢO

<a id="tl-1"></a>

\[1\] Harrison Jesse Smith, Qingyuan Zheng, Yifei Li, Somya Jain và Jessica K. Hodgins (2023). [*A Method for Animating Children's Drawings of the Human Figure*](https://arxiv.org/abs/2303.12741). arXiv, 2303.12741.

<a id="tl-2"></a>

\[2\] OpenCV. [*Geometric Image Transformations*](https://docs.opencv.org/4.x/da/d54/group__imgproc__transform.html). Tài liệu về thay đổi kích thước, biến đổi affine và nội suy.

<a id="tl-3"></a>

\[3\] OpenCV. [*Getting Started with Videos*](https://docs.opencv.org/4.x/dd/d43/tutorial_py_video_display.html). Thu nhận khung hình từ camera.

<a id="tl-4"></a>

\[4\] Pygame. [*pygame.display*](https://www.pygame.org/docs/ref/display.html) và [*pygame.event*](https://www.pygame.org/docs/ref/event.html). Quản lý hiển thị và sự kiện.

<a id="tl-5"></a>

\[5\] World Wide Web Consortium (2025). [*Portable Network Graphics (PNG) Specification*, ấn bản thứ ba](https://www.w3.org/TR/png-3/). Biểu diễn màu và kênh alpha.

<a id="tl-6"></a>

\[6\] OpenCV. [*Smoothing Images*](https://docs.opencv.org/4.x/d4/d13/tutorial_py_filtering.html). Nguyên lý lọc và làm trơn ảnh.

<a id="tl-7"></a>

\[7\] Kris Hauser. [*Robotic Systems*, Chương 5, *Robot Kinematics*](https://motion.cs.illinois.edu/RoboticSystems/Kinematics.html). University of Illinois at Urbana-Champaign.

<a id="tl-8"></a>

\[8\] World Wide Web Consortium. [*Compositing and Blending Level 1*, mục 5.1, *Simple Alpha Compositing*](https://www.w3.org/TR/compositing-1/#simplealphacompositing). Công thức hòa trộn màu và độ đục.

<a id="tl-9"></a>

\[9\] Google AI Edge. [*Pose landmark detection guide for Python*](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker/python). Tài liệu về tác vụ MediaPipe Pose Landmarker, tệp mô hình và hàm detect_for_video.

<a id="tl-10"></a>

\[10\] OpenMMLab. [RTMPose, bảng mô hình Body7 và liên kết ONNX](https://github.com/open-mmlab/mmpose/blob/main/projects/rtmpose/README.md) và [ví dụ ONNX Runtime](https://github.com/open-mmlab/mmpose/blob/main/projects/rtmpose/examples/onnxruntime/main.py). Tham số triển khai được đối chiếu trực tiếp với `pipeline.json` trong gói tải về.

<a id="tl-11"></a>

\[11\] Google AI Edge. [Kiểm thử Pose Landmarker trong MediaPipe](https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/tasks/python/test/vision/pose_landmarker_test.py). Mẫu [pose.jpg](https://storage.googleapis.com/mediapipe-assets/pose.jpg) và [tọa độ tham chiếu](https://storage.googleapis.com/mediapipe-assets/pose_landmarks.pbtxt) dùng ở Bảng 4.10.
