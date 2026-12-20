"""Trò chơi đập chuột: dùng bàn tay nhân vật chạm vào mục tiêu."""

import math
import random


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
        if hand is None:                       # tay bị che: không tính điểm giả (KT05)
            return False
        if math.dist(hand, self.target) <= self.radius:
            self.score += 1
            self._spawn(avoid=hand)
            return True
        return False
