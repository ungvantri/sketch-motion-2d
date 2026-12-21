"""Trò chơi đập chuột: dùng bàn tay nhân vật chạm vào mục tiêu."""

import math
import random


def hand_tip(joints, side, extra=15):
    """Đầu bàn tay = cổ tay + 'extra' pixel theo hướng cẳng tay (ngón tay nhô ra khỏi cổ tay)."""
    ex, ey = joints[f"elbow_{side}"]
    wx, wy = joints[f"wrist_{side}"]
    n = math.hypot(wx - ex, wy - ey) or 1.0
    return (wx + extra * (wx - ex) / n, wy + extra * (wy - ey) / n)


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
        while True:
            x = self.rng.randint(self.bounds[0], self.bounds[2])
            y = self.rng.randint(self.bounds[1], self.bounds[3])
            if avoid is None or math.dist((x, y), avoid) > 2 * self.radius:
                self.target = (x, y)
                return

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

    def check_hands(self, joints, valid):
        """Mỗi khung chỉ chấm một mục tiêu, kể cả khi cả hai tay đều chạm."""
        for side in ("r", "l"):
            if side in valid and self.update(hand_tip(joints, side)):
                return True
        return False
