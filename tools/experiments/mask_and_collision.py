"""Minh chứng KT01, KT02, KT08. Chạy bằng python -m tools.experiments.mask_and_collision."""

import cv2
import numpy as np

from src.character.background_removal import character_mask, make_bgra
from src.character.image_filters import denoise, fix_lighting
from src.character.image_io import save_image
from src.character.preparation import prepare_image
from src.editor.canvas import MaskEditor
from src.motion.mouse import MouseSource
from src.rendering.compositor import alpha_over
from src.rigging.mask_pose import REST_JOINTS, suggest_joints
from src.stage.session import SCENE, StageSession
from tools.experiments.benchmark import DATE, env_line, experiment_folder, iou
from tools.sample_drawings import (
    character_ground_truth,
    draw_character,
    make_paper_photo,
)


def foreground(folder):
    gt = character_ground_truth()
    results = []
    bg = np.full((500, 400, 3), (60, 40, 40), np.uint8)
    pencil = draw_character(ink=(110,) * 3)
    samples = [("deu", pencil, False), ("bong", make_paper_photo(pencil, seed=0, shadow=0.4), True)]
    for name, source, photo in samples:
        p = prepare_image(source, photo)
        if photo:
            p.export(folder, suggest_joints(p.mask), SCENE)
        frame = alpha_over(bg, make_bgra(p.drawing, p.mask))
        save_image(folder / f"nen_toi_{name}.png", frame)
        shirt = (frame[172:300, 172:228] == source[172:300, 172:228]).all(axis=2).sum()
        gap = (frame[310:450, 198:203] == bg[310:450, 198:203]).all(axis=2).sum()
        assert shirt == 7168 and gap == 700
        results.append(
            f"| {name} | {iou(character_mask(source), gt):.4f} | {iou(p.mask, gt):.4f} "
            f"| {shirt}/7168 | {gap}/700 |"
        )
    # Chi tiết rộng một pixel dễ bị lọc trung vị xóa.
    fine = draw_character()
    fine[186, 358:378] = 20
    median = denoise(fix_lighting(fine), protect_strokes=False)
    before_count = np.count_nonzero(character_mask(median)[186, 358:378])
    after = prepare_image(fine, photo=True)
    count = np.count_nonzero(after.mask[186, 358:378])
    assert count == 20
    save_image(
        folder / "net_manh.png",
        np.hstack(
            [
                cv2.resize(img[170:202, 338:388], (300, 192), interpolation=cv2.INTER_NEAREST)
                for img in (fine, median, after.cleaned)
            ]
        ),
    )
    return "\n".join(results), before_count, count


def fingertip(folder):
    drawing = draw_character()
    cv2.line(drawing, (355, 186), (378, 186), (5, 42, 200), 4)
    mask = character_mask(drawing)
    mask[180:192, 374:382] = 0
    app = StageSession(drawing, REST_JOINTS, mask)
    root = REST_JOINTS["hip"]
    frames = [app.step({}, root, set())[0]]
    editor = MaskEditor(mask, scale=0.5, dx=20, dy=10)
    assert not editor.paint(5, 5)
    editor.paint(208, 103, radius=2, previous=(206, 103))
    app.update_mask(mask)
    frames.append(app.step({}, root, set())[0])
    frames.append(app.step({"forearm_r": -90}, root, set())[0])
    assert app.last_alpha[102, 292] == 255
    assert np.array_equal(frames[2][102, 292], drawing[186, 376])
    assert not app.last_alpha[186, 376]
    panel = np.hstack([img[80:215, 252:390] for img in frames])
    save_image(folder / "ngon_tay.png", cv2.resize(panel, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST))
    return frames[2][102, 292, ::-1].tolist()


def obstacles(folder):
    rows, shots = [], []
    for moved in (False, True):
        app = StageSession(draw_character(), REST_JOINTS)
        mouse = MouseSource(app)
        app.set_mode("obstacle")
        for i in range(48):
            frame, _ = app.step(*mouse.get(app, i / 30, None, {"right": moved and i < 20}))
            if i == 19:
                # Cùng một vật cản ở cả hai lần chạy, tua đến đoạn rơi qua thân.
                app.game.obstacles[0].update(x=370, y=450)
            if i == 20:
                shots.append(frame[200:600, 270:680])
        assert (app.game.hits, app.game.score) == ((0, 1) if moved else (1, 0))
        rows.append(f"| {160 if moved else 0} | {app.last_box[0]} | {app.game.hits} | {app.game.score} |")
    save_image(folder / "va_cham_va_ne.png", np.hstack(shots))
    return "\n".join(rows)


