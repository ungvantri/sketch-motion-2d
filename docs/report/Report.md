**BỘ GIÁO DỤC VÀ ĐÀO TẠO**  
**TRƯỜNG ĐẠI HỌC CÔNG NGHỆ KỸ THUẬT TP. HỒ CHÍ MINH (HCM-UTE)**  
**KHOA CÔNG NGHỆ THÔNG TIN**

**ĐỒ ÁN MÔN HỌC XỬ LÝ ẢNH SỐ**

# Ứng dụng xử lý ảnh số trong hoạt họa hình vẽ 2D theo chuyển động người dùng thời gian thực

**Hệ thống SketchMotion**

**Giảng viên hướng dẫn**  
PGS.TS. Hoàng Văn Dũng

**Sinh viên thực hiện – Nhóm 6**

| Họ và tên | MSSV |
| --- | --- |
| Nguyễn Quang Vinh | 24110385 |
| Nguyễn Minh Huân | 24110220 |
| Ung Văn Trí | 24110361 |

*Tp. Hồ Chí Minh, tháng 10 năm 2026*

---

## MỤC LỤC

- [Danh mục viết tắt](#viet-tat) · [Danh mục hình ảnh](#hinh-anh) · [Danh mục bảng](#bang)
- [Phần 1. Mở đầu](#phan-1)
  - [1.1. Phát biểu bài toán](#muc-11)
  - [1.2. Mục đích, yêu cầu cần thực hiện](#muc-12)
    - [1.2.1. Mục đích](#muc-121)
    - [1.2.2. Yêu cầu chức năng](#muc-122)
  - [1.3. Phạm vi và đối tượng](#muc-13)
    - [1.3.1. Phạm vi thực hiện](#muc-131)
    - [1.3.2. Đối tượng](#muc-132)
- [Phần 2. Cơ sở lý thuyết, công cụ và môi trường phát triển](#phan-2)
  - [2.1. Ngôn ngữ, môi trường lập trình và thư viện](#muc-21)
  - [2.2. Phương pháp và kỹ thuật xử lý ảnh sử dụng](#muc-22)
- [Phần 3. Phân tích, thiết kế giải pháp](#phan-3)
  - [3.1. Sơ đồ khối và ý tưởng thuật toán](#muc-31)
  - [3.2. Chi tiết các thuật toán chính](#muc-32)
  - [3.3. Thiết kế giải pháp](#muc-33)
- [Phần 4. Thực nghiệm và đánh giá](#phan-4)
  - [4.1. Cài đặt và cách đánh giá](#muc-41)
  - [4.2. Kết quả thực nghiệm](#muc-42)
  - [4.3. Giao diện và hướng dẫn sử dụng](#muc-43)
  - [4.4. Tổng hợp theo yêu cầu chức năng](#muc-44)
- [Phần 5. Kết luận và hướng phát triển](#phan-5)
  - [5.1. Kết quả đạt được](#muc-51)
  - [5.2. Hạn chế](#muc-52)
  - [5.3. Hướng phát triển](#muc-53)
- [Tài liệu tham khảo](#tai-lieu)

<a id="viet-tat"></a>

## DANH MỤC VIẾT TẮT

| Ký hiệu | Tên đầy đủ | Ý nghĩa trong báo cáo |
| --- | --- | --- |
| 2D | Two-dimensional | Hai chiều, biểu diễn trên mặt phẳng ảnh |
| 3D | Three-dimensional | Ba chiều, có thêm thông tin chiều sâu |
| FPS | Frames per second | Số khung hình mỗi giây |
| FK | Forward Kinematics | Động học thuận, tính vị trí khớp từ gốc, góc và chiều dài xương |
| IK | Inverse Kinematics | Động học nghịch, tính góc xương để cổ tay tới một vị trí cho trước |
| IoU | Intersection over Union | Tỷ lệ giao trên hợp giữa hai vùng, dùng chấm điểm mặt nạ |
| MSSV | Mã số sinh viên | Mã định danh của sinh viên thực hiện |
| OpenCV | Open Source Computer Vision Library | Thư viện xử lý ảnh và thị giác máy tính |
| RGB | Red, Green, Blue | Ba kênh màu đỏ, lục và lam |
| RGBA | Red, Green, Blue, Alpha | Ba kênh màu kèm kênh biểu diễn độ đục |
| VS Code | Visual Studio Code | Môi trường soạn thảo mã nguồn |

<a id="hinh-anh"></a>

## DANH MỤC HÌNH ẢNH

- [Hình 2.1. Phân biệt vùng trắng bên trong nhân vật với nền giấy](#hinh-21)
- [Hình 3.1. Hai nhánh xử lý của SketchMotion](#hinh-31)
- [Hình 3.2. Quan hệ giữa các khớp trên cây xương 2D](#hinh-32)
- [Hình 3.3. Vị trí cổ tay trước và sau khi gập khuỷu tay](#hinh-33)
- [Hình 4.1. Kết quả tách nền khi bóng đổ rất mạnh: ảnh gốc, M1, M2 và M3](#hinh-41)
- [Hình 4.2. Ảnh gốc, xoay một lần từ ảnh gốc và xoay 37 lần liên tiếp](#hinh-42)
- [Hình 4.3. Khuỷu tay phải gập 90° với overlap bằng 0, 3, 6 và 10 điểm ảnh](#hinh-43)
- [Hình 4.4. Màn hình trò chơi đập chuột (trái) và vượt chướng ngại vật (phải)](#hinh-44)

<a id="bang"></a>

## DANH MỤC BẢNG

- [Bảng 1.1. Yêu cầu chức năng và kết quả cần quan sát](#bang-11)
- [Bảng 2.1. Vai trò của công cụ trong hệ thống](#bang-21)
- [Bảng 2.2. Các hệ tọa độ trong quá trình hoạt họa](#bang-22)
- [Bảng 3.1. Ảnh con và các khớp tham chiếu](#bang-31)
- [Bảng 3.2. Dữ liệu trao đổi giữa sáu khâu xử lý](#bang-32)
- [Bảng 3.3. Tình huống kiểm tra thiết kế](#bang-33)
- [Bảng 4.1. Các mô-đun đã cài đặt theo sáu khâu xử lý](#bang-41)
- [Bảng 4.2. IoU giữa mặt nạ và đáp án theo phương pháp tách nền](#bang-42)
- [Bảng 4.3. Độ sắc nét của ảnh sau khi xoay](#bang-43)
- [Bảng 4.4. Ảnh hưởng của vùng chồng lấn giữa các ảnh con](#bang-44)
- [Bảng 4.5. Độ rung và độ trễ theo hệ số làm mượt alpha](#bang-45)
- [Bảng 4.6. Độ lệch hướng cẳng tay khi mất điểm mốc cổ tay](#bang-46)
- [Bảng 4.7. Thời gian xử lý từng khâu](#bang-47)
- [Bảng 4.8. Mức độ đáp ứng các yêu cầu chức năng](#bang-48)

---

<a id="phan-1"></a>

## PHẦN 1. MỞ ĐẦU

<a id="muc-11"></a>

### 1.1. Phát biểu bài toán

Khi người dùng vẽ một nhân vật đang dang tay trên giấy, ảnh chụp lưu lại màu áo, đường viền và tư thế tại thời điểm đó. Muốn nhân vật gập khuỷu tay, người dùng phải xác định phần nào của hình vẽ cần xoay, đặt tâm xoay ở đâu và xử lý phần tiếp giáp với tay áo. Nếu chỉ xoay toàn bộ ảnh, cả nhân vật sẽ nghiêng theo. Nếu cắt riêng cẳng tay rồi xoay quanh tâm ảnh cắt, bàn tay có thể di chuyển đúng hướng nhưng khuỷu tay lại rời khỏi cánh tay trên.

Đây là một trở ngại đối với người biết vẽ nhưng chưa quen dựng xương và thiết lập chuyển động trong phần mềm hoạt họa. Nghiên cứu của Smith và cộng sự (2023) về hoạt họa hình người do trẻ em vẽ cho thấy có thể khai thác mặt nạ và vị trí khớp để chuyển từ hình vẽ sang biểu diễn phục vụ chuyển động [[1]](#tl-1). Với SketchMotion, nhóm tập trung vào tình huống người dùng muốn điều khiển chính nhân vật mình vừa vẽ bằng cử động trước webcam.

Bài toán của đề tài là tạo một chuỗi khung hình từ **một ảnh nhân vật 2D** và **một nguồn chuyển động**. Ảnh có thể được vẽ trực tiếp, tải lên từ tệp ảnh số hoặc chụp từ giấy. Nguồn chuyển động có thể là tư thế của một người trước webcam hoặc một động tác tích hợp sẵn trong ứng dụng. Đầu ra là nhân vật đã đổi tư thế, được ghép lên nền ảo và có thể tương tác với đối tượng trong trò chơi.

Ba khó khăn chính chi phối thiết kế của hệ thống.

1. **Tách đúng hình vẽ khỏi nền.** Vùng áo chưa tô có thể cùng màu với giấy. Quyết định xóa nền cần xét cả vị trí vùng đó so với đường viền nhân vật.
2. **Giữ tỷ lệ riêng của nhân vật.** Người điều khiển và nhân vật có thể có chiều dài tay khác nhau. Khi người dùng gập tay, nhân vật cần thể hiện được góc gập trong khi vẫn giữ chiều dài cẳng tay của hình vẽ.
3. **Giữ chuyển động và hình ảnh ổn định.** Điểm mốc từ webcam có thể dao động hoặc bị che khuất. Trên ảnh kết quả, sai lệch nhỏ ở vai có thể làm cổ tay lệch khỏi mục tiêu. Sai lệch giữa hai ảnh con còn có thể làm lộ nền tại khuỷu tay.

<a id="muc-12"></a>

### 1.2. Mục đích, yêu cầu cần thực hiện

<a id="muc-121"></a>

#### 1.2.1. Mục đích

Đề tài hướng đến việc giúp người dùng đưa một nhân vật tự vẽ vào hoạt động tương tác. Người dùng được xem và sửa kết quả tách nền, điều chỉnh vị trí khớp, sau đó thử chuyển động trước khi tham gia trò chơi. Cách làm bán tự động cho phép người vẽ quyết định những chi tiết khó suy ra từ ảnh, chẳng hạn vị trí khuỷu tay nằm bên trong một tay áo rộng.

Về xử lý ảnh số, nhóm nghiên cứu mối liên hệ giữa phân vùng ảnh, biến đổi hình học, nội suy, biến dạng và tổng hợp ảnh. Mặt nạ quyết định điểm ảnh nào thuộc nhân vật. Cấu trúc xương xác định từng bộ phận dịch chuyển ra sao. Phép biến dạng đưa màu sắc và đường nét đến vị trí mới. Cuối cùng, thứ tự lớp và kênh alpha quyết định phần nào còn nhìn thấy tại vùng chồng lấp.

Hai trò chơi dự kiến tạo ra hai tình huống kiểm tra khác nhau. Trong **đập chuột**, người chơi cần đưa tay nhân vật đến một mục tiêu cụ thể. Trong **vượt chướng ngại vật**, người chơi cần điều khiển vị trí hoặc tư thế của nhân vật để né vật cản. Tình huống thứ nhất giúp quan sát độ ổn định của đầu chi, còn tình huống thứ hai giúp kiểm tra sự phối hợp giữa thân và các chi khi toàn bộ nhân vật di chuyển.

<a id="muc-122"></a>

#### 1.2.2. Yêu cầu chức năng

<a id="bang-11"></a>

**Bảng 1.1. Yêu cầu chức năng và kết quả cần quan sát**

| Mã | Yêu cầu chức năng | Kết quả cần quan sát |
| --- | --- | --- |
| CN01 | Vẽ nhân vật trực tiếp hoặc tải ảnh, kể cả ảnh chụp hình vẽ trên giấy. | Người dùng xem được ảnh đầu vào với đúng tỷ lệ hình vẽ. |
| CN02 | Tiền xử lý, tách nền, tạo mặt nạ và cho phép tô thêm hoặc xóa vùng. | Nền ảo hiện qua vùng đã xóa. Chi tiết được khôi phục lấy đúng màu từ hình vẽ. |
| CN03 | Gợi ý khớp, cho phép kéo thả, phân vùng bộ phận và dựng xương 2D. | Các ảnh con nối đúng tại khớp đã hiệu chỉnh và cùng thuộc cây xương gốc hông. |
| CN04 | Thu video và theo dõi các điểm mốc của một người dùng. | Mỗi khung hình có tọa độ chuẩn hóa và thông tin cho biết điểm mốc nào đủ tin cậy. |
| CN05 | Ánh xạ và làm mượt chuyển động, biến đổi và ghép các ảnh con. | Khi gập tay, cẳng tay đi theo khuỷu, vẫn giữ tỷ lệ và đường nét của hình vẽ. |
| CN06 | Hiển thị nhân vật trên nền ảo theo thời gian thực. | Người dùng quan sát được phản hồi của nhân vật khi thay đổi tư thế. |
| CN07 | Dùng tay nhân vật chạm mục tiêu trong trò chơi đập chuột. | Trò chơi nhận biết lần chạm hợp lệ, cập nhật mục tiêu, điểm số và trạng thái. |
| CN08 | Điều khiển nhân vật né hoặc vượt vật cản bằng cử động cơ thể. | Trò chơi phân biệt va chạm với vượt qua vật cản và cập nhật điểm số, trạng thái tương ứng. |

Động tác tích hợp sẵn cung cấp một cách xem thử nhân vật khi chưa sử dụng webcam. Cùng một động tác có thể được phát lại trước và sau khi chỉnh khớp, giúp người dùng nhận ra thay đổi do vị trí điểm neo.

<a id="muc-13"></a>

### 1.3. Phạm vi và đối tượng

<a id="muc-131"></a>

#### 1.3.1. Phạm vi thực hiện

SketchMotion tập trung vào nhân vật dạng người nhìn chính diện trên mặt phẳng 2D. Điều kiện thuận lợi là hình vẽ có đường bao dễ nhận biết, phần đầu và thân phân biệt được, hai tay và hai chân ít chồng lên nhau. Với ảnh chụp giấy, ánh sáng không đều, bóng đổ và nếp gấp có thể gây nhầm lẫn giữa nét vẽ và nền. Người dùng được phép sửa mặt nạ và vị trí khớp ở bước chuẩn bị.

Ở nhánh webcam, hệ thống theo dõi một người trong mỗi khung hình. Các cử động được xem xét gồm giơ tay, gập khuỷu tay, nghiêng thân và dịch chuyển sang hai bên. Chuyển động hướng thẳng về phía máy ảnh có thể làm hình chiếu cẳng tay ngắn lại dù chiều dài thật không đổi. Vì vậy, đề tài ưu tiên chuyển động quan sát rõ trên mặt phẳng ảnh.

Đề tài giới hạn ở hoạt họa 2D có hiệu chỉnh của người dùng. Việc tái dựng hình thể 3D, mô phỏng vật lý phức tạp và tự động xử lý mọi kiểu hình vẽ nằm ngoài phạm vi nghiên cứu. Khi tay che kín một phần thân trong ảnh gốc, ảnh chỉ cung cấp màu của vùng đang nhìn thấy. Khả năng phục hồi chính xác họa tiết bị che vì thế cũng có giới hạn.

<a id="muc-132"></a>

#### 1.3.2. Đối tượng

- **Đối tượng nghiên cứu** gồm ảnh nhân vật 2D, mặt nạ nhân vật và bộ phận, cấu trúc xương, chuỗi điểm mốc từ webcam cùng các phép biến đổi và tổng hợp ảnh theo thời gian.
- **Đối tượng sử dụng** gồm học sinh, sinh viên, người yêu thích vẽ, người sáng tạo nội dung số và người muốn trải nghiệm điều khiển nhân vật bằng chuyển động cơ thể.

---

<a id="phan-2"></a>

## PHẦN 2. CƠ SỞ LÝ THUYẾT, CÔNG CỤ VÀ MÔI TRƯỜNG PHÁT TRIỂN

<a id="muc-21"></a>

### 2.1. Ngôn ngữ, môi trường lập trình và thư viện

Nhóm định hướng sử dụng Python để tổ chức chương trình thành các mô-đun. Khâu chuẩn bị tạo ra dữ liệu có thể dùng lại trong suốt phiên hoạt họa, gồm ảnh con, vị trí khớp và chiều dài xương. Khâu xử lý theo thời gian thực tiếp nhận tư thế mới, cập nhật phép biến đổi và dựng khung hình. Cách phân chia này giúp tránh lặp lại việc tách nền và phân vùng nhân vật mỗi khi webcam cung cấp một ảnh mới.

<a id="bang-21"></a>

**Bảng 2.1. Vai trò của công cụ trong hệ thống**

| Công cụ | Vai trò | Công việc trong SketchMotion |
| --- | --- | --- |
| Python | Ngôn ngữ lập trình | Tổ chức luồng dữ liệu, tính toán tọa độ, góc và ma trận biến đổi, phối hợp các mô-đun. |
| VS Code | Môi trường phát triển | Soạn thảo, tổ chức mã nguồn và kiểm tra giá trị trung gian khi gỡ lỗi. |
| OpenCV | Xử lý ảnh và thu nhận video | Đọc ảnh, thay đổi kích thước, xử lý mặt nạ, biến đổi hình học và đọc khung hình webcam [[2]](#tl-2), [[3]](#tl-3). |
| PyGame | Hiển thị và tương tác | Tiếp nhận sự kiện, hiển thị khung hình, cập nhật đối tượng và trạng thái trò chơi [[4]](#tl-4). |
| Mô hình nhận diện tư thế có sẵn | Trích xuất dữ liệu điều khiển | Cung cấp các điểm mốc cơ thể và thông tin độ tin cậy để sử dụng trong nhánh webcam. |

Khi trao đổi dữ liệu giữa các mô-đun, cần thống nhất thứ tự kênh màu, khoảng giá trị của alpha và hệ tọa độ. Ví dụ, một ảnh có thể hiển thị đúng hình dạng nhưng bị đổi màu đỏ thành xanh lam nếu nơi đọc và nơi hiển thị hiểu thứ tự kênh khác nhau. Tương tự, dùng tọa độ trong ảnh con như tọa độ màn hình sẽ làm sai tâm xoay dù góc tính được là chính xác.

<a id="muc-22"></a>

### 2.2. Phương pháp và kỹ thuật xử lý ảnh sử dụng

Mục này trình bày các nguyên lý cần thiết để chuyển một ảnh tĩnh thành nhiều tư thế. Các công thức mô tả quan hệ giữa dữ liệu đầu vào và đầu ra. Việc lựa chọn thuật toán cụ thể cho từng khâu và giá trị tham số thuộc bước hiện thực hóa thiết kế.

#### 2.2.1. Biểu diễn ảnh màu, mặt nạ và kênh alpha

Xét ảnh có chiều rộng $W$ và chiều cao $H$. Mỗi vị trí $(x,y)$ chứa một bộ màu $C(x,y)=(R,G,B)$. Khi bổ sung kênh alpha, mỗi điểm ảnh có dạng $(R,G,B,\alpha)$. Trong các công thức của báo cáo, $\alpha$ được chuẩn hóa về đoạn $[0,1]$. Giá trị 0 biểu thị trong suốt hoàn toàn, giá trị 1 biểu thị che phủ hoàn toàn và các giá trị trung gian biểu thị che phủ một phần [[5]](#tl-5).

Mặt nạ nhị phân $M$ mô tả vùng cần giữ. Với ảnh đầu vào có độ đục $\alpha_0$, độ đục sau khi áp dụng mặt nạ là

$$
\alpha(x,y)=\alpha_0(x,y)\,M(x,y),\qquad M(x,y)\in\{0,1\}.
$$

Với ảnh chụp thông thường không có kênh alpha, có thể xem $\alpha_0=1$ trên toàn ảnh. Với hình vẽ đã có vùng trong suốt, biểu thức trên giữ được độ đục ban đầu ở phần người dùng chọn giữ lại. Việc lưu ảnh màu gốc riêng với mặt nạ còn cho phép phục hồi màu khi người dùng tô lại vùng đã xóa nhầm.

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

Dấu `·` biểu diễn màu trắng, `■` là nét vẽ và `+` là nền ảo. Giả sử ô trắng ở giữa là phần áo chưa tô. Ô này và giấy bên ngoài có cùng màu nhưng cần nhận hai giá trị mặt nạ khác nhau. Nếu khoảng trắng lại là khe giữa cánh tay và thân, người dùng cần giữ khe đó trong suốt. Ý nghĩa của vùng ảnh quyết định kết quả hiệu chỉnh.

#### 2.2.2. Chuẩn hóa kích thước, khử nhiễu và hiệu chỉnh độ sáng

Khi thay đổi kích thước, hai trục cần cùng tỷ lệ để tránh làm nhân vật cao hơn hoặc rộng hơn so với hình gốc. Nếu ảnh kích thước $W\times H$ cần nằm trọn trong vùng $W_d\times H_d$ với kích thước lớn nhất có thể, ta chọn tỷ lệ nhỏ hơn giữa hai tỷ lệ theo chiều rộng và chiều cao. Khi đó, hệ số $s$ và tọa độ mới được tính bằng

$$
s=\min\left(\frac{W_d}{W},\frac{H_d}{H}\right),\qquad
(x',y')=(sx+d_x,\;sy+d_y).
$$

Cặp $(d_x,d_y)$ là độ dời khi đặt ảnh đã đổi kích thước vào vùng đích. Ảnh, mặt nạ và các điểm khớp đã có phải dùng cùng phép đổi tọa độ. Chẳng hạn, ảnh $800\times600$ đặt giữa khung $400\times400$ sẽ có kích thước $400\times300$, chừa 50 điểm ảnh ở phía trên và phía dưới. Điểm $(200,100)$ trên ảnh gốc chuyển thành $(100,100)$ trong khung mới.

Đối với ảnh chụp giấy, nhiễu có thể tạo ra các đốm nhỏ rời rạc, còn ánh sáng không đều làm cùng một màu giấy có độ sáng khác nhau giữa các vùng. Khử nhiễu giúp giảm biến động cục bộ trước khi phân vùng. Nếu làm trơn quá mạnh, các nét mảnh như ngón tay hoặc đường viền cổ tay có thể bị mất [[6]](#tl-6). Việc hiệu chỉnh độ sáng cần hỗ trợ nhận biết nền mà vẫn giữ được màu sắc người dùng đã chọn cho nhân vật.

#### 2.2.3. Phân vùng nhân vật và phân vùng bộ phận

Phân vùng nhân vật xác định tập điểm ảnh thuộc hình vẽ. Phân vùng bộ phận tiếp tục xác định nhóm điểm ảnh đi cùng mỗi xương khi nhân vật chuyển động. Ví dụ, đường viền ngoài của tay có thể đã tách khỏi nền chính xác nhưng ranh giới giữa cánh tay trên và cẳng tay vẫn cần vị trí khuỷu tay để xác định.

Gọi $\Omega$ là vùng nhân vật và $\Omega_i$ là vùng của bộ phận thứ $i$ trong tư thế ban đầu. Với mười bộ phận của SketchMotion, các vùng cần thỏa mãn điều kiện bao phủ

$$
\Omega_i\subseteq\Omega,\qquad
\bigcup_{i=1}^{10}\Omega_i=\Omega.
$$

Điều kiện này cho phép hai vùng kề nhau cùng chứa một phần ảnh ở khớp. Nếu cắt sát hai bên khuỷu tay, hai mép cắt có thể tách ra khi xoay. Nếu phần giao quá rộng, họa tiết tay áo có thể xuất hiện hai lần. Vì vậy, cần xem cả tư thế ban đầu lẫn tư thế gập tay khi đánh giá đường phân chia.

#### 2.2.4. Hệ tọa độ và cấu trúc xương 2D

Báo cáo dùng hệ tọa độ ảnh có gốc ở góc trên bên trái, trục $x$ hướng sang phải và trục $y$ hướng xuống dưới. Cùng một vị trí giải phẫu có thể mang nhiều cặp tọa độ tùy theo ảnh đang xét.

<a id="bang-22"></a>

**Bảng 2.2. Các hệ tọa độ trong quá trình hoạt họa**

| Hệ tọa độ | Đơn vị và gốc tham chiếu | Mục đích |
| --- | --- | --- |
| Khung hình webcam | Tọa độ chuẩn hóa theo chiều rộng và chiều cao của khung hình | Lưu điểm mốc của người điều khiển theo thời gian. |
| Ảnh nhân vật | Điểm ảnh tính từ góc trên trái của hình đã chuẩn hóa | Đặt khớp, đo chiều dài xương và xác định vùng cắt ban đầu. |
| Ảnh con | Điểm ảnh tính từ góc trên trái của vùng cắt | Xác định điểm neo dùng để xoay từng bộ phận. |
| Màn hình | Điểm ảnh tính từ góc trên trái của vùng hiển thị | Đặt nhân vật, mục tiêu và vật cản vào cùng không gian tương tác. |

Cây xương lưu quan hệ cha – con giữa các đoạn nối khớp. Khi thân nghiêng, vai thay đổi vị trí và kéo theo cả cánh tay. Khi chỉ gập khuỷu, vai có thể giữ nguyên trong khi cổ tay thay đổi vị trí. Động học thuận (FK) mô tả cách tính lần lượt các vị trí này từ gốc của cây, góc tại khớp và chiều dài của từng đoạn [[7]](#tl-7).

#### 2.2.5. Theo dõi tư thế và làm mượt theo thời gian

Tại thời điểm $t$, một điểm mốc của người dùng được mô tả bằng vị trí chuẩn hóa $(u_t,v_t)$ và độ tin cậy $c_t$. Hai điểm mốc ở hai đầu một đoạn xương cho biết hướng của đoạn đó trên mặt phẳng ảnh. Nếu một điểm bị che khuất, hướng suy ra có thể thay đổi đột ngột dù người dùng đứng yên.

Lọc theo độ tin cậy và làm mượt theo thời gian giải quyết hai vấn đề khác nhau. Lọc xác định phép đo nào có thể dùng để tính tư thế. Làm mượt giảm dao động giữa các phép đo hợp lệ kế tiếp. Làm mượt quá mạnh có thể khiến tay nhân vật đến mục tiêu trễ hơn tay người chơi. Khi chọn phương pháp, cần xét cả độ rung lúc đứng yên và khả năng theo kịp lúc đổi hướng.

#### 2.2.6. Biến đổi hình học và nội suy ảnh

Phép biến đổi affine mô tả việc đưa một điểm $p$ của ảnh con sang vị trí $p'$ trên ảnh đích thông qua ma trận $A$ và vectơ tịnh tiến $b$ theo biểu thức

$$
p'=Ap+b,\qquad
A=
\begin{bmatrix}
a_{11} & a_{12}\\
a_{21} & a_{22}
\end{bmatrix}.
$$

Trong SketchMotion, phần tuyến tính mô tả phép xoay và co giãn nhẹ khi cần. Thành phần tịnh tiến đưa điểm neo về đúng vị trí khớp. Mỗi bộ phận có một phép biến đổi riêng, nhờ đó cẳng tay có thể đổi hướng trong khi thân vẫn đứng yên.

Với $A$ khả nghịch, một điểm đích $p'$ tương ứng với vị trí nguồn $p=A^{-1}(p'-b)$. Tọa độ nguồn thường không nguyên. Nội suy ước lượng giá trị tại vị trí này từ các mẫu trên lưới ảnh [[2]](#tl-2). Chẳng hạn, một vị trí nằm giữa hai điểm ảnh ở mép áo cần xét cả màu và độ đục. Nếu chỉ nội suy màu mà bỏ qua alpha, viền áo có thể mang theo màu của nền đã xóa.

#### 2.2.7. Thứ tự lớp, hòa trộn alpha và làm mềm biên khớp

Thứ tự lớp quyết định bộ phận nào che bộ phận nào khi các ảnh con giao nhau. Với lớp trước có màu $C_s$, độ đục $\alpha_s$ và lớp phía sau có màu $C_b$, độ đục $\alpha_b$, quan hệ giữa màu và độ đục sau khi ghép được mô tả trong tiêu chuẩn W3C [[8]](#tl-8) bằng hai biểu thức

$$
\alpha_o=\alpha_s+(1-\alpha_s)\alpha_b,
$$

$$
\alpha_o C_o=\alpha_s C_s+(1-\alpha_s)\alpha_b C_b.
$$

Khi $\alpha_o>0$, chia vế phải cho $\alpha_o$ để thu được màu $C_o$. Khi cả hai lớp đều trong suốt, điểm kết quả cũng trong suốt. Với nền ảo hoàn toàn đục, công thức màu rút gọn thành $C_o=\alpha_s C_s+(1-\alpha_s)C_b$.

Ví dụ, nếu một kênh màu của tay áo có giá trị 200, nền có giá trị 40 và độ đục của tay áo là $0{,}75$, giá trị ghép theo công thức trên là $0{,}75\times200+0{,}25\times40=160$. Ví dụ dùng cùng thang giá trị màu cho cả hai lớp.

Tại khuỷu tay, làm mềm biên giúp giảm sự thay đổi đột ngột của độ đục ở đường cắt. Biện pháp này chỉ có tác dụng khi ảnh con đã phủ đến vùng cần nối. Nếu giữa hai mảnh tồn tại một khoảng trống, cả hai giá trị alpha tại đó đều bằng 0. Khi ấy cần kiểm tra lại điểm neo hoặc vùng cắt trước khi điều chỉnh độ mềm của biên.

---

<a id="phan-3"></a>

## PHẦN 3. PHÂN TÍCH, THIẾT KẾ GIẢI PHÁP

<a id="muc-31"></a>

### 3.1. Sơ đồ khối / ý tưởng thuật toán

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
  Phân vùng, chỉnh khớp                               │
     và dựng xương 2D                     Động tác    │
             │                             có sẵn ──► ◇ Chọn nguồn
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

Nhánh chuyển động cập nhật theo thời gian. Khi dùng webcam, hệ thống suy ra tư thế từ các điểm mốc. Khi phát động tác tích hợp sẵn, dữ liệu chuyển động có thể đi thẳng đến khâu ánh xạ. Cả hai trường hợp đều sử dụng cùng cấu trúc xương để dựng ảnh nhân vật.

Việc phân nhánh cũng giúp tìm nguyên nhân sai lệch. Nếu cẳng tay rời khỏi khuỷu ở cùng một tư thế khi dùng cả hai nguồn, cần kiểm tra vùng cắt, điểm neo và phép biến đổi. Nếu chỉ đầu vào webcam gây rung khi người dùng đứng yên, cần đối chiếu chuỗi tọa độ trước và sau khi làm mượt.

<a id="muc-32"></a>

### 3.2. Chi tiết các thuật toán chính

Các bước dưới đây mô tả luồng xử lý và các quan hệ hình học đã xác định trong thiết kế. Các ví dụ số dùng để kiểm tra phép tính. Mô hình nhận diện tư thế, phương pháp tách nền, cách gợi ý khớp, bộ lọc thời gian, phương pháp nội suy và các tham số cụ thể sẽ được bổ sung khi nhóm chốt thuật toán.

#### 3.2.1. Từ ảnh đầu vào đến nhân vật RGBA

**Đầu vào** là ảnh vẽ trên ứng dụng hoặc ảnh tải lên. **Đầu ra** là ảnh nhân vật có nền trong suốt và mặt nạ đã được người dùng kiểm tra.

1. Đọc ảnh, xác định kích thước và kiểm tra kênh alpha hiện có. Lưu ảnh màu để đối chiếu khi hiệu chỉnh.
2. Đưa ảnh về kích thước làm việc, giữ tỷ lệ và ghi nhận phép đổi tọa độ. Với ảnh chụp giấy, xử lý nhiễu và chênh lệch ánh sáng nếu cần.
3. Xác định vùng nhân vật và tạo mặt nạ ban đầu. Đối chiếu vùng được giữ với đường viền, khoảng trống giữa hai chân và khe giữa tay với thân.
4. Cho người dùng tô thêm vùng bị thiếu hoặc xóa vùng nền còn sót. Hiển thị lại kết quả trên nền khác màu để các lỗi ở đường viền dễ nhận biết.
5. Áp dụng mặt nạ đã xác nhận lên ảnh màu. Kiểm tra vùng ngoài nhân vật có alpha bằng 0 và vùng bên trong còn đủ các chi tiết cần dùng.

Nếu người dùng sửa mặt nạ sau khi đã chia bộ phận, vùng ảnh con chịu ảnh hưởng cũng cần được xác định lại. Chẳng hạn, khôi phục bàn tay trên ảnh toàn thân sẽ chưa có tác dụng khi hoạt họa nếu ảnh con cẳng tay vẫn kết thúc ở cổ tay.

#### 3.2.2. Phân vùng bộ phận, xác định khớp và dựng cây xương

Hệ thống dựa vào hình học của mặt nạ để gợi ý vị trí đầu, thân và các chi. Người dùng kéo các điểm khớp về vị trí phù hợp với nét vẽ. Ranh giới hai đoạn của cùng một chi cần được xem lại sau khi chỉnh khuỷu tay hoặc đầu gối. Mục đích là để phần ảnh chuyển động theo một xương khớp với phần cơ thể mà xương đó đại diện.

<a id="bang-31"></a>

**Bảng 3.1. Ảnh con và các khớp tham chiếu**

| Bộ phận | Số ảnh con | Điểm neo | Điểm tham chiếu ở đầu kia |
| --- | ---: | --- | --- |
| Thân | 1 | Gốc hông | Vùng cổ |
| Đầu | 1 | Cổ | Điểm đại diện cho đầu |
| Cánh tay trên | 2 | Vai cùng bên | Khuỷu tay cùng bên |
| Cẳng tay | 2 | Khuỷu tay cùng bên | Cổ tay cùng bên |
| Đùi | 2 | Hông cùng bên | Đầu gối cùng bên |
| Cẳng chân | 2 | Đầu gối cùng bên | Cổ chân cùng bên |
| **Tổng cộng** | **10** | | |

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

Gọi $A_i^0$ và $B_i^0$ là hai đầu đoạn xương thứ $i$ trong ảnh nhân vật ban đầu. Nếu góc trên trái của ảnh con là $O_i$ trong cùng hệ tọa độ, chiều dài xương $L_i$ và điểm neo cục bộ $a_i$ được tính bằng

$$
L_i=\sqrt{(B_{ix}^0-A_{ix}^0)^2+(B_{iy}^0-A_{iy}^0)^2},
\qquad a_i=A_i^0-O_i.
$$

Ví dụ, khuỷu tay nằm ở $(160,100)$ và ảnh con cẳng tay bắt đầu tại $(150,90)$. Điểm neo trong ảnh con là $(10,10)$. Dùng trực tiếp $(160,100)$ làm tâm xoay cục bộ sẽ đặt tâm sai vị trí. Nếu hai đầu xương trùng nhau, hướng của xương không xác định và cần hiệu chỉnh khớp trước khi tiếp tục.

#### 3.2.3. Thu nhận và kiểm tra chuỗi điểm mốc

Mỗi khung hình webcam được đưa vào mô hình nhận diện tư thế. Các điểm mốc cần cho chuyển động gồm đầu, vai, khuỷu tay, cổ tay, hông, đầu gối và cổ chân. Hệ thống kiểm tra độ tin cậy, bỏ qua phép đo không đạt yêu cầu rồi làm mượt tọa độ hợp lệ theo thời gian. Đầu ra của bước này là tập điểm mốc chuẩn hóa của một người, kèm trạng thái hợp lệ của từng điểm.

Nếu tọa độ $(u,v)$ được chuẩn hóa riêng theo chiều rộng $W_c$ và chiều cao $H_c$ của ảnh webcam, vectơ giữa hai điểm $A$ và $B$ trong cùng đơn vị điểm ảnh là

$$
\mathbf{v}_{AB}=\big(W_c(u_B-u_A),\;H_c(v_B-v_A)\big).
$$

Xét khung hình $640\times480$ và hai điểm có độ chênh tọa độ chuẩn hóa đều bằng $0{,}1$. Vectơ sau quy đổi là $(64,48)$, tạo góc xấp xỉ $36{,}87^\circ$ so với chiều dương trục $x$. Tính trực tiếp trên hai độ chênh chuẩn hóa sẽ cho $45^\circ$. Sai khác này xuất phát từ tỷ lệ khung hình và có thể làm hướng cẳng tay bị lệch.

Khi cổ tay bị che, có thể vẫn quan sát được vai và khuỷu tay. Khi đó đoạn vai – khuỷu còn đủ dữ liệu, còn đoạn khuỷu – cổ tay thiếu một đầu mút. Cần phân biệt trạng thái thiếu dữ liệu với tọa độ $(0,0)$ hợp lệ ở góc ảnh để tránh tạo chuyển động giả về góc màn hình.

#### 3.2.4. Ánh xạ góc và tính vị trí khớp bằng động học thuận

Với vectơ hợp lệ $\mathbf{v}_{AB}=(\Delta x,\Delta y)$ có độ dài khác 0, hướng của đoạn xương người điều khiển trong mặt phẳng ảnh là

$$
\beta_{AB}=\operatorname{atan2}(\Delta y,\Delta x).
$$

Hàm $\operatorname{atan2}$ sử dụng dấu của cả hai thành phần để xác định góc phần tư. Theo quy ước trục $y$ hướng xuống, chiều góc dương trên màn hình là chiều kim đồng hồ. Khi so sánh hai hướng, cần xét tính tuần hoàn của góc. Chẳng hạn, từ $179^\circ$ sang $-179^\circ$ chỉ cách nhau $2^\circ$ theo cung ngắn.

Đối với khuỷu tay, hướng của cẳng tay cần được xét trong quan hệ với hướng của cánh tay trên. Nếu người dùng nâng cả cánh tay trong khi giữ thẳng khuỷu, hai đoạn cùng xoay nhưng độ gập tại khuỷu gần như không đổi. Hệ thống ánh xạ chuyển động đó sang khớp tương ứng của nhân vật, có xét tư thế ban đầu và giới hạn góc cho phép.

Gọi $\varphi_i$ là góc tương đối của xương con sau ánh xạ và $\theta_i$ là góc tuyệt đối của xương đó trên màn hình. Với đoạn xương có cha, các đại lượng cần thỏa mãn

$$
\varphi_{i,\min}\leq\varphi_i\leq\varphi_{i,\max},
\qquad \theta_i=\theta_{\mathrm{cha}(i)}+\varphi_i.
$$

Từ vị trí gốc hông, hệ thống cập nhật thân và các điểm neo của hai vai, hai hông, sau đó lần lượt tính đến các khớp xa hơn. Khi chiều dài xương được giữ nguyên, động học thuận [[7]](#tl-7) cho phép xác định điểm cuối $B_i$ từ điểm đầu $A_i$ theo công thức

$$
B_i=A_i+L_i
\begin{bmatrix}
\cos\theta_i\\
\sin\theta_i
\end{bmatrix}.
$$

Điểm cuối của cánh tay trên trở thành điểm đầu của cẳng tay. Nhờ dùng chung vị trí khuỷu, hai đoạn xương luôn nối nhau về mặt hình học. Để nhân vật có thể dịch chuyển sang hai bên, khâu ánh xạ còn phải cập nhật vị trí gốc trên màn hình theo chuyển động của người dùng. Nếu chỉ cập nhật góc, nhân vật có thể nghiêng thân nhưng vẫn đứng nguyên tại một vị trí.

**Ví dụ tính vị trí cổ tay.** Giả sử sau khi cập nhật thân, vai ở $S=(100,100)$, cánh tay trên dài 60 điểm ảnh và nằm ngang sang phải. Khi đó khuỷu tay là $E=(160,100)$. Cẳng tay dài 40 điểm ảnh, lúc đầu cùng hướng với cánh tay trên nên cổ tay ở $W_0=(200,100)$. Khi gập cẳng tay hướng lên trên với góc tuyệt đối $-90^\circ$, ta được

$$
W_1=(160,100)+40(0,-1)=(160,60).
$$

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

Đoạn chấm biểu diễn vị trí cẳng tay ban đầu. Sau khi gập, khoảng cách từ khuỷu đến cổ tay vẫn là 40 điểm ảnh. Tọa độ $W_1$ là một mốc để đối chiếu với vị trí tay trên ảnh đã ghép và trong trò chơi.

#### 3.2.5. Biến dạng ảnh con quanh điểm neo và tổng hợp khung hình

Gọi $\theta_i^0$ là hướng ban đầu của xương trên hình vẽ, $\theta_i$ là hướng đích và $\delta_i=\theta_i-\theta_i^0$ là góc cần xoay ảnh con. Dùng độ chênh hướng giúp tránh xoay thêm một lần phần góc đã có sẵn trong hình vẽ. Ma trận xoay trong hệ tọa độ đã quy ước là

$$
R(\delta_i)=
\begin{bmatrix}
\cos\delta_i & -\sin\delta_i\\
\sin\delta_i & \cos\delta_i
\end{bmatrix}.
$$

Với $p$ là điểm trong ảnh con, $a_i$ là điểm neo cục bộ, $A_i$ là khớp đích trên màn hình và $S_i$ là ma trận tỷ lệ, phép biến đổi có dạng

$$
p'=A_i+R(\delta_i)S_i(p-a_i).
$$

Trước hết, hệ thống đưa điểm neo về gốc cục bộ. Sau khi co giãn nhẹ nếu cần và xoay ảnh, hệ thống đưa điểm neo đến khớp đích. Khi giữ nguyên kích thước, $S_i$ là ma trận đơn vị. Nếu có co giãn dọc xương, cần kiểm tra đầu mút ảnh con vẫn khớp với vị trí mà FK tính được.

Thay $p=a_i$ vào công thức luôn thu được $p'=A_i$. Đây là điều kiện kiểm tra tâm xoay. Trong ví dụ ở Hình 3.3, điểm neo cục bộ là $(10,10)$, cổ tay cục bộ ở $(50,10)$. Sau khi trừ điểm neo, vectơ còn lại là $(40,0)$. Xoay $-90^\circ$ được $(0,-40)$. Cộng vị trí khuỷu tay $(160,100)$ cho kết quả $(160,60)$, trùng với kết quả động học thuận.

Khi dựng ảnh, hệ thống lấy mẫu màu và alpha của từng ảnh con theo phép biến đổi tương ứng, xử lý vùng tiếp giáp rồi ghép các lớp theo thứ tự che khuất. Ảnh con ở tư thế gốc là nguồn lấy mẫu cho mỗi khung hình. Việc dùng lại ảnh gốc giúp tránh tích lũy sai số nội suy nếu cùng một cánh tay liên tục xoay đi rồi xoay về.

#### 3.2.6. Liên kết chuyển động với hai trò chơi

**Đập chuột.** Vùng tay dùng để xét chạm phải đi theo ảnh bàn tay sau biến đổi. Nếu hình vẽ có bàn tay nhô ra khỏi cổ tay, chỉ dùng điểm cổ tay có thể bỏ sót trường hợp đầu ngón tay đã chạm mục tiêu. Vị trí sử dụng để xét chạm và hình ảnh người chơi nhìn thấy phải thuộc cùng một khung hình. Trò chơi cần phân biệt lần chạm mới với việc tay tiếp tục nằm trên cùng mục tiêu.

**Vượt chướng ngại vật.** Khi nhân vật dịch chuyển, vùng tương tác cần cập nhật cả độ dời gốc hông lẫn tư thế các bộ phận liên quan. Nếu hình nhân vật đã tránh sang một bên nhưng vùng va chạm vẫn ở vị trí ban đầu, kết quả tính điểm sẽ khác với diễn biến trên màn hình. Cử động điều khiển, hình dạng vùng va chạm và quy tắc tính điểm chi tiết phụ thuộc vào thiết kế của từng trò chơi.

**Mã giả mô tả luồng xử lý chung**

```text
Chuẩn bị nhân vật
    Nhận hình vẽ và chuẩn hóa ảnh
    Tách nền, hiển thị mặt nạ và nhận hiệu chỉnh
    Phân vùng sơ bộ, gợi ý khớp và nhận hiệu chỉnh
    Cập nhật ảnh con RGBA, điểm neo, chiều dài và quan hệ giữa các xương

Trong mỗi lần cập nhật
    Tiếp nhận sự kiện của ứng dụng
    Nếu dùng webcam
        Đọc khung hình và nhận diện tư thế của một người
        Kiểm tra độ tin cậy, làm mượt các điểm mốc hợp lệ
    Nếu dùng động tác có sẵn
        Đọc tư thế ứng với thời điểm hiện tại
    Xác định các đoạn xương có đủ dữ liệu để ánh xạ
    Cập nhật gốc hông, ánh xạ và giới hạn góc từng xương
    Tính vị trí khớp theo thứ tự từ gốc đến các nhánh
    Biến đổi ảnh con gốc theo vị trí khớp và hướng xương mới
    Xử lý biên khớp, ghép các lớp nhân vật lên nền ảo
    Nếu đang chơi
        Kiểm tra tương tác, cập nhật điểm và trạng thái trò chơi
    Hiển thị khung hình cùng trạng thái tương ứng
```

<a id="muc-33"></a>

### 3.3. Thiết kế giải pháp

Thiết kế gồm sáu khâu. Hai khâu đầu chuẩn bị nhân vật, khâu thứ ba cung cấp chuyển động từ webcam, ba khâu còn lại cập nhật và hiển thị nhân vật. Dữ liệu dùng chung giữa các khâu được mô tả trong Bảng 3.2.

<a id="bang-32"></a>

**Bảng 3.2. Dữ liệu trao đổi giữa sáu khâu xử lý**

| Khâu | Đầu vào | Đầu ra cần bàn giao |
| --- | --- | --- |
| 1. Nhập liệu và tiền xử lý | Ảnh vẽ trực tiếp hoặc ảnh tải lên, thao tác tô và xóa | Ảnh RGBA nền trong suốt, mặt nạ đã sửa và thông tin đổi tọa độ. |
| 2. Phân vùng và dựng xương | Ảnh RGBA, mặt nạ, các khớp đã hiệu chỉnh | Cây xương gốc hông cùng ảnh con RGBA, điểm neo, hướng ban đầu và chiều dài từng xương. |
| 3. Thu nhận và theo dõi | Khung hình webcam theo thời gian | Các mốc chuẩn hóa của một người, độ tin cậy, trạng thái hợp lệ và thời điểm đo. |
| 4. Ánh xạ chuyển động | Cây xương và tư thế từ webcam hoặc động tác có sẵn | Vị trí gốc, góc đã giới hạn và tọa độ khớp của nhân vật tại thời điểm hiện tại. |
| 5. Biến dạng và tổng hợp | Ảnh con gốc, tư thế đích, thứ tự lớp và nền ảo | Khung hình đã ghép và thông tin vị trí của các bộ phận sau biến đổi. |
| 6. Trò chơi và hiển thị | Khung hình, vị trí tương tác, mục tiêu hoặc vật cản, trạng thái trò chơi | Hình ảnh hiển thị, sự kiện tương tác, điểm số và trạng thái được cập nhật. |

#### 3.3.1. Nhập liệu và tiền xử lý

Người dùng có thể bắt đầu từ vùng vẽ hoặc mở một ảnh có sẵn. Với hình vẽ đã có nền trong suốt đúng yêu cầu, khâu nhập liệu cần bảo toàn vùng trong suốt đó. Với ảnh chụp, người dùng cần quan sát được cả ảnh gốc và kết quả tách nền để nhận ra bóng giấy còn sót hoặc phần nét vẽ bị mất.

Khi ảnh xem trước có tỷ lệ khác ảnh làm việc, vị trí con trỏ cần được quy đổi về tọa độ ảnh trước khi tô hoặc xóa. Với phép đổi ở mục 2.2.2, điểm trên màn hình $(x',y')$ tương ứng với $((x'-d_x)/s,(y'-d_y)/s)$ trên ảnh gốc. Điểm thuộc phần lề ngoài ảnh không được làm thay đổi mặt nạ.

#### 3.3.2. Phân vùng bộ phận và dựng xương 2D

Trên ảnh đã tách nền, người dùng cần nhìn thấy đồng thời đường viền nhân vật và các khớp được gợi ý. Khi kéo khuỷu tay, hệ thống cần cập nhật cả chiều dài cánh tay trên, chiều dài cẳng tay và vị trí điểm neo trong ảnh con liên quan. Nếu chỉ di chuyển ký hiệu khớp trên màn hình, nhân vật sẽ tiếp tục xoay quanh vị trí cũ.

Trước khi chuyển sang hoạt họa, có thể ghép lại mười ảnh con ở tư thế ban đầu và đối chiếu với ảnh RGBA đã xác nhận. Vệt thiếu màu cho thấy vùng ảnh chưa được bao phủ. Họa tiết xuất hiện hai lần cho thấy cần kiểm tra vùng giao hoặc thứ tự lớp. Khi ghép đúng ở tư thế ban đầu nhưng hở lúc gập tay, cần xem lại vùng tiếp giáp quanh khớp.

#### 3.3.3. Thu nhận và theo dõi chuyển động

Khâu thu nhận gắn từng tập điểm mốc với khung hình và thời điểm tương ứng. Điều này giúp tránh tính hướng cẳng tay từ khuỷu của khung hình hiện tại và cổ tay của một khung hình khác. Trạng thái không nhận diện được người cũng cần được phân biệt với trạng thái chỉ mất một vài điểm mốc.

Khi một điểm mốc không đủ tin cậy, khâu theo dõi chuyển thông tin này đến khâu ánh xạ. Nhờ đó, phần xử lý tương tác có thể nhận biết trường hợp dữ liệu tay bị thiếu và tránh ghi nhận một lần chạm do tọa độ sai.

#### 3.3.4. Ánh xạ chuyển động

Khâu ánh xạ ghép từng đoạn của người với đoạn tương ứng trên hình vẽ theo tên bộ phận và bên trái, phải. Khi người điều khiển có cẳng tay dài hơn nhân vật, chuyển động tay vẫn được truyền qua hướng xương. Độ dài dùng để dựng lại tư thế lấy từ hình vẽ ở khâu 2. Gốc hông mang phần dịch chuyển chung của nhân vật, còn các góc khớp mô tả thay đổi tư thế.

Cần thống nhất quy ước trái, phải giữa ảnh webcam, ảnh xem trước và nhân vật. Có thể kiểm tra bằng cách chỉ giơ một tay, sau đó chỉ dịch người sang một bên. Hai thao tác này giúp phân biệt lỗi ghép nhầm xương với lỗi đổi chiều tọa độ màn hình.

#### 3.3.5. Biến dạng và tổng hợp ảnh

Với mỗi bộ phận, khâu dựng ảnh nhận vị trí neo và hướng xương đích, thiết lập ma trận biến đổi rồi lấy mẫu từ ảnh con gốc. Các điểm nằm ngoài phần có hình của ảnh con cần trong suốt để hình chữ nhật bao quanh ảnh không che nền hoặc các bộ phận khác.

Khâu tổng hợp đặt từng ảnh con theo thứ tự lớp, làm mềm biên tại vùng nối và hòa trộn alpha. Khi cánh tay đi qua trước ngực, phần áo phía sau phải được che theo đúng vùng tay. Khi tay rời đi, họa tiết áo đã có trong ảnh thân phải hiện lại. Vị trí khớp và vùng ảnh sau biến đổi được chuyển cùng khung hình cho khâu tương tác.

#### 3.3.6. Trò chơi và hiển thị

PyGame tiếp nhận sự kiện và hiển thị kết quả đã ghép. Trong chế độ xem thử, người dùng quan sát tư thế và đường nối giữa các bộ phận. Trong chế độ chơi, chương trình còn cập nhật mục tiêu hoặc vật cản, kiểm tra tương tác và hiển thị điểm số cùng trạng thái của lượt chơi.

Ở trò chơi đập chuột, dữ liệu cần đối chiếu là vị trí tay và mục tiêu đang xuất hiện. Ở trò chơi vượt chướng ngại vật, dữ liệu cần đối chiếu là vùng nhân vật và vị trí vật cản. Cả hai sử dụng tọa độ màn hình sau khi nhân vật đã được đặt lên nền ảo. Nhờ vậy, khi người dùng đổi hình vẽ, phần xử lý trò chơi vẫn có thể nhận dữ liệu từ cùng một khâu dựng ảnh.

#### 3.3.7. Kiểm tra tính nhất quán của thiết kế

Bảng 3.3 nêu các tình huống dự kiến dùng để kiểm tra từng khâu khi triển khai. Các kết quả trong bảng là tiêu chí cần đạt, chưa phải số liệu thực nghiệm.

<a id="bang-33"></a>

**Bảng 3.3. Tình huống kiểm tra thiết kế**

| Tình huống | Kết quả mong đợi | Khâu cần kiểm tra nếu sai |
| --- | --- | --- |
| Đặt hình vẽ có áo trắng trên nền ảo tối. | Phần áo còn nguyên, bên ngoài nhân vật và khe giữa hai chân hiện nền ảo. | Tách nền, mặt nạ và alpha. |
| Tô lại đầu ngón tay bị xóa khi ảnh xem trước đã thu nhỏ. | Phần được khôi phục trùng vị trí con trỏ và còn xuất hiện khi tay chuyển động. | Đổi tọa độ, cập nhật mặt nạ và ảnh con. |
| Ghép các bộ phận ở tư thế gốc. | Hình dáng, màu sắc và họa tiết khớp với ảnh đã tách nền. | Phân vùng, vị trí cắt và thứ tự lớp. |
| Gập khuỷu theo ví dụ ở Hình 3.3. | Khuỷu ở $(160,100)$, cổ tay đến $(160,60)$ và cẳng tay vẫn dài 40 điểm ảnh. | FK, góc xoay và điểm neo cục bộ. |
| Giữ yên người rồi che một cổ tay. | Tay không đột ngột nhảy về góc ảnh và không sinh lần chạm giả. | Độ tin cậy, dữ liệu thiếu và làm mượt. |
| Phát lại cùng một động tác sau khi chỉnh khuỷu. | Cẳng tay xoay quanh khớp mới và không để lộ nền ở vùng nối. | Dữ liệu xương, độ phủ và biên khớp. |
| Đưa tay đến mục tiêu rồi giữ tay tại đó. | Lần chạm hợp lệ được ghi nhận, điểm không tự tăng lặp lại cho cùng lần chạm. | Đồng bộ tọa độ tay, mục tiêu và trạng thái. |
| Dịch người sang bên để né một vật cản. | Vùng xét va chạm đi cùng nhân vật, kết quả phù hợp với vị trí đang hiển thị. | Dịch chuyển gốc, cập nhật vùng tương tác và hiển thị. |

Ba phép đối chiếu giúp phân biệt lỗi ở các khâu. Đầu tiên, ghép lại tư thế gốc để kiểm tra phân vùng. Tiếp theo, phát một chuyển động có sẵn để kiểm tra xương và phép biến dạng. Cuối cùng, dùng webcam để quan sát ảnh hưởng của chất lượng điểm mốc đến chuyển động và tương tác. Trình tự này giúp tìm đúng nguyên nhân khi hình ảnh hoặc điểm số chưa khớp với thao tác của người dùng.

---

<a id="phan-4"></a>

## PHẦN 4. THỰC NGHIỆM VÀ ĐÁNH GIÁ

<a id="muc-41"></a>

### 4.1. Cài đặt và cách đánh giá

#### 4.1.1. Cài đặt hệ thống

SketchMotion được cài đặt bằng Python với NumPy, OpenCV và PyGame. Phần nhận diện tư thế dùng tác vụ Pose Landmarker của MediaPipe [[9]](#tl-9), chạy trên khung hình webcam và trả về 33 điểm mốc kèm độ tin cậy. Mã nguồn được tổ chức theo sáu khâu ở mục 3.3 như Bảng 4.1. Ý tưởng tách nền (coi nét vẽ như bức tường rồi đổ nước từ góc ảnh), ma trận biến đổi quanh điểm neo, động học thuận và nghịch, làm mượt, hòa trộn alpha và thứ tự lớp do nhóm tự cài đặt. Ngưỡng Otsu, đổ nước (`floodFill`), lọc và `warpAffine` dùng hàm của OpenCV; riêng ánh xạ ngược với nội suy song tuyến tính được nhóm viết lại bằng NumPy để đối chiếu và giải thích.

<a id="bang-41"></a>

**Bảng 4.1. Các mô-đun đã cài đặt theo sáu khâu xử lý**

| Khâu | Mô-đun chính | Nội dung cài đặt |
| --- | --- | --- |
| Nhập liệu và tiền xử lý | `preprocessing/`, `ui/editor.py`, `ui/screens.py` | Đọc ảnh, đổi kích thước giữ tỷ lệ, lọc trung vị, chia nền sáng, tách nền bằng Otsu và đổ nước, vẽ nhân vật và tô hoặc xóa mặt nạ bằng chuột. |
| Phân vùng và dựng xương | `rigging/auto_joints.py`, `skeleton.py`, `parts.py` | Gợi ý 15 khớp từ hình dạng mặt nạ, cây xương 10 xương, cắt 10 ảnh con có vùng chồng lấn và biên mềm. |
| Theo dõi chuyển động | `motion/tracking.py` | Đọc webcam, lật gương điểm mốc, làm mượt hàm mũ, bỏ điểm mốc kém tin cậy. |
| Ánh xạ chuyển động | `motion/kinematics.py`, `mapping.py` | Góc xương bằng `atan2`, giới hạn góc khuỷu và độ nghiêng thân, giữ góc cũ khi mất dữ liệu ngắn, động học thuận, động học nghịch cho điều khiển bằng chuột. |
| Biến dạng và tổng hợp | `warping/`, `compositing/` | Biến đổi affine quanh điểm neo chỉ trong hộp bao ảnh con, hòa trộn alpha theo thứ tự lớp. Có thêm bản ánh xạ ngược viết tay để đối chiếu với `warpAffine`. |
| Trò chơi và hiển thị | `games/`, `ui/display.py`, `app.py`, `main.py` | Hai trò chơi, vòng lặp thời gian thực, ba nguồn điều khiển (chuột, động tác mẫu, webcam) và người chơi tự động để kiểm thử. |

#### 4.1.2. Dữ liệu và chỉ số đánh giá

Các thực nghiệm trong mục 4.2 dùng **nhân vật mẫu do mã nguồn tự vẽ** (ảnh 400 × 500 điểm ảnh, áo trắng trên giấy trắng, đủ 15 khớp) vì có đáp án chuẩn để chấm điểm. Ảnh chụp giấy được **mô phỏng** bằng bóng đổ chéo cộng nhiễu Gaussian có độ lệch chuẩn 8 mức xám. Nét bút chì nhạt được mô phỏng bằng mực màu xám 110/255. Điểm mốc webcam trong thực nghiệm làm mượt cũng là **dữ liệu mô phỏng**. Các chỉ số gồm: IoU giữa mặt nạ và đáp án (1,0 là trùng khớp), sai số vị trí tính bằng điểm ảnh, phương sai của ảnh Laplacian làm thước đo độ sắc nét, và thời gian xử lý một khung hình. Thời gian đo trên máy một luồng Intel Xeon 2,1 GHz, nên máy của nhóm có thể cho kết quả khác. Mọi số liệu tái hiện được bằng `python -m tools.run_experiments`, chi tiết từng lần chạy nằm trong `docs/experiments/`.

<a id="muc-42"></a>

### 4.2. Kết quả thực nghiệm

#### 4.2.1. Tách nền và giữ vùng áo trắng (KT01)

Ba phương pháp được so sánh trên bốn bộ dữ liệu, mỗi bộ năm ảnh với nhiễu khác nhau. M1 coi mọi điểm ảnh khác màu giấy là nhân vật. M2 dùng ngưỡng Otsu tìm nét vẽ rồi đổ nước từ góc ảnh như mục 3.2.1. M3 thêm lọc trung vị và chia ảnh cho nền sáng ước lượng trước khi làm như M2.

<a id="bang-42"></a>

**Bảng 4.2. IoU giữa mặt nạ và đáp án theo phương pháp tách nền**

| Bộ dữ liệu | M1 | M2 | M3 |
| --- | --- | --- | --- |
| Ảnh sạch, mực đậm | 0,773 | 0,999 | 0,999 |
| Ảnh chụp có bóng đổ + nhiễu, mực đậm | 0,210 | 0,999 | 0,999 |
| Ảnh chụp có bóng đổ + nhiễu, bút chì nhạt | 0,210 | 0,999 | 0,968 |
| Bóng đổ rất mạnh (tối còn 40%) + nhiễu, bút chì nhạt | 0,194 | 0,052 | 0,968 |

Kết quả cho thấy ba điều. Thứ nhất, đổ nước từ biên là yếu tố quyết định để giữ áo trắng: M1 làm mất toàn bộ phần áo trên ảnh sạch (tỷ lệ áo còn lại 0%, IoU 0,773) và không phân biệt được nền với bóng đổ. Thứ hai, với bóng đổ nhẹ, M2 và M3 gần như ngang nhau, thậm chí M3 kém M2 0,031 ở bút chì nhạt vì nét mảnh bị mất khi chia nền sáng. Thứ ba, khi bóng đổ tối hơn cả nét bút chì, M2 thất bại (IoU 0,052, chỉ còn 60% áo) còn M3 khôi phục lại IoU 0,968. Vì vậy bước tiền xử lý nên là tùy chọn, bật khi ảnh chụp có bóng nặng.

<a id="hinh-41"></a>

![Kết quả tách nền khi bóng đổ rất mạnh: ảnh gốc, M1, M2 và M3](../experiments/2026-12-19_KT01_kiem-thu-tu-dong/so_sanh_tach_nen.png)

**Hình 4.1. Kết quả tách nền khi bóng đổ rất mạnh: ảnh gốc, M1, M2 và M3**

#### 4.2.2. Biến dạng ảnh con quanh điểm neo (KT04)

Để kiểm tra phép biến đổi ở mục 3.2.5, một ảnh con tổng hợp có chấm đỏ đánh dấu cổ tay được xoay quanh điểm neo ở 25 góc từ −180° đến 180°. Vị trí chấm đỏ tìm lại từ ảnh kết quả so với vị trí tính bằng động học thuận cho sai số lớn nhất 0,30 điểm ảnh, trung bình 0,14 điểm ảnh. Hàm ánh xạ ngược với nội suy song tuyến tính do nhóm tự cài đặt cho kết quả khác `cv2.warpAffine` tối đa một mức xám ở vùng bên trong ảnh.

Thực nghiệm thứ hai kiểm tra lý do luôn biến dạng từ ảnh gốc. Xoay tổng cộng 37° theo hai cách: một lần từ ảnh gốc, và 37 lần xoay 1° liên tiếp, mỗi lần lấy mẫu lại từ ảnh vừa tạo.

<a id="bang-43"></a>

**Bảng 4.3. Độ sắc nét của ảnh sau khi xoay**

| Ảnh | Độ sắc nét (phương sai Laplacian) |
| --- | --- |
| Ảnh gốc | 1893 |
| Xoay một lần từ ảnh gốc | 1202 |
| Xoay 37 lần liên tiếp | 12 |

Mỗi lần nội suy song tuyến tính làm mờ ảnh một chút, nên sau 37 lần chỉ còn 1,0% độ sắc nét của cách xoay một lần. Trong hoạt họa, nếu khung hình sau được tạo từ khung hình trước thì nhân vật sẽ mờ dần. Thiết kế của SketchMotion luôn lấy ảnh con gốc làm nguồn nên không gặp hiện tượng này.

<a id="hinh-42"></a>

![Ảnh gốc, xoay một lần từ ảnh gốc và xoay 37 lần liên tiếp](../experiments/2026-12-19_KT04_kiem-thu-tu-dong/xoay_lien_tiep.png)

**Hình 4.2. Ảnh gốc, xoay một lần từ ảnh gốc và xoay 37 lần liên tiếp**

#### 4.2.3. Ghép lớp tại khớp (KT03 và KT06)

Tham số `overlap` là số điểm ảnh vùng cắt kéo dài qua khớp để hai ảnh con chồng nhau. Bảng 4.4 cho thấy ảnh hưởng của nó, đo ở tư thế gốc (so với ảnh toàn thân) và khi gập cẳng tay phải lên 90° (so với hình đáp án của cánh tay).

<a id="bang-44"></a>

**Bảng 4.4. Ảnh hưởng của vùng chồng lấn giữa các ảnh con**

| overlap (điểm ảnh) | Sai khác ở tư thế gốc (mức xám) | Điểm ảnh hở nền tại khuỷu | IoU của cánh tay khi gập 90° |
| --- | --- | --- | --- |
| 0 | 5,21 | 0 | 0,815 |
| 3 | 1,77 | 0 | 0,875 |
| 6 | 0,29 | 0 | 0,773 |
| 10 | 0,00 | 0 | 0,730 |

Không đo được điểm ảnh hở nền tại khuỷu ở cả bốn giá trị, nhưng phép đo chỉ ở một góc gập và một khớp nên chưa thể kết luận chung. Hai chỉ số còn lại đi ngược chiều nhau. Overlap lớn làm tư thế gốc gần như trùng ảnh gốc (0,001 mức xám), vì overlap nhỏ khiến hai biên cắt mềm chồng nhau tạo vệt mờ. Tuy nhiên khi gập, overlap lớn để lại đoạn thừa phía sau khuỷu nên hình dạng tay kém hơn (0,730 so với 0,875 ở overlap 3). Nhóm chọn **overlap = 3** làm giá trị mặc định vì cho hình dạng tay tốt nhất và sai khác ở tư thế gốc (1,77 mức xám) vẫn nhỏ.

<a id="hinh-43"></a>

![Khuỷu tay phải gập 90° với overlap bằng 0, 3, 6 và 10 điểm ảnh](../experiments/2026-12-19_KT03_KT06_kiem-thu-tu-dong/khuyu_gap_90_do.png)

**Hình 4.3. Khuỷu tay phải gập 90° với overlap bằng 0, 3, 6 và 10 điểm ảnh**

#### 4.2.4. Làm mượt và xử lý mất điểm mốc (KT05)

Do chưa thu được dữ liệu từ webcam thật, phần này dùng điểm mốc mô phỏng. Một điểm đứng yên với nhiễu Gaussian độ lệch chuẩn 0,01 (tương đương 6,4 điểm ảnh trên khung hình rộng 640) được làm mượt với các hệ số alpha khác nhau. Độ trễ đo bằng số khung hình để đạt 90% bước nhảy 64 điểm ảnh.

<a id="bang-45"></a>

**Bảng 4.5. Độ rung và độ trễ theo hệ số làm mượt alpha**

| alpha | Độ rung (điểm ảnh) | Độ trễ (khung hình) | Độ trễ ở 30 khung/giây (ms) |
| --- | --- | --- | --- |
| 0,2 | 2,0 | 11 | 366 |
| 0,35 | 3,0 | 6 | 200 |
| 0,5 | 3,8 | 4 | 133 |
| 0,8 | 5,3 | 2 | 66 |
| 1,0 | 6,2 | 1 | 33 |

Alpha càng nhỏ thì càng mượt nhưng càng trễ. Giá trị 0,5 làm giảm độ rung khoảng 39% so với không làm mượt và trễ 4 khung hình, nhóm chọn làm giá trị mặc định. Bảng 4.6 so sánh ba cách xử lý khi cổ tay bị che: độ lệch hướng cẳng tay ngay khi mất dữ liệu.

<a id="bang-46"></a>

**Bảng 4.6. Độ lệch hướng cẳng tay khi mất điểm mốc cổ tay**

| Cách xử lý | Độ lệch hướng (độ) |
| --- | --- |
| Gán (0, 0) khi mất dữ liệu | 84 |
| Bỏ xương (đi theo xương cha) | 66 |
| Giữ góc cũ tối đa 10 khung (thiết kế hiện tại) | 0 |

Gán tọa độ (0, 0) khi mất dữ liệu kéo cẳng tay về góc ảnh. Chỉ bỏ xương mất dữ liệu thì cẳng tay đổi hướng theo cánh tay trên. Nhóm chọn giữ góc cũ tối đa 10 khung hình (khoảng 1/3 giây), sau đó thả ra để xương đi theo xương cha. Trong lúc đó trò chơi không nhận tay đó (`valid_hands`) nên không sinh lần chạm giả.

#### 4.2.5. Gợi ý khớp tự động

Trên nhân vật mẫu dang tay, các khớp gợi ý từ hình dạng mặt nạ lệch trung bình 1,3 điểm ảnh và lớn nhất 2,8 điểm ảnh (khuỷu trái) so với vị trí chọn tay. Kết quả gần như không đổi ở ba điều kiện ảnh vì phép đo chỉ dựa vào hình bao của mặt nạ. Phương pháp giả định nhân vật nhìn chính diện, đối xứng và dang hai tay, nên chỉ phù hợp tư thế này. Nếu không tìm thấy khe giữa hai chân, hệ thống báo lỗi để người dùng kéo khớp bằng tay.

#### 4.2.6. Hiệu năng

<a id="bang-47"></a>

**Bảng 4.7. Thời gian xử lý từng khâu**

| Khâu | Thời gian (ms) |
| --- | --- |
| Một khung hình hoạt họa (cảnh 800 × 600) | 3,3 |
| Biến dạng và trộn trên toàn khung (cách làm ban đầu) | 119,6 |
| Tách nền ảnh 400 × 500 (một lần) | 0,9 |
| Cắt 10 ảnh con (một lần) | 14,8 |
| Gợi ý khớp tự động (một lần) | 2,4 |

Cách làm ban đầu biến dạng và hòa trộn từng ảnh con trên toàn khung hình nên mất khoảng 120 ms, tương đương dưới 10 khung/giây, thấp hơn mục tiêu. Sau khi chỉ xử lý trong hộp bao của từng ảnh con, thời gian còn 3,3 ms, nhanh hơn khoảng 37 lần. Con số này chỉ gồm phần xử lý ảnh, chưa tính thu webcam, nhận diện tư thế và hiển thị, vốn sẽ quyết định tốc độ thực của hệ thống.

#### 4.2.7. Hai trò chơi

Một người chơi tự động (bot) có tốc độ tay hữu hạn 22 điểm ảnh mỗi khung hình được dùng để chạy thử vòng lặp ứng dụng khi không có người chơi. Trong 600 khung hình (20 giây), bot đập trúng 131 mục tiêu. Trong 900 khung hình (30 giây) ở trò vượt chướng ngại vật, bot né 14 vật cản và va chạm 2 lần, do bot chỉ tránh vị trí đích mà không tránh lúc đang di chuyển ngang. Số liệu này chỉ chứng minh hai trò chơi cập nhật điểm và va chạm đúng, không phản ánh khả năng của người chơi thật. Ở trò đập chuột, mục tiêu được sinh trong tầm với của cánh tay nhân vật. Ở trò vượt chướng ngại vật, vùng va chạm là hộp bao của nhân vật đang hiển thị nên dời theo khi nhân vật dịch chuyển.

<a id="hinh-44"></a>

![Màn hình trò chơi đập chuột (trái) và vượt chướng ngại vật (phải)](../experiments/2026-12-19_GAME_kiem-thu-tu-dong/man_hinh_game.png)

**Hình 4.4. Màn hình trò chơi đập chuột (trái) và vượt chướng ngại vật (phải)**

#### 4.2.8. Thử nghiệm với webcam và hình vẽ tay thật

**[CẦN BỔ SUNG TRƯỚC KHI NỘP]** Phần này chưa được thực hiện vì các thực nghiệm trên chạy trong môi trường không có webcam và không có hình vẽ tay thật. Nhóm cần chạy `python main.py` trên máy có webcam và ghi lại ít nhất: tốc độ khung hình toàn hệ thống; độ rung của cổ tay khi đứng yên 10 giây; độ trễ giữa cử động và nhân vật; tỷ lệ khung hình mất điểm mốc khi che cổ tay (KT05); kết quả tách nền và gợi ý khớp trên ít nhất năm hình vẽ tay hoặc ảnh chụp giấy thật. Mẫu ghi kết quả nằm ở `docs/experiments/README.md`.

<a id="muc-43"></a>

### 4.3. Giao diện và hướng dẫn sử dụng

Cài đặt thư viện bằng `pip install -r requirements.txt`. Để dùng webcam cần tải tệp mô hình `pose_landmarker_lite.task` từ trang tài liệu của MediaPipe [[9]](#tl-9) và đặt vào `assets/models/`. Chương trình chạy bằng `python main.py` và đi qua bốn bước: vẽ nhân vật bằng chuột (hoặc nạp ảnh bằng `--image`), sửa mặt nạ (chuột trái tô thêm, chuột phải xóa), kéo thả các khớp gợi ý cho đúng nét vẽ, rồi chơi. Khi chơi, phím 1, 2, 3 chọn chế độ xem thử, đập chuột và vượt chướng ngại vật; phím TAB đổi nguồn điều khiển giữa chuột (chuột điều khiển cổ tay, phím mũi tên dịch nhân vật), động tác mẫu và webcam; phím Esc để thoát. Tùy chọn `--sample` dùng nhân vật mẫu, `--photo` bật tiền xử lý cho ảnh chụp có bóng và `--auto` chạy không cửa sổ với người chơi tự động. Nếu thiếu webcam, thư viện hoặc mô hình, chương trình báo lý do và vẫn chạy với chuột.

<a id="muc-44"></a>

### 4.4. Tổng hợp theo yêu cầu chức năng

<a id="bang-48"></a>

**Bảng 4.8. Mức độ đáp ứng các yêu cầu chức năng**

| Mã | Tình trạng | Bằng chứng và hạn chế |
| --- | --- | --- |
| CN01 | Đã cài đặt | Vẽ bằng chuột và nạp ảnh được kiểm thử bằng sự kiện giả lập. Chưa thử với ảnh chụp giấy thật. |
| CN02 | Đạt | KT01 và KT02 trên dữ liệu mẫu (mục 4.2.1). |
| CN03 | Đạt | KT03 và KT06 (mục 4.2.3), gợi ý khớp (mục 4.2.5), kéo thả khớp kiểm thử bằng sự kiện giả lập. |
| CN04 | Đã cài đặt, chưa kiểm chứng | Mã đọc webcam bằng MediaPipe đã viết theo tài liệu [[9]](#tl-9) nhưng chưa chạy với webcam và mô hình thật. |
| CN05 | Đạt trên dữ liệu mô phỏng | KT04 và KT05 (mục 4.2.2 và 4.2.4). |
| CN06 | Đạt về xử lý ảnh | 3,3 ms mỗi khung hình (mục 4.2.6). Chưa đo toàn hệ thống với webcam. |
| CN07 | Đạt | KT07 và chạy tích hợp (mục 4.2.7). |
| CN08 | Đạt | KT08 và chạy tích hợp (mục 4.2.7). |

Toàn bộ 46 kiểm thử tự động của dự án đều đạt (`python -m pytest tests`). Các hạn chế chính còn lại là chưa kiểm chứng với webcam và hình vẽ tay thật, như đã nêu ở mục 4.2.8.

---

<a id="phan-5"></a>

## PHẦN 5. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

<a id="muc-51"></a>

### 5.1. Kết quả đạt được

Đề tài đã xây dựng được SketchMotion, một ứng dụng biến hình vẽ 2D thành nhân vật điều khiển được bằng chuyển động, gồm đầy đủ chuỗi xử lý từ nhập ảnh, tách nền, dựng xương, ánh xạ chuyển động, biến dạng ảnh con, ghép lớp đến hai trò chơi. Về xử lý ảnh, các kết quả đáng chú ý là: đổ nước từ biên giúp giữ vùng áo trắng mà ngưỡng màu đơn giản làm mất; biến dạng luôn xuất phát từ ảnh gốc giữ được độ sắc nét; vùng chồng lấn giữa các ảnh con là sự đánh đổi giữa tư thế gốc và hình dạng khi gập; xử lý riêng điểm mốc bị mất ngăn nhân vật giật về góc ảnh. Việc đo thời gian cũng giúp phát hiện và sửa một nút thắt hiệu năng, giảm thời gian mỗi khung hình khoảng 37 lần.

<a id="muc-52"></a>

### 5.2. Hạn chế

- Các thực nghiệm dùng nhân vật mẫu tự vẽ và dữ liệu mô phỏng; chưa có số liệu từ webcam và hình vẽ tay thật (mục 4.2.8). Phần đọc webcam chưa được chạy thử.
- Gợi ý khớp tự động chỉ phù hợp nhân vật nhìn chính diện, đối xứng và dang tay.
- Hệ thống 2D không biểu diễn được chuyển động hướng về phía camera và không che khuất đúng khi tay vắt qua thân.
- Chia nền sáng chỉ có lợi khi bóng đổ nặng, và có thể làm mất nét mảnh khi bóng nhẹ.
- Vùng chồng lấn cố định cho mọi khớp là một thỏa hiệp; ở khớp gập mạnh vẫn có thể thấy mép ghép.
- Kết quả của người chơi tự động không thay thế thử nghiệm với người chơi thật.

<a id="muc-53"></a>

### 5.3. Hướng phát triển

- Bổ sung thực nghiệm với webcam và hình vẽ tay thật, đo độ rung, độ trễ và tỷ lệ mất điểm mốc.
- Chọn ngưỡng và có hoặc không chia nền sáng tự động theo mức bóng đổ của ảnh.
- Thay đường cắt cứng tại khớp bằng biến dạng lưới tam giác để biên khớp liền mạch hơn.
- Dùng bộ lọc thích ứng tốc độ (như bộ lọc One Euro) thay cho làm mượt hàm mũ cố định để giảm đồng thời độ rung và độ trễ.
- Mở rộng gợi ý khớp cho các tư thế và dáng nhân vật khác, và cho phép lưu hoặc nạp nhân vật đã dựng xương.
- Bổ sung thêm trò chơi và đánh giá khả năng sử dụng với người chơi thật.

---

<a id="tai-lieu"></a>

## TÀI LIỆU THAM KHẢO

<a id="tl-1"></a>

[1] Harrison Jesse Smith, Qingyuan Zheng, Yifei Li, Somya Jain và Jessica K. Hodgins (2023). [*A Method for Animating Children's Drawings of the Human Figure*](https://arxiv.org/abs/2303.12741). arXiv, 2303.12741.

<a id="tl-2"></a>

[2] OpenCV. [*Geometric Image Transformations*](https://docs.opencv.org/4.x/da/d54/group__imgproc__transform.html). Tài liệu về thay đổi kích thước, biến đổi affine và nội suy.

<a id="tl-3"></a>

[3] OpenCV. [*Getting Started with Videos*](https://docs.opencv.org/4.x/dd/d43/tutorial_py_video_display.html). Thu nhận khung hình từ camera.

<a id="tl-4"></a>

[4] Pygame. [*pygame.display*](https://www.pygame.org/docs/ref/display.html) và [*pygame.event*](https://www.pygame.org/docs/ref/event.html). Quản lý hiển thị và sự kiện.

<a id="tl-5"></a>

[5] World Wide Web Consortium (2025). [*Portable Network Graphics (PNG) Specification*, ấn bản thứ ba](https://www.w3.org/TR/png-3/). Biểu diễn màu và kênh alpha.

<a id="tl-6"></a>

[6] OpenCV. [*Smoothing Images*](https://docs.opencv.org/4.x/d4/d13/tutorial_py_filtering.html). Nguyên lý lọc và làm trơn ảnh.

<a id="tl-7"></a>

[7] Kris Hauser. [*Robotic Systems*, Chương 5, *Robot Kinematics*](https://motion.cs.illinois.edu/RoboticSystems/Kinematics.html). University of Illinois at Urbana-Champaign.

<a id="tl-8"></a>

[8] World Wide Web Consortium. [*Compositing and Blending Level 1*, mục 5.1, *Simple Alpha Compositing*](https://www.w3.org/TR/compositing-1/#simplealphacompositing). Công thức hòa trộn màu và độ đục.

<a id="tl-9"></a>

[9] Google AI Edge. [*Pose landmark detection guide for Python*](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker/python). Tài liệu về tác vụ MediaPipe Pose Landmarker, tệp mô hình và hàm `detect_for_video`.
