"""Ứng dụng SketchMotion: ghép các khâu xử lý thành vòng lặp thời gian thực."""

import os

import cv2
import numpy as np

from src.compositing.layers import character_bbox, render_character
from src.games.obstacle_course import ObstacleCourse
from src.games.whack_a_mole import WhackAMole
from src.motion.mapping import hand_tip
from src.preprocessing.foreground import character_mask, make_rgba
from src.rigging.parts import cut_parts
from src.rigging.skeleton import Skeleton
from src.samples import make_background

SCENE = (800, 600)
MODES = ("preview", "whack", "obstacle")
MODE_NAMES = {"preview": "Xem thử", "whack": "Đập chuột", "obstacle": "Vượt chướng ngại vật"}


class App:
    def __init__(self, drawing_bgr, joints, mask=None, scene=SCENE, seed=0):
        self.W, self.H = scene
        mask = character_mask(drawing_bgr) if mask is None else mask
        self.skel = Skeleton(joints)
        self.parts = cut_parts(make_rgba(drawing_bgr, mask), self.skel)   # khâu phân vùng + dựng xương
        self.bg = make_background(self.W, self.H)
        hip, ankle = self.skel.rest["hip"], self.skel.rest["ankle_l"]
        self.root0 = (self.W / 2, self.H - 20 - (ankle[1] - hip[1]))      # chân cách đáy 20 px
        self.seed, self.last_box, self.joints, self.frame_no = seed, None, None, 0
        self.game, self.mode = None, "preview"
        self.set_mode("preview")

    # ---- thông tin hình học dùng cho các nguồn điều khiển ----
    def shoulder(self, side, root):
        """Vị trí vai trên MÀN HÌNH khi gốc hông ở 'root'."""
        return tuple(self.skel.rest[f"shoulder_{side}"] + (np.array(root) - self.skel.rest["hip"]))

    def bone_len(self, name):
        return next(b["length"] for b in self.skel.bones if b["name"] == name)

    def set_mode(self, mode):
        self.mode, self.frame_no = mode, 0
        if mode == "whack":
            sl, sr = self.shoulder("l", self.root0), self.shoulder("r", self.root0)
            reach = 95                       # mục tiêu nằm trong tầm với của cánh tay (tối đa ~123 px)
            bounds = (int(sl[0] - reach), int(sl[1] - 70), int(sr[0] + reach), int(sl[1] + 70))
            self.game = WhackAMole(self.W, self.H, radius=30, seed=self.seed, bounds=bounds)
        elif mode == "obstacle":
            self.game = ObstacleCourse(self.W, self.H, speed=5, obstacle_size=60, seed=self.seed)
        else:
            self.game = None

    def step(self, angles, root, valid):
        """Xử lý một khung hình: tư thế -> biến dạng -> ghép lớp -> cập nhật game."""
        self.frame_no += 1
        joints, deltas = self.skel.pose(angles, root)
        frame, alpha = render_character(self.parts, self.skel, joints, deltas, self.bg)
        self.joints, self.last_box = joints, character_bbox(alpha)
        text = MODE_NAMES[self.mode]
        if self.mode == "whack":
            for side in ("r", "l"):
                self.game.update(hand_tip(joints, side) if side in valid else None)
            cv2.circle(frame, tuple(int(v) for v in self.game.target), self.game.radius, (0, 220, 255), 3)
            text += f" | Điểm: {self.game.score}"
        elif self.mode == "obstacle":
            if self.frame_no % 50 == 1:
                self.game.spawn()
            self.game.update(self.last_box)
            for o in self.game.obstacles:
                x, y, s = int(o["x"]), int(o["y"]), self.game.size
                cv2.rectangle(frame, (x, y), (x + s, y + s), (60, 60, 230), -1)
            text += f" | Né được: {self.game.score} | Va chạm: {self.game.hits}"
        return frame, text


def run_headless(app, source, frames, fps=30, save_every=0, save_dir=None):
    """Chạy không cửa sổ (không cần PyGame) để kiểm thử hoặc chụp ảnh minh họa."""
    saved = []
    for i in range(frames):
        angles, root, valid = source.get(app, i / fps, None, {})
        frame, text = app.step(angles, root, valid)
        if save_every and save_dir and i % save_every == 0:
            path = os.path.join(save_dir, f"{app.mode}_{i:04d}.png")
            cv2.imwrite(path, frame)
            saved.append(path)
    return text, saved


def run_app(app, sources, first="mouse", fps=30):
    """Vòng lặp chính có cửa sổ. Phím: 1/2/3 đổi chế độ, TAB đổi nguồn điều khiển, Esc thoát."""
    import pygame
    from src.ui.display import show

    pygame.init()
    screen = pygame.display.set_mode((app.W, app.H))
    pygame.display.set_caption("SketchMotion")
    clock, names, t = pygame.time.Clock(), list(sources), 0.0
    current = names.index(first) if first in names else 0
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                return
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    app.set_mode(MODES[e.key - pygame.K_1])
                elif e.key == pygame.K_TAB:
                    current = (current + 1) % len(names)
        pressed = pygame.key.get_pressed()
        keys = {"left": pressed[pygame.K_LEFT], "right": pressed[pygame.K_RIGHT]}
        src = sources[names[current]]
        angles, root, valid = src.get(app, t, pygame.mouse.get_pos(), keys)
        frame, text = app.step(angles, root, valid)
        show(screen, frame, f"{text}\nNguồn: {src.name} | TAB: đổi nguồn | 1/2/3: chế độ | Esc: thoát")
        t += 1 / fps
        clock.tick(fps)
