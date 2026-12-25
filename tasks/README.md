# Phân công SketchMotion · Nhóm 6

[Hướng dẫn chạy](../README.md#chay-thu) · [Các ca kiểm tra](../tests/README.md) · [Báo cáo nhóm](../docs/report/Report_SketchMotion.docx)

| Thành viên và checklist | Kỹ thuật xử lý ảnh | Phần ứng dụng |
| --- | --- | --- |
| [Nguyễn Quang Vinh](01_Nguyen_Quang_Vinh.md) · 24110385 | Chuẩn hóa, khử nhiễu, tách nền, tạo mặt nạ | Nhập ảnh, giao diện PyGame, vượt chướng ngại vật |
| [Nguyễn Minh Huân](02_Nguyen_Minh_Huan.md) · 24110220 | Biến đổi affine, ánh xạ ngược, nội suy màu và alpha | Webcam, động tác có sẵn, ánh xạ chuyển động |
| [Ung Văn Trí](03_Ung_Van_Tri.md) · 24110361 | Phân vùng bộ phận, ghép lớp, hòa trộn alpha, làm mềm biên | Dựng xương 2D, đập chuột |

## Các phần phụ trách

| Thư mục | Tệp liên quan | Phụ trách |
| --- | --- | --- |
| [src/character/](../src/character/) | [Nhập ảnh](../src/character/image_io.py), [chuẩn hóa](../src/character/image_filters.py), [tách nền](../src/character/background_removal.py) | Vinh |
| [src/rigging/](../src/rigging/) | [Phân vùng bộ phận](../src/rigging/body_parts.py), [dựng xương](../src/rigging/skeleton.py) | Trí |
| [src/motion/](../src/motion/) | [Webcam](../src/motion/webcam_tracking.py), [động tác mẫu](../src/motion/presets.py), [động học thuận](../src/motion/kinematics.py) | Huân |
| [src/rendering/](../src/rendering/) | [Biến đổi affine](../src/rendering/affine.py), [nội suy ảnh](../src/rendering/interpolation.py) | Huân |
| [src/rendering/](../src/rendering/) | [Biên khớp](../src/rigging/part_masks.py), [ghép lớp](../src/rendering/compositor.py) | Trí |
| [src/editor/](../src/editor/) · [src/ui/](../src/ui/) | [Nhập ảnh](../src/editor/character_input.py), [sửa nền](../src/editor/mask_editor.py), [kéo khớp](../src/editor/joint_editor.py), [bố cục PyGame](../src/ui/studio.py) | Vinh |
| [src/games/](../src/games/) | [Vượt chướng ngại vật](../src/games/obstacle_course.py) | Vinh |
| [src/games/](../src/games/) | [Đập chuột](../src/games/whack_a_mole.py) | Trí |
| [src/stage/](../src/stage/) | [Ghép một khung](../src/stage/session.py), [chạy sân khấu](../src/stage/playback.py), [xem webcam](../src/stage/webcam_preview.py), [chạy tự động](../src/stage/headless.py) | Cả nhóm |
| [tools/](../tools/) | [Tạo dữ liệu mẫu](../tools/make_samples.py), [chạy thực nghiệm](../tools/experiments/benchmark.py) | Cả nhóm |

## Phân công kiểm tra

| Ca kiểm tra | Người phụ trách |
| --- | --- |
| [KT01](../tests/character/test_background_removal.py) | Vinh |
| [KT02](../tests/editor/test_mask_editing.py) | Vinh, Trí |
| [KT03](../tests/rendering/test_rest_pose.py) | Trí, Vinh |
| [KT04](../tests/rendering/test_affine.py) | Huân |
| [KT05](../tests/motion/test_missing_wrist.py) | Huân, Trí |
| [KT06](../tests/rigging/test_joint_update.py) | Trí, Huân |
| [KT07](../tests/games/test_whack_a_mole.py) | Trí |
| [KT08](../tests/games/test_obstacle_course.py) | Vinh |
