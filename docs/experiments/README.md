# Kết quả thực nghiệm

Các thư mục theo ngày giữ kết quả đã đo của từng lần chạy. Lệnh tái hiện dùng tên mô-đun hiện tại. Trước khi tổ chức lại mã nguồn, `tools/experiments/benchmark.py` nằm ở `tools/run_experiments.py` và `tools/experiments/mask_and_collision.py` nằm ở `tools/run_mask_and_collision_checks.py`.

**Cập nhật ngày 22/12/2026.** Xem [lưu và mở lại nhân vật](2026-12-22/character_editor/ket_qua.md), [mười mặt nạ, khớp sau xoay và chuỗi tọa độ](2026-12-22/motion_details/ket_qua.md) và [điểm sau khi chuyển sang xét vùng tay](2026-12-22/gameplay/ket_qua.md). Tệp tổng hợp ở gốc là số liệu lịch sử của lần chạy trước.

Mở thư mục theo **ngày chạy**, chọn **chức năng**, rồi đọc `ket_qua.md` bên cạnh các ảnh minh chứng.

| Cần xem | Ví dụ ngày 20/12/2026 |
| --- | --- |
| Tách nền, sửa mặt nạ, né vật cản | [KT01, KT02, KT08](2026-12-20/mask_and_collision/ket_qua.md) |
| Gợi ý khớp, mất cổ tay | [Khớp tự động](2026-12-20/joint_estimation/ket_qua.md) · [KT05](2026-12-20/wrist_tracking/ket_qua.md) |
| Xoay và ghép ảnh | [KT04](2026-12-20/arm_rotation/ket_qua.md) · [KT03 và KT06](2026-12-20/character_compositing/ket_qua.md) |
| Giao diện và trò chơi | [Ảnh màn hình](2026-12-20/editor_and_webcam/ket_qua.md) · [Hai trò chơi](2026-12-20/gameplay/ket_qua.md) |
| Tốc độ xử lý | [Hiệu năng](2026-12-20/performance/ket_qua.md) |

Từ thư mục gốc, chạy `python -m tools.experiments.benchmark` để ghi [kết quả tổng hợp](ket_qua_tong_hop.json) và `python -m tools.experiments.mask_and_collision` để đo ba ca tách nền, sửa mặt nạ và né vật cản. Thư mục minh chứng dùng ngày chạy trên máy. Chạy lại cùng ngày sẽ cập nhật kết quả của ngày đó.

Với lần kiểm tra thủ công, tạo thư mục dạng `YYYY-MM-DD/ten_chuc_nang/` tại đây. Chép mẫu bên dưới vào `ket_qua.md`, đặt ảnh minh họa cùng thư mục và liên kết bằng đường dẫn tương đối.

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

## Đối chiếu hai mô hình ngày 22/12/2026

[Xem cách đo và bảng trước, sau](../report/Report.md#kiem-tra-mo-hinh) · [Ảnh đối chiếu tám tình huống](2026-12-22/pose_models/khop.png) · [Khoảng cách theo từng khớp](2026-12-22/pose_models/sai_so.json).

Chạy `python -m tools.experiments.pose_models --reference` để ghi lần đo mới vào `outputs/pose_models/`. Dữ liệu mẫu Google được tải vào bộ nhớ khi có `--reference`. Bỏ tùy chọn đó để kiểm tra ngoại tuyến. Cả hai cách đều không bật webcam.
