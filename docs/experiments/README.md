# Mẫu ghi thực nghiệm

Xem [kết quả tổng hợp](ket_qua_tong_hop.json) và [KT01, KT02, KT08 của Nguyễn Quang Vinh](2026-12-20_KT01_KT02_KT08_nguyen-quang-vinh/ket_qua.md). Chạy `python -m tools.run_experiments` và `python -m tools.run_vinh_experiments` từ thư mục gốc. Thư mục minh chứng dùng ngày chạy trên máy. Chạy lại cùng ngày sẽ cập nhật kết quả của ngày đó.

Xem thêm [giao diện, nhận khớp và kiểm tra mô hình](2026-12-20_UI_nguyen-quang-vinh/ket_qua.md).

Mỗi lần kiểm tra, tạo thư mục theo dạng `YYYY-MM-DD_KTxx_ten-nguoi-thu/` tại đây. Chép mẫu bên dưới vào `ket_qua.md`, đặt ảnh minh họa đã chọn cùng thư mục và liên kết bằng đường dẫn tương đối.

## Thông tin lần chạy

| Nội dung | Cần ghi |
| --- | --- |
| Ca kiểm tra | Mã trong [danh sách kiểm tra](../../tests/README.md), người thực hiện và ngày chạy |
| Dữ liệu đầu vào | Ảnh hoặc động tác mẫu, kích thước, điều kiện ánh sáng nếu dùng webcam |
| Môi trường | Phiên bản mã, Python, thư viện liên quan và thiết bị nếu ảnh hưởng kết quả |
| Cách tái hiện | Các bước thao tác, tham số và phần thay đổi so với lần trước |
| Kết quả mong đợi | Tiêu chí đặt ra trước khi chạy |
| Kết quả quan sát | Ảnh trước và sau, số đo thực tế kèm đơn vị, sai lệch hoặc lỗi đã gặp |
| Kết luận | Đạt, chưa đạt hoặc chưa đủ dữ liệu, kèm việc cần kiểm tra tiếp |

Giữ dữ liệu webcam cá nhân ở `assets/private/`. Chỉ đưa hình ảnh phù hợp để chia sẻ và kết quả đã kiểm tra vào [báo cáo](../report/Report.md).
