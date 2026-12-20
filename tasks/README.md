# Phân công SketchMotion · Nhóm 6

[Hướng dẫn chạy](../README.md#chay-thu) · [Các ca kiểm tra](../tests/README.md) · [Báo cáo nhóm](../docs/report/Report.md)

| Thành viên và checklist | Kỹ thuật xử lý ảnh | Phần ứng dụng |
| --- | --- | --- |
| [Nguyễn Quang Vinh](01_Nguyen_Quang_Vinh.md) · 24110385 | Chuẩn hóa, khử nhiễu, tách nền, tạo mặt nạ | Nhập ảnh, giao diện PyGame, vượt chướng ngại vật |
| [Nguyễn Minh Huân](02_Nguyen_Minh_Huan.md) · 24110220 | Biến đổi affine, ánh xạ ngược, nội suy màu và alpha | Webcam, động tác có sẵn, ánh xạ chuyển động |
| [Ung Văn Trí](03_Ung_Van_Tri.md) · 24110361 | Phân vùng bộ phận, ghép lớp, hòa trộn alpha, làm mềm biên | Dựng xương 2D, đập chuột |

## Các phần phụ trách

| Thư mục | Tệp liên quan | Phụ trách |
| --- | --- | --- |
| [src/preprocessing/](../src/preprocessing/) | [Nhập ảnh](../src/preprocessing/image_input.py), [chuẩn hóa](../src/preprocessing/normalize.py), [tách nền](../src/preprocessing/foreground.py) | Vinh |
| [src/rigging/](../src/rigging/) | [Phân vùng bộ phận](../src/rigging/parts.py), [dựng xương](../src/rigging/skeleton.py) | Trí |
| [src/motion/](../src/motion/) | [Webcam](../src/motion/tracking.py), [động tác mẫu](../src/motion/actions.py), [động học thuận](../src/motion/kinematics.py) | Huân |
| [src/warping/](../src/warping/) | [Biến đổi affine](../src/warping/affine.py), [nội suy ảnh](../src/warping/resampling.py) | Huân |
| [src/compositing/](../src/compositing/) | [Biên khớp](../src/compositing/joints.py), [ghép lớp](../src/compositing/layers.py) | Trí |
| [src/ui/](../src/ui/) | [Vùng vẽ và hiệu chỉnh](../src/ui/editor.py), [bố cục PyGame](../src/ui/studio.py), [sân khấu](../src/ui/playback.py), [màn hình chỉnh sửa](../src/ui/screens.py) | Vinh |
| [src/games/](../src/games/) | [Vượt chướng ngại vật](../src/games/obstacle_course.py) | Vinh |
| [src/games/](../src/games/) | [Đập chuột](../src/games/whack_a_mole.py) | Trí |
| [src/app/](../src/app/) | [Nhân vật](../src/app/character_setup.py), [nguồn điều khiển](../src/app/control_sources.py), [vòng lặp sân khấu](../src/app/stage.py) | Cả nhóm |
| [tools/](../tools/) | [Tạo dữ liệu mẫu](../tools/make_samples.py), [chạy thực nghiệm](../tools/run_experiments.py) | Cả nhóm |

## Phân công kiểm tra

| Ca kiểm tra | Người phụ trách |
| --- | --- |
| [KT01](../tests/unit/test_foreground.py) | Vinh |
| [KT02](../tests/integration/test_mask_editing.py) | Vinh, Trí |
| [KT03](../tests/integration/test_rest_pose.py) | Trí, Vinh |
| [KT04](../tests/unit/test_warping.py) | Huân |
| [KT05](../tests/integration/test_missing_wrist.py) | Huân, Trí |
| [KT06](../tests/integration/test_joint_update.py) | Trí, Huân |
| [KT07](../tests/unit/test_whack_a_mole.py) | Trí |
| [KT08](../tests/unit/test_obstacle_course.py) | Vinh |
