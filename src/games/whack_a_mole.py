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
    ROUND_FRAMES = 45 * 30
    FEEDBACK_FRAMES = 15

    def __init__(self, width, height, radius=30, seed=None, bounds=None):
        self.w, self.h, self.radius = width, height, radius
        # bounds=(x0, y0, x1, y1): vùng cho phép sinh mục tiêu (nên nằm trong tầm với của tay)
        self.bounds = bounds or (radius, radius, width - radius, height - radius)
        self.rng = random.Random(seed)
        self.score = 0
        self.hits = self.misses = self.streak = self.best_streak = 0
        self.remaining = self.ROUND_FRAMES
        self.age = 0
        self.feedback = None
        self.shoulders = None
        self.target = None
        self._spawn(avoid=None)

    @property
    def finished(self):
        return self.remaining <= 0

    @property
    def golden(self):
        return (self.hits + self.misses + 1) % 5 == 0

    @property
    def lifetime(self):
        # Mục tiêu thường tồn tại 2,5 giây lúc đầu. Giảm dần còn 1 giây.
        return max(30, 75 - 5 * (self.hits // 5) - 12 * self.golden)

    @property
    def multiplier(self):
        return min(3, 1 + self.streak // 3)

    def _spawn(self, avoid):
        """Tạo mục tiêu mới, cách vị trí 'avoid' ít nhất 2 bán kính."""
        self.age = 0
        candidates = []
        for _ in range(64):
            x = self.rng.randint(self.bounds[0], self.bounds[2])
            y = self.rng.randint(self.bounds[1], self.bounds[3])
            if self.shoulders:
                shoulder = min(self.shoulders, key=lambda p: math.dist(p, (x, y)))
                # Để trống vùng mặt và thân, ưu tiên phía ngoài vai.
                if self.shoulders[0][0] - self.reach * 0.32 < x < self.shoulders[1][0] + self.reach * 0.32:
                    continue
                if not self.reach * 0.35 <= math.dist(shoulder, (x, y)) <= self.reach:
                    continue
                candidates.append((x, y))
            if avoid is None or math.dist((x, y), avoid) > 2 * self.radius:
                self.target = (x, y)
                return
        # Với vùng nhỏ, có thể không tồn tại điểm cách tay hai bán kính.
        x0, y0, x1, y1 = self.bounds
        if not candidates and self.shoulders:
            for sx, sy in self.shoulders:
                for sign in (-1, 1):
                    x = round(sx + sign * self.reach * 0.75)
                    candidates.append((max(x0, min(x1, x)), max(y0, min(y1, round(sy)))))
        if not candidates:
            candidates = [(x, y) for x in (x0, x1) for y in (y0, y1)]
        self.target = max(candidates, key=lambda p: math.dist(p, avoid)) if avoid else candidates[0]

    def update(self, hand):
        """hand = (x, y) tọa độ màn hình của tay, hoặc None nếu thiếu dữ liệu.

        Mục tiêu biến mất ngay khi bị đập, mục tiêu mới xuất hiện chỗ khác,
        nên giữ tay tại chỗ không làm điểm tăng thêm (KT07).
        Trả về True nếu lần cập nhật này vừa đập trúng.
        """
        if self.finished or hand is None:
            return False
        if math.dist(hand, self.target) <= self.radius:
            bonus = 3 if self.golden else 1
            self.streak += 1
            self.best_streak = max(self.streak, self.best_streak)
            self.hits += 1
            points = self.multiplier * bonus
            self.score += points
            self.feedback = (self.target, points, self.FEEDBACK_FRAMES)
            self._spawn(avoid=hand)
            return True
        return False

    def advance(self, joints, valid, forearms):
        if self.finished:
            return
        if self.shoulders:
            # Cập nhật nơi sinh mục tiêu kế tiếp theo vai thật, giữ yên đích đang chơi.
            self._set_reach(joints["shoulder_l"], joints["shoulder_r"])
            if (
                self.age == 0
                and min(math.dist(self.target, p) for p in self.shoulders) > self.reach + self.radius
            ):
                self._spawn(None)
        if self.feedback:
            point, gain, ttl = self.feedback
            self.feedback = (point, gain, ttl - 1) if ttl > 1 else None
        if not self.check_hands(joints, valid, forearms):
            self.age += 1
            if self.age >= self.lifetime:
                self.misses += 1
                self.streak = 0
                self.feedback = (self.target, 0, self.FEEDBACK_FRAMES)
                self._spawn(self.target)
        self.remaining -= 1

    @classmethod
    def within_reach(cls, width, height, left_shoulder, right_shoulder, arm_length, *, seed=None):
        """Giới hạn vùng xuất hiện của mục tiêu theo vai và tầm với ngắn hơn."""
        game = cls(width, height, radius=30, seed=seed)
        game.reach = max(12, int(arm_length))
        game._set_reach(left_shoulder, right_shoulder)
        game._spawn(None)
        return game

    def _set_reach(self, left, right):
        self.shoulders = sorted((left, right), key=lambda point: point[0])
        rise = min(115, self.reach, max(0, self.h // 2 - 40))
        y = max(40 + rise, min(self.h - 40 - rise, round((left[1] + right[1]) / 2)))
        x0 = max(40, min(self.w - 40, int(self.shoulders[0][0] - self.reach)))
        x1 = max(x0, min(self.w - 40, int(self.shoulders[1][0] + self.reach)))
        self.bounds = (x0, y - rise, x1, y + rise)

    def check_hands(self, joints, valid, forearms):
        """Mỗi khung chỉ chấm một mục tiêu, kể cả khi cả hai tay đều chạm."""
        for side in ("r", "l"):
            if side not in valid or side not in forearms:
                continue
            touch = hand_contact(joints, side, forearms[side], self.target, self.radius)
            if self.update(touch):
                return True
        return False
