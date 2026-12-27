"""Dựng một khung sân khấu và tính điểm trên cùng tư thế nhân vật."""

import cv2
import numpy as np

from src.character.background_removal import character_mask, make_rgba
from src.character.mochi import mochi_parts, mochi_views
from src.games.obstacle_course import ObstacleCourse
from src.games.whack_a_mole import WhackAMole
from src.rendering.body_motion import BodyMotion, available
from src.rendering.compositor import character_bbox, render_character
from src.rendering.scenery import (
    DEFAULT_SCENE,
    STAGE_SIZE,
    backdrop,
    draw_mole,
    draw_obstacles,
)
from src.rendering.views import ANGLES, protect_drawing, side_view
from src.rigging.body_parts import cut_parts
from src.rigging.skeleton import Skeleton

SCENE = STAGE_SIZE
MODES = ("preview", "whack", "obstacle")
MODE_NAMES = {"preview": "Xem thử", "whack": "Đập chuột", "obstacle": "Vượt chướng ngại vật"}


class StageSession:
    def __init__(
        self, drawing_bgr, joints, mask=None, scene=SCENE, seed=0, sample=False, part_edits=None,
        *, prepared=None,
    ):
        self.W, self.H = scene
        mask = character_mask(drawing_bgr) if mask is None else mask
        self.skel = Skeleton(joints)
        self.drawing = drawing_bgr
        self.sample = sample
        self.part_edits = part_edits
        self._prepared = prepared
        self.body = None
        self.update_mask(mask)
        self.set_scene(DEFAULT_SCENE)
        self.seed, self.joints = seed, None
        self.source = None
        self.motion_video = None
        self.records = dict.fromkeys(MODES, 0)
        self.set_mode("preview")

    def update_mask(self, mask):
        """Dựng lại từ màu và alpha nguồn để nét vừa sửa đi cùng ảnh con."""
        self.close_body()
        if hasattr(self, "_front"):
            self.skel, self.parts = self._front
        self.mask = mask.copy()
        edited = self.part_edits is not None and self.part_edits.any()
        self.drawn_views = {}
        if self.sample and not edited and np.array_equal(mask, character_mask(self.drawing)):
            self.parts = mochi_parts(self.skel)
            self.drawn_views = mochi_views()
        else:
            self.parts = cut_parts(make_rgba(self.drawing, self.mask), self.skel, edits=self.part_edits)
        # Giữ cả đường bao (kể cả tai, râu và bàn tay) trong cảnh khi đi ngang.
        x, y, w, h = cv2.boundingRect(mask)
        hip_x, hip_y = self.skel.rest["hip"]
        left = max(60, hip_x - x + 6)
        right = self.W - max(60, x + w - hip_x + 6)
        self.x_limits = (left, right) if left <= right else (self.W / 2, self.W / 2)
        # Ảnh cầu thủ có thể đang co gối. Tính cả chiều dài chân khi
        # duỗi thẳng và hình chiếu mũi giày lên trục cẳng chân gốc.
        floor = y + h
        for side in "lr":
            hip, knee, ankle = (self.skel.rest[f"{j}_{side}"] for j in ("hip", "knee", "ankle"))
            shin = self.parts.get(f"shin_{side}")
            length = np.linalg.norm(ankle - knee)
            if shin is None or length < 1:
                continue
            rows, cols = np.nonzero(shin.image[..., 3])
            offsets = np.column_stack((cols, rows)) + shin.origin - ankle
            toes = np.max(offsets @ ((ankle - knee) / length))
            straight = hip[1] + np.linalg.norm(knee - hip) + length + toes
            floor = max(floor, min(straight, y + self.H - 48))
        feet = floor + 24
        # Khớp nhận diện có tọa độ lẻ. Dịch ảnh theo số pixel nguyên để các
        # lớp đứng yên khớp từng điểm ảnh, không nội suy lại viền áo và tóc.
        self.root0 = (self.clamp_x(hip_x + round(self.W / 2 - hip_x)), hip_y + round(self.H - feet))
        # Chừa chỗ cho bàn tay trên đỉnh quỹ đạo nhảy, kể cả găng tay
        # dài hơn đoạn từ khuỷu đến cổ tay trên ảnh.
        top = self.root0[1] + y - hip_y
        for side in "lr":
            hand = self.parts.get(f"forearm_{side}")
            if hand is None:
                continue
            rows, cols = np.nonzero(hand.image[..., 3])
            reach = np.hypot(cols - hand.anchor[0], rows - hand.anchor[1]).max()
            shoulder_y = self.shoulder(side, self.root0)[1]
            top = min(top, shoulder_y - self.bone_len(f"upper_arm_{side}") - reach)
        self.jump_clearance = max(0, top - 12)
        self.last_box = self.last_alpha = None
        self._front = self.skel, self.parts
        self._portrait = None
        if self.drawn_views:
            head = self.parts["head"].image
            self._portrait = head, head.shape[0]
        self.facing, self.whole_body, self.follow_views = 0, True, False
        self.views = self.drawn_views.copy()
        self.protected_views = set()
        self.original_views = {}
        self.keep_ink = True
        self._rigs = {}

    def start_body(self):
        if self.body is None and available():
            try:
                self.body = BodyMotion(self.drawing, self.mask, self._front[0].rest)
            except OSError:
                return False
        return self.body is not None

    def close_body(self):
        if self.body is not None:
            self.body.close()
            self.body = None

    @property
    def front_head(self):
        head = self._front[1].get("head")
        if head is None:
            return None
        if self._portrait is None:
            self._portrait = (head.image, head.image.shape[0])
            if self._prepared is not None:
                self._portrait = self._prepared.portrait(head, self._front[1].get("torso"))
        return self._portrait[0]

    def install_views(self, views):
        """Chỉ thay bộ ảnh khi đã có đủ bốn hướng mới."""
        if set(views) != set(ANGLES) - {0} or self.front_head is None:
            raise ValueError("Thiếu ảnh đầu nhân vật.")
        self.original_views = views
        self.views = views.copy()
        if self.drawn_views and self.keep_ink:
            self.views = self.drawn_views.copy()
        elif self.keep_ink and self.front_head is self._front[1]["head"].image:
            for angle, image in views.items():
                self.views[angle] = protect_drawing(self.front_head, image, angle)
        self.protected_views = {
            angle for angle, image in views.items()
            if not self.drawn_views and self.views[angle] is not image
        }
        self._rigs.clear()
        self.set_view(self.facing, self.whole_body)

    def set_view(self, angle, whole_body=True):
        if angle == 0:
            self.skel, self.parts = self._front
        else:
            if angle not in self.views or self.mode != "preview":
                raise ValueError("Chọn Xem thử và tạo góc nhìn trước.")
            key = (angle, whole_body)
            if key not in self._rigs:
                self._rigs[key] = side_view(
                    self._front, self.views[angle], angle, whole_body, self._portrait[1],
                    portrait=not self.sample, drawn=bool(self.drawn_views) and self.keep_ink,
                )
            self.skel, self.parts = self._rigs[key]
        self.facing, self.whole_body = angle, whole_body

    def clamp_x(self, x):
        """Giới hạn hoành độ hông trước khi tính góc tay hoặc xét va chạm."""
        left, right = self.x_limits
        return max(left, min(right, x))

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
        if mode != "preview":
            # Hai trò chơi dùng vùng chạm và khoảng với tay của hình chính diện.
            self.follow_views = False
            self.set_view(0)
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

    def step(self, angles, root, valid, *, hips_visible=True, hands_visible=True, advance=True):
        """Xử lý một khung hình: tư thế -> biến dạng -> ghép lớp -> cập nhật game."""
        waiting = (self.mode == "obstacle" and not hips_visible) or (
            self.mode == "whack" and not hands_visible
        )
        if advance and not waiting and not (self.game and self.game.finished):
            self.frame_no += 1
        joints, deltas = self.skel.pose(angles, root)
        forearms = {} if self.mode == "whack" else None
        frame, alpha = render_character(
            self.parts, self.skel, joints, deltas, self.bg, forearms=forearms,
            facing=self.facing if self.whole_body else 0,
            body=self.body,
            pose=angles if self.mode == "preview" else None,
        )
        self.joints = joints
        self.last_pose = angles
        self.last_box, self.last_alpha = character_bbox(alpha), alpha
        text = MODE_NAMES[self.mode]
        if self.mode == "whack":
            if advance and not waiting:
                self.game.advance(self.joints, valid, forearms)
            draw_mole(frame, self.game)
            text += f" | Điểm: {self.game.score}"
        elif self.mode == "obstacle":
            if advance and not waiting:
                self.game.advance(self.frame_no, self.last_box, alpha)
            draw_obstacles(frame, self.game)
            text += f" | Né được: {self.game.score} | Va chạm: {self.game.hits}"
            if waiting:
                text += " | Đưa hai bên hông vào khung hình"
        if advance and self.game:
            self.records[self.mode] = max(self.records[self.mode], self.game.score)
        return frame, text