def main():
    folder = experiment_folder("mask_and_collision")
    rows, before_count, count = foreground(folder)
    rgb = fingertip(folder)
    scores = obstacles(folder)
    text = f"""# Tách nền, sửa đầu ngón tay và né vật cản

| Nội dung | Ghi nhận |
| --- | --- |
| Ca kiểm tra | KT01, KT02, KT08, kiểm thử tự động ngày {DATE} |
| Môi trường | {env_line()} |
| Tái hiện | Chạy `python -m tools.experiments.mask_and_collision` từ thư mục gốc. Xem thêm [sửa mặt nạ](../../../../tests/editor/test_mask_editing.py) và [va chạm](../../../../tests/games/test_obstacle_collisions.py). |
| Dữ liệu | Nhân vật mẫu 400 × 500 px, cảnh 800 × 600 px. Ảnh giấy và thao tác điều khiển đều được mô phỏng. |

## KT01. Áo trắng và khe chân

Áp dụng Chương 1 tr. 13–15, 54, Chương 2 tr. 65–68, 72–76, Chương 4 tr. 24, 33–35 và Chương 5 tr. 40–42, 54, 56–57.
Ảnh `deu` dùng chì 110/255 trên giấy trắng. Ảnh `bong` lấy cùng hình vẽ, độ sáng tăng tuyến tính từ 40% đến 100%, nhiễu Gaussian σ = 8, seed 0. Bản có bóng được chia cho nền Gaussian σ = 25 px rồi lọc trung vị 3 × 3 có bảo vệ nét mảnh. Cả hai ước lượng màu từ bốn mép, khép nét đứt ngắn và đổ nước từ viền phụ. Nếu màu mép biến thiên mạnh, hàm tách nền dùng Otsu.

Yêu cầu toàn bộ áo giữ màu nguồn và khe chân hiện nền tối BGR (60, 40, 40). IoU đo phần giao chia phần hợp với mặt nạ chuẩn. Cột đầu dùng ảnh trước lọc.

| Ảnh | IoU trước lọc | IoU cuối | Áo đúng màu (px) | Khe đúng nền (px) |
| --- | --- | --- | --- | --- |
{rows}

[Ảnh nguồn](character_original.png) · [Sau lọc](character_cleaned.png) · [Mặt nạ](character_mask.png) · [RGBA](character_rgba.png) · [Khớp](character_joints.json) · [Đổi tọa độ](character_transform.json)

![Ánh sáng đều](nen_toi_deu.png) ![Có bóng](nen_toi_bong.png)

**Nét mảnh.** Thêm nét 1 × 20 px ở đầu tay. Lọc trung vị thông thường giữ {before_count}/20 px. Bảo vệ chuỗi ít nhất ba điểm tối bị bộ lọc làm sáng hơn 45 mức xám bằng phép mở theo bốn hướng giúp giữ {count}/20 px. Ba ảnh lần lượt là ảnh gốc, lọc thường và lọc có bảo vệ nét. Dùng Tab để tìm chỗ mất nét rồi tô lại nếu cần. Màu được lấy từ ảnh nguồn.

![So sánh nét một pixel](net_manh.png)

## KT02. Sửa mặt nạ và gập tay

Áp dụng Chương 6 tr. 7–8 và mục 3.2.5 của báo cáo. Xóa phần cuối ngón tay, thu ảnh còn 50% và đặt lề (20, 10) px. Nhấp (5, 5) phải được bỏ qua. Tô ở (208, 103) với bán kính 2 px phải khôi phục điểm (376, 186). Dựng lại ảnh con rồi xoay −90° quanh khuỷu (292, 186).

Điểm đích (292, 102) có RGB {rgb}, alpha 255 như màu nguồn, vị trí cũ trong suốt. Ba hình lần lượt cho thấy đầu tay bị xóa, được tô lại và sau khi gập.

![Ngón tay trước và sau khi sửa](ngon_tay.png)

## KT08. Va chạm theo vùng đã biến đổi

Áp dụng Chương 6 tr. 7–8 và mục 3.2.6 của báo cáo. Mỗi lượt chạy 48 khung. So sánh đứng yên với giữ phím phải 20 khung, mỗi khung 8 px. Sau khung 20 đặt vật cản 60 × 60 px tại (370, 450), tốc độ 5 px/khung. Dùng vùng alpha > 10/255 của cùng khung. Dự kiến đứng yên bị chạm đúng một lần, dịch phải được một điểm khi vật cản qua đáy.

| Dịch phải (px) | Mép trái hộp bao (px) | Va chạm | Điểm né |
| --- | --- | --- | --- |
{scores}

![Cùng vật cản, bên trái va chạm, bên phải tránh được](va_cham_va_ne.png)

**Kết luận.** Ba ca đạt trên dữ liệu mẫu. Lọc trung vị có thể làm mất nét rất mảnh. Các ngưỡng và cách cộng điểm đang dùng để thử nghiệm, cần nhóm xác nhận. Chưa đánh giá trên ảnh chụp giấy thật hoặc webcam.
"""
    (folder / "ket_qua.md").write_text(text, encoding="utf-8")
    print(folder)


if __name__ == "__main__":
    main()
