"""Các màn hình PyGame chạy ở chế độ không cửa sổ, điều khiển bằng sự kiện giả lập."""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import numpy as np
import pygame
import pytest

from src.character.background_removal import character_mask
from src.character.image_io import save_image
from src.editor import character_input, joint_editor, mask_editor
from src.rigging.mask_pose import suggest_joints
from src.ui.studio import SIZE
from tools.sample_drawings import draw_character

E = pygame.event.Event


def post(*events):
    for e in events:
        pygame.event.post(e)
    pygame.event.post(E(pygame.KEYDOWN, key=pygame.K_RETURN))


def test_drawing_screen_returns_canvas_with_strokes():
    pygame.init()
    screen = pygame.display.set_mode(SIZE)
    pygame.event.clear()
    post(
        E(pygame.MOUSEBUTTONDOWN, pos=(274, 200), button=1),
        E(pygame.MOUSEMOTION, pos=(374, 200), rel=(100, 0), buttons=(1, 0, 0)),
        E(pygame.MOUSEBUTTONUP, pos=(374, 200), button=1),
    )
    img, _, origin = character_input.choose_character(screen, start=False)
    assert origin == "draw"
    assert img.shape == (500, 400, 3) and img[50, 100].max() < 60


def test_mask_screen_paints_and_erases():
    pygame.init()
    screen = pygame.display.set_mode(SIZE)
    drawing = draw_character()
    mask = np.zeros(drawing.shape[:2], np.uint8)
    mask[100:110, 100:110] = 255
    pygame.event.clear()
    # ảnh xem trước phóng 1.14 lần, điểm (424, 343) trên màn hình = (200, 200) trên ảnh
    post(
        E(pygame.MOUSEBUTTONDOWN, pos=(424, 343), button=1),
        E(pygame.MOUSEBUTTONUP, pos=(424, 343), button=1),
        E(pygame.MOUSEBUTTONDOWN, pos=(316, 235), button=3),  # xóa quanh (105, 105)
        E(pygame.MOUSEBUTTONUP, pos=(316, 235), button=3),
    )
    out = mask_editor.run_mask_screen(screen, drawing, mask)
    assert out[200, 200] == 255 and out[105, 105] == 0


def test_joint_screen_moves_joint():
    pygame.init()
    screen = pygame.display.set_mode(SIZE)
    drawing = draw_character()
    joints = suggest_joints(character_mask(drawing))
    ex, ey = joints["elbow_r"]
    sx, sy = 196 + ex * 1.14, 115 + ey * 1.14
    pygame.event.clear()
    post(
        E(pygame.MOUSEBUTTONDOWN, pos=(int(sx), int(sy)), button=1),
        E(pygame.MOUSEMOTION, pos=(int(sx) + 23, int(sy) - 11), rel=(23, -11), buttons=(1, 0, 0)),
        E(pygame.MOUSEBUTTONUP, pos=(int(sx) + 23, int(sy) - 11), button=1),
    )
    out = joint_editor.run_joint_screen(screen, drawing, None, joints)
    assert abs(out["elbow_r"][0] - (ex + 20)) < 1.5 and abs(out["elbow_r"][1] - (ey - 10)) < 1.5
    assert out["wrist_r"] == joints["wrist_r"]


def test_zoomed_editor_ignores_both_margins():
    pygame.init()
    screen = pygame.display.set_mode(SIZE)
    mask = np.zeros((500, 400), np.uint8)
    e = pygame.event.Event
    pygame.event.clear()
    for key in (pygame.K_TAB, pygame.K_MINUS, pygame.K_MINUS):
        pygame.event.post(e(pygame.KEYDOWN, key=key))
    # 50 %, lề màn hình (324, 275), lề ảnh nguồn 50 px ở trên.
    for point in ((323, 368), (424, 285), (501, 368)):
        pygame.event.post(e(pygame.MOUSEBUTTONDOWN, pos=point, button=1))
        pygame.event.post(e(pygame.MOUSEBUTTONUP, pos=point, button=1))
    pygame.event.post(e(pygame.KEYDOWN, key=pygame.K_RETURN))
    out = mask_editor.run_mask_screen(screen, draw_character(), mask, (0, 50, 400, 400))
    assert out[186, 354] == 255 and not out[:50].any() and not out[:, :10].any()


@pytest.mark.parametrize("key", [pygame.K_o, pygame.K_p, None])
def test_input_screen_opens_file_or_accepts_drop(tmp_path, monkeypatch, key):
    pygame.init()
    screen = pygame.display.set_mode(SIZE)
    path = tmp_path / "hình mẫu.png"
    save_image(path, draw_character())
    monkeypatch.setattr(character_input, "_select_path", lambda: str(path))
    pygame.event.clear()
    event = (
        pygame.event.Event(pygame.KEYDOWN, key=key)
        if key is not None
        else pygame.event.Event(pygame.DROPFILE, file=str(path))
    )
    pygame.event.post(event)
    image, photo, origin = character_input.choose_character(screen, start=False)
    assert origin == "file"
    assert np.array_equal(image, draw_character())
    assert photo == (key == pygame.K_p)


def test_cancel_picker_keeps_drawing(monkeypatch):
    pygame.init()
    screen = pygame.display.set_mode(SIZE)
    monkeypatch.setattr(character_input, "_select_path", lambda: "")
    pygame.event.clear()
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(269, 215)))
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_o))
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    image, _, origin = character_input.choose_character(screen, start=False)
    assert origin == "draw" and image[65, 45].max() < 60
