"""Ứng dụng SketchMotion: ghép các khâu xử lý thành vòng lặp thời gian thực."""

from pathlib import Path

import cv2
import numpy as np

from src.compositing.layers import character_bbox, render_character
from src.games.obstacle_course import ObstacleCourse
from src.games.whack_a_mole import WhackAMole
from src.motion.mapping import hand_tip
from src.preprocessing.foreground import character_mask, make_rgba
from src.preprocessing.image_input import save_image
from src.rigging.parts import cut_parts
from src.rigging.skeleton import Skeleton
from src.ui.scenery import DEFAULT_SCENE, backdrop, sprite

SCENE = (800, 600)
MODES = ("preview", "whack", "obstacle")
MODE_NAMES = {"preview": "Xem thử", "whack": "Đập chuột", "obstacle": "Vượt chướng ngại vật"}


class App:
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
        self.seed, self.last_box, self.joints, self.frame_no = seed, None, None, 0
        self.game, self.mode = None, "preview"
        self.source = None
        self.set_mode("preview")

    def update_mask(self, mask):
        """Dựng lại từ màu và alpha nguồn để nét vừa sửa đi cùng ảnh con."""
        self.mask = mask.copy()
        if self.sample and np.array_equal(mask, character_mask(self.drawing)):
            from src.samples import mochi_parts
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
        self.scene = scene
        self.bg = backdrop(scene, self.W, self.H)

    def set_mode(self, mode):
        self.mode, self.frame_no = mode, 0
        if mode == "whack":
            sl, sr = self.shoulder("l", self.root0), self.shoulder("r", self.root0)
            # Điều chỉnh vùng sinh mục tiêu theo chiều dài tay của từng hình.
            arm = min(self.bone_len(f"upper_arm_{s}") + self.bone_len(f"forearm_{s}") for s in "lr")
            reach = min(95, max(64, int(arm)))
            rise = min(70, reach)
            y = max(40 + rise, min(self.H - 40 - rise, round((sl[1] + sr[1]) / 2)))
            bounds = (max(40, int(min(sl[0], sr[0]) - reach)), y - rise,
                      min(self.W - 40, int(max(sl[0], sr[0]) + reach)), y + rise)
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
        self.joints, self.last_box, self.last_alpha = joints, character_bbox(alpha), alpha
        text = MODE_NAMES[self.mode]
        if self.mode == "whack":
            for side in ("r", "l"):
                if self.game.update(hand_tip(joints, side) if side in valid else None):
                    break  # mục tiêu mới chỉ có thể bị đập từ khung hình tiếp theo
            x, y = self.game.target
            sprite(frame, "mole", x - 40, y - 40, 80)
            text += f" | Điểm: {self.game.score}"
        elif self.mode == "obstacle":
            if self.frame_no % 50 == 1:
                self.game.spawn()
            self.game.update(self.last_box, alpha)
            for o in self.game.obstacles:
                x, y, s = int(o["x"]), int(o["y"]), self.game.size
                sprite(frame, "hit" if o["hit"] else "box", x, y, s)
            text += f" | Né được: {self.game.score} | Va chạm: {self.game.hits}"
        return frame, text


def run_headless(app, source, frames, fps=30, save_every=0, save_dir=None):
    """Chạy không cửa sổ (không cần PyGame) để kiểm thử hoặc chụp ảnh minh họa."""
    saved = []
    if frames <= 0 or fps <= 0:
        raise ValueError("Số khung hình và tốc độ phát phải dương.")
    for i in range(frames):
        angles, root, valid = source.get(app, i / fps, None, {})
        frame, text = app.step(angles, root, valid)
        if save_every and save_dir and i % save_every == 0:
            path = Path(save_dir) / f"{app.mode}_{i:04d}.png"
            save_image(path, frame)
            saved.append(str(path))
    return text, saved


def run_app(app, sources, first="mouse", fps=30, webcam_factory=None):
    """Chỉ mở webcam khi được chọn và luôn trả thiết bị khi rời chế độ đó."""
    sources = dict(sources)
    if webcam_factory is not None:
        sources["webcam"] = None
    try:
        from src.ui.playback import play
        return play(app, sources, first, fps, webcam_factory)
    finally:
        if sources.get("webcam") is not None:
            sources["webcam"].close()
