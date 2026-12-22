"""KT02: tô lại trên ảnh xem trước thu nhỏ phải trúng đúng pixel trên ảnh làm việc."""

import cv2
import numpy as np

from src.character.background_removal import character_mask
from src.editor.canvas import MaskEditor
from src.rigging.mask_pose import REST_JOINTS
from src.stage.session import StageSession
from tools.sample_drawings import draw_character


def test_paint_on_scaled_preview():
    mask = np.zeros((500, 400), np.uint8)
    editor = MaskEditor(mask, scale=0.5, dx=20, dy=10)  # xem trước thu nhỏ 50%
    assert editor.paint(120, 60, radius=3, add=True)  # (120-20)/0.5, (60-10)/0.5
    assert mask[100, 200] == 255


def test_margin_is_ignored():
    mask = np.zeros((500, 400), np.uint8)
    editor = MaskEditor(mask, scale=0.5, dx=20, dy=10)
    assert editor.paint(5, 5, add=True) is False  # chuột ở phần lề
    assert mask.sum() == 0


def test_color_region_respects_margin_alpha_and_seed_color():
    image = np.full((20, 30, 4), 210, np.uint8)
    image[:, 12, 3] = 0
    image[:, 7:12, :3] -= np.arange(1, 6, dtype=np.uint8)[None, :, None] * 6
    original = image.copy()
    mask = np.zeros(image.shape[:2], np.uint8)
    editor = MaskEditor(mask, 2, 10, 20, (2, 2, 26, 16), image[..., 3])
    assert editor.color_region(image, 10, 20, 15, True) is None
    region = editor.color_region(image, 18, 28, 15, True)
    assert region[2:18, 2:9].all() and region.sum() == 16 * 7
    region = editor.color_region(image, 18, 28, 50, True)
    assert region[2:18, 2:12].all() and not region[:, 12:].any()
    assert np.array_equal(image, original) and not mask.any()


def test_kt02_restore_fingertip_and_move_with_arm():
    drawing = draw_character()
    cv2.line(drawing, (355, 186), (378, 186), (5, 42, 200), 4)
    mask = character_mask(drawing)
    mask[180:192, 374:382] = 0
    app = StageSession(drawing, REST_JOINTS, mask)
    angles = {"forearm_r": -90}
    root = REST_JOINTS["hip"]
    app.step(angles, root, set())
    assert app.last_alpha[102, 292] == 0
    editor = MaskEditor(mask, 0.5, 20, 10)
    assert editor.paint(208, 103, radius=2, previous=(206, 103))
    assert mask[186, 376] == 255
    app.update_mask(mask)
    frame, _ = app.step(angles, root, set())
    assert app.last_alpha[102, 292] == 255
    assert frame[102, 292].tolist() == [5, 42, 200]
    assert app.last_alpha[186, 376] == 0


def test_restored_png_alpha_and_color_survive_rigging():
    bgr = draw_character()
    alpha = character_mask(bgr)
    alpha[186, 292] = 128
    app = StageSession(np.dstack((bgr, alpha)), REST_JOINTS)
    frame, _ = app.step({}, REST_JOINTS["hip"], set())
    assert np.array_equal(app.last_alpha[:500, :400], alpha)
    assert (
        np.max(
            np.abs(
                frame[186, 292].astype(int) - (bgr[186, 292] * (128 / 255) + app.bg[186, 292] * (127 / 255))
            )
        )
        <= 1
    )
