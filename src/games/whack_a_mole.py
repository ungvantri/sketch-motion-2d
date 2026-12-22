"""Trò chơi đập chuột: dùng bàn tay nhân vật chạm vào mục tiêu."""

import math
import random

import numpy as np

from src.rendering.compositor import ALPHA_THRESHOLD


def hand_contact(joints, side, layer, target, radius):
    """Chọn pixel bàn tay chạm đích gần tâm nhất trên lớp cẳng tay đã xoay."""
    alpha, x0, y0 = layer
    ex, ey = joints[f"elbow_{side}"]
    wx, wy = joints[f"wrist_{side}"]
    length = math.hypot(wx - ex, wy - ey)
    if length < 1e-6:
        return None
    tx, ty = target
    # Chỉ xét giao của hộp mục tiêu với ảnh con, không quét cả sân khấu.
    left, top = max(0, tx - radius - x0), max(0, ty - radius - y0)
    right, bottom = tx + radius + 1 - x0, ty + radius + 1 - y0
    if right <= left or bottom <= top:
        return None
    y, x = np.nonzero(alpha[top:bottom, left:right] > ALPHA_THRESHOLD)
    x, y = x + x0 + left, y + y0 + top
    # Từ 15% cuối cẳng tay về phía đầu ngón. Loại phần khuỷu và tay áo.
    along = ((x - wx) * (wx - ex) + (y - wy) * (wy - ey)) / length
    dist2 = (x - tx) ** 2 + (y - ty) ** 2
    hits = np.flatnonzero((along >= -0.15 * length) & (dist2 <= radius**2))
    if not hits.size:
        return None
    i = hits[np.argmin(dist2[hits])]
    return int(x[i]), int(y[i])


class WhackAMole:
    def __init__(self, width, height, radius=30, seed=None, bounds=None):
        self.w, self.h, self.radius = width, height, radius
        # bounds=(x0, y0, x1, y1): vùng cho phép sinh mục tiêu (nên nằm trong tầm với của tay)
        self.bounds = bounds or (radius, radius, width - radius, height - radius)
        self.rng = random.Random(seed)
        self.score = 0
        self.target = None
        self._spawn(avoid=None)

    def _spawn(self, avoid):
        """Tạo mục tiêu mới, cách vị trí 'avoid' ít nhất 2 bán kính."""
        for _ in range(64):
            x = self.rng.randint(self.bounds[0], self.bounds[2])
            y = self.rng.randint(self.bounds[1], self.bounds[3])
            if avoid is None or math.dist((x, y), avoid) > 2 * self.radius:
                self.target = (x, y)
                return
        # Với vùng nhỏ, có thể không tồn tại điểm cách tay hai bán kính.
        x0, y0, x1, y1 = self.bounds
        self.target = max(((x, y) for x in (x0, x1) for y in (y0, y1)), key=lambda p: math.dist(p, avoid))

    def update(self, hand):
        """hand = (x, y) tọa độ màn hình của tay, hoặc None nếu thiếu dữ liệu.

        Mục tiêu biến mất ngay khi bị đập, mục tiêu mới xuất hiện chỗ khác,
        nên giữ tay tại chỗ không làm điểm tăng thêm (KT07).
        Trả về True nếu lần cập nhật này vừa đập trúng.
        """
        if hand is None:  # tay bị che: không tính điểm giả (KT05)
            return False
        if math.dist(hand, self.target) <= self.radius:
            self.score += 1
            self._spawn(avoid=hand)
            return True
        return False

    @classmethod
    def within_reach(cls, width, height, left_shoulder, right_shoulder, arm_length, *, seed=None):
        """Giới hạn vùng xuất hiện của mục tiêu theo vai và tầm với ngắn hơn."""
        reach = min(95, max(64, int(arm_length)))
        rise = min(70, reach)
        left, right = sorted((left_shoulder[0], right_shoulder[0]))
        mid_y = round((left_shoulder[1] + right_shoulder[1]) / 2)
        y = max(40 + rise, min(height - 40 - rise, mid_y))
        bounds = (max(40, int(left - reach)), y - rise, min(width - 40, int(right + reach)), y + rise)
        return cls(width, height, radius=30, seed=seed, bounds=bounds)

    def check_hands(self, joints, valid, forearms):
        """Mỗi khung chỉ chấm một mục tiêu, kể cả khi cả hai tay đều chạm."""
        for side in ("r", "l"):
            if side not in valid or side not in forearms:
                continue
            touch = hand_contact(joints, side, forearms[side], self.target, self.radius)
            if self.update(touch):
                return True
        return False
