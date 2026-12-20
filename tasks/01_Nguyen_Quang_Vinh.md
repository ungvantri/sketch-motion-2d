# Nguyễn Quang Vinh – Tách nền, hiển thị và trò chơi vượt chướng ngại vật

**Nhóm 6 · MSSV 24110385 · CN01, CN02, CN06, CN08**

[Tổng quan](../README.md) · [Tiền xử lý](../src/preprocessing/) · [Giao diện](../src/ui/) · [Trò chơi](../src/games/)

Vinh phụ trách ảnh đầu vào và màn hình PyGame. Phần xử lý ảnh cần tự cài đặt và giải thích gồm chuẩn hóa ảnh, khử nhiễu, hiệu chỉnh độ sáng, phân vùng nền và tạo mặt nạ.

## 1. Xử lý ảnh đầu vào

- [ ] Cho phép vẽ trực tiếp, mở ảnh số hoặc ảnh chụp giấy. Đổi kích thước có nội suy, giữ tỷ lệ và lưu hệ số thu phóng cùng độ dời của ảnh.
- [ ] Với ảnh chụp, xử lý nhiễu và ánh sáng không đều khi cần. Đối chiếu với ảnh gốc để phát hiện nét mảnh bị mất.
- [ ] Tách nhân vật khỏi nền, phân biệt vùng trắng nằm trong đường viền với nền giấy. Kết hợp mặt nạ với kênh alpha gốc để tạo ảnh RGBA.
- [ ] Cho phép tô lại hoặc xóa vùng trên mặt nạ. Quy đổi con trỏ về tọa độ ảnh làm việc và bỏ qua thao tác ở phần lề.

## 2. Hiển thị và trò chơi vượt chướng ngại vật

- [ ] Phụ trách vòng lặp PyGame, chuyển giữa chế độ xem thử và hai trò chơi. Hiển thị khung hình, điểm và trạng thái do từng trò cung cấp.
- [ ] Cài đặt trò vượt chướng ngại vật. Dùng vùng nhân vật sau biến đổi để xét va chạm, phân biệt né thành công với va chạm và cập nhật điểm theo luật nhóm thống nhất.

## 3. Bàn giao và tích hợp

- [ ] Gửi sớm cho [Trí](03_Ung_Van_Tri.md) ảnh nhân vật dang tay, mặt nạ và thông tin đổi tọa độ. Khi sửa mặt nạ, gửi lại dữ liệu để Trí cập nhật các ảnh con.
- [ ] Cung cấp cho [Huân](02_Nguyen_Minh_Huan.md) và Trí kích thước vùng hiển thị và quy ước tọa độ. Nhận từ Trí khung hình đã ghép, vùng nhân vật và kết quả trò đập chuột của cùng khung hình.

## 4. Kiểm tra và minh chứng

- [ ] Đặt nhân vật mặc áo trắng lên nền tối. Áo phải còn nguyên và nền phải hiện qua khe giữa hai chân.
- [ ] Thu nhỏ ảnh xem trước rồi tô lại đầu ngón tay. Kiểm tra vị trí được sửa và xác nhận nét vẽ còn nguyên khi tay chuyển động.
- [ ] Dịch nhân vật sang bên để né vật cản. Kiểm tra vùng va chạm đi cùng hình đang hiển thị và điểm được cập nhật đúng lượt.
- [ ] Lưu ảnh gốc, ảnh sau tiền xử lý, mặt nạ và ảnh RGBA. Viết phần thực nghiệm về tách nền, nêu một trường hợp khó và cách xử lý.

Đối chiếu [Hình 2.1](../docs/report/Report.md#hinh-21), [Bảng 3.2](../docs/report/Report.md#bang-32) và [Bảng 3.3](../docs/report/Report.md#bang-33).
