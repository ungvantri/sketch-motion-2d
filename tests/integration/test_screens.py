"""Các màn hình PyGame chạy ở chế độ không cửa sổ, điều khiển bằng sự kiện giả lập."""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import numpy as np
import pygame

from src.preprocessing.foreground import character_mask
from src.rigging.auto_joints import suggest_joints
from src.samples import draw_character
from src.ui import screens
from src.ui.studio import SIZE

E = pygame.event.Event


def post(*events):
    for e in events:
        pygame.event.post(e)
    pygame.event.post(E(pygame.KEYDOWN, key=pygame.K_RETURN))


def test_drawing_screen_returns_canvas_with_strokes():
    pygame.init()
    screen = pygame.display.set_mode(SIZE)
    pygame.event.clear()
    post(E(pygame.MOUSEBUTTONDOWN, pos=(274, 200), button=1),
         E(pygame.MOUSEMOTION, pos=(374, 200), rel=(100, 0), buttons=(1, 0, 0)),
         E(pygame.MOUSEBUTTONUP, pos=(374, 200), button=1))
    img = screens.run_drawing_screen(screen)
    assert img.shape == (500, 400, 3) and img[50, 100].max() < 60


def test_mask_screen_paints_and_erases():
    pygame.init()
    screen = pygame.display.set_mode(SIZE)
    drawing = draw_character()
    mask = np.zeros(drawing.shape[:2], np.uint8)
    mask[100:110, 100:110] = 255
    pygame.event.clear()
    # ảnh xem trước phóng 1.14 lần, điểm (424, 343) trên màn hình = (200, 200) trên ảnh
    post(E(pygame.MOUSEBUTTONDOWN, pos=(424, 343), button=1),
         E(pygame.MOUSEBUTTONUP, pos=(424, 343), button=1),
         E(pygame.MOUSEBUTTONDOWN, pos=(316, 235), button=3),      # xóa quanh (105, 105)
         E(pygame.MOUSEBUTTONUP, pos=(316, 235), button=3))
    out = screens.run_mask_screen(screen, drawing, mask)
    assert out[200, 200] == 255 and out[105, 105] == 0


def test_joint_screen_moves_joint():
    pygame.init()
    screen = pygame.display.set_mode(SIZE)
    drawing = draw_character()
    joints = suggest_joints(character_mask(drawing))
    ex, ey = joints["elbow_r"]
    sx, sy = 196 + ex * 1.14, 115 + ey * 1.14
    pygame.event.clear()
    post(E(pygame.MOUSEBUTTONDOWN, pos=(int(sx), int(sy)), button=1),
         E(pygame.MOUSEMOTION, pos=(int(sx) + 23, int(sy) - 11), rel=(23, -11), buttons=(1, 0, 0)),
         E(pygame.MOUSEBUTTONUP, pos=(int(sx) + 23, int(sy) - 11), button=1))
    out = screens.run_joint_screen(screen, drawing, None, joints)
    assert abs(out["elbow_r"][0] - (ex + 20)) < 1.5 and abs(out["elbow_r"][1] - (ey - 10)) < 1.5
    assert out["wrist_r"] == joints["wrist_r"]
