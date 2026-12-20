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

E = pygame.event.Event


def post(*events):
    for e in events:
        pygame.event.post(e)
    pygame.event.post(E(pygame.KEYDOWN, key=pygame.K_RETURN))


def test_drawing_screen_returns_canvas_with_strokes():
    pygame.init()
    screen = pygame.display.set_mode(screens.WORK_SIZE)
    pygame.event.clear()
    post(E(pygame.MOUSEBUTTONDOWN, pos=(50, 50), button=1),
         E(pygame.MOUSEMOTION, pos=(150, 50), rel=(100, 0), buttons=(1, 0, 0)),
         E(pygame.MOUSEBUTTONUP, pos=(150, 50), button=1))
    img = screens.run_drawing_screen(screen)
    assert img.shape == (500, 400, 3) and img[50, 100].max() < 60


def test_mask_screen_paints_and_erases():
    pygame.init()
    screen = pygame.display.set_mode(screens.PREVIEW_SIZE)
    drawing = draw_character()
    mask = np.zeros(drawing.shape[:2], np.uint8)
    mask[100:110, 100:110] = 255
    pygame.event.clear()
    # ảnh xem trước phóng 1.5 lần: điểm (300, 300) trên màn hình = (200, 200) trên ảnh
    post(E(pygame.MOUSEBUTTONDOWN, pos=(300, 300), button=1),
         E(pygame.MOUSEBUTTONUP, pos=(300, 300), button=1),
         E(pygame.MOUSEBUTTONDOWN, pos=(157, 157), button=3),      # xóa quanh (105, 105)
         E(pygame.MOUSEBUTTONUP, pos=(157, 157), button=3))
    out = screens.run_mask_screen(screen, drawing, mask)
    assert out[200, 200] == 255 and out[105, 105] == 0


def test_joint_screen_moves_joint():
    pygame.init()
    screen = pygame.display.set_mode(screens.PREVIEW_SIZE)
    drawing = draw_character()
    joints = suggest_joints(character_mask(drawing))
    ex, ey = joints["elbow_r"]
    sx, sy = ex * 1.5, ey * 1.5
    pygame.event.clear()
    post(E(pygame.MOUSEBUTTONDOWN, pos=(int(sx), int(sy)), button=1),
         E(pygame.MOUSEMOTION, pos=(int(sx) + 30, int(sy) - 15), rel=(30, -15), buttons=(1, 0, 0)),
         E(pygame.MOUSEBUTTONUP, pos=(int(sx) + 30, int(sy) - 15), button=1))
    out = screens.run_joint_screen(screen, drawing, None, joints)
    assert abs(out["elbow_r"][0] - (ex + 20)) < 1.5 and abs(out["elbow_r"][1] - (ey - 10)) < 1.5
    assert out["wrist_r"] == joints["wrist_r"]
