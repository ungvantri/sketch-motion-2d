"""Dựng một khung sân khấu và tính điểm trên cùng tư thế nhân vật."""

import cv2
import numpy as np

from src.character.background_removal import character_mask, make_rgba
from src.character.mochi import mochi_parts
from src.games.obstacle_course import ObstacleCourse
from src.games.whack_a_mole import WhackAMole
from src.rendering.compositor import character_bbox, render_character
from src.rendering.scenery import (
    DEFAULT_SCENE,
    STAGE_SIZE,
    backdrop,
    draw_mole,
    draw_obstacles,
)
from src.rigging.body_parts import cut_parts
from src.rigging.skeleton import Skeleton

SCENE = STAGE_SIZE
MODES = ("preview", "whack", "obstacle")
MODE_NAMES = {"preview": "Xem thử", "whack": "Đập chuột", "obstacle": "Vượt chướng ngại vật"}


class StageSession:
    def __init__(self, drawing_bgr, joints, mask=None, scene=SCENE, seed=0, sample=False):
        self.W, self.H = scene
        mask = character_mask(drawing_bgr) if mask is None else mask
        self.skel = Skeleton(joints)
        self.drawing = drawing_bgr
        self.sample = sample
        self.update_mask(mask)
        self.set_scene(DEFAULT_SCENE)
        hip, ankle = self.skel.rest["hip"], self.skel.rest["ankle_l"]
        _, top, _, height = cv2.boundingRect(mask)
        feet = max(ankle[1] + 20, top + height + 12)
        self.root0 = (self.W / 2, self.H - (feet - hip[1]))
        self.seed, self.joints = seed, None
        self.source = None
        self.set_mode("preview")

    def update_mask(self, mask):
        """Dựng lại từ màu và alpha nguồn để nét vừa sửa đi cùng ảnh con."""
        self.mask = mask.copy()
        if self.sample and np.array_equal(mask, character_mask(self.drawing)):
            self.parts = mochi_parts(self.skel)
        else:
            self.parts = cut_parts(make_rgba(self.drawing, self.mask), self.skel)
        self.last_box = self.last_alpha = None

    # ---- thông tin hình học dùng cho các nguồn điều khiển ----
    def shoulder(self, side, root):
        """Vị trí vai trên MÀN HÌNH khi gốc hông ở 'root'."""
        return tuple(self.skel.rest[f"shoulder_{side}"] + (np.array(root) - self.skel.rest["hip"]))

    def bone_len(self, name):
        return next(b["length"] for b in self.skel.bones if b["name"] == name)

    def set_scene(self, scene):
        self.bg = backdrop(scene, self.W, self.H)
        self.scene = scene

    def set_mode(self, mode):
        if mode not in MODES:
            raise ValueError(f"Chế độ không hợp lệ: {mode}")
        self.mode, self.frame_no = mode, 0
        if mode == "whack":
            arm = min(self.bone_len(f"upper_arm_{s}") + self.bone_len(f"forearm_{s}") for s in "lr")
            self.game = WhackAMole.within_reach(
                self.W,
                self.H,
                self.shoulder("l", self.root0),
                self.shoulder("r", self.root0),
                arm,
                seed=self.seed,
            )
        elif mode == "obstacle":
            self.game = ObstacleCourse(self.W, self.H, speed=5, obstacle_size=60, seed=self.seed)
        else:
            self.game = None

    def step(self, angles, root, valid, *, hips_visible=True):
        """Xử lý một khung hình: tư thế -> biến dạng -> ghép lớp -> cập nhật game."""
        waiting = self.mode == "obstacle" and not hips_visible
        if not waiting:
            self.frame_no += 1
        joints, deltas = self.skel.pose(angles, root)
        forearms = {} if self.mode == "whack" else None
        frame, alpha = render_character(self.parts, self.skel, joints, deltas, self.bg, forearms=forearms)
        self.joints, self.last_box, self.last_alpha = joints, character_bbox(alpha), alpha
        text = MODE_NAMES[self.mode]
        if self.mode == "whack":
            self.game.check_hands(joints, valid, forearms)
            draw_mole(frame, self.game.target)
            text += f" | Điểm: {self.game.score}"
        elif self.mode == "obstacle":
            if not waiting:
                self.game.advance(self.frame_no, self.last_box, alpha)
            draw_obstacles(frame, self.game.obstacles, self.game.size)
            text += f" | Né được: {self.game.score} | Va chạm: {self.game.hits}"
            if waiting:
                text += " | Đưa hai bên hông vào khung hình"
        return frame, text
