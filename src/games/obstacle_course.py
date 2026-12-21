"""Trò chơi vượt chướng ngại vật: vật cản rơi từ trên xuống, nhân vật dịch sang bên để né."""

import random

import numpy as np

from src.rendering.compositor import ALPHA_THRESHOLD


def rects_overlap(a, b):
    """Hai hình chữ nhật (x, y, w, h) có chồng lên nhau không?"""
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah


class ObstacleCourse:
    def __init__(self, width, height, speed=6, obstacle_size=60, seed=None):
        self.w, self.h, self.speed, self.size = width, height, speed, obstacle_size
        self.rng = random.Random(seed)
        self.score, self.hits = 0, 0
        self.obstacles = []  # mỗi vật cản: dict(x, y, hit)

    def spawn(self, x=None):
        x = self.rng.randint(0, self.w - self.size) if x is None else x
        self.obstacles.append({"x": x, "y": -self.size, "hit": False})

    def _touches(self, rect, char_box, alpha):
        if not char_box or not rects_overlap(rect, char_box):
            return False
        if alpha is None:  # hỗ trợ mô phỏng chỉ có hình chữ nhật
            return True
        x, y, w, h = rect
        area = alpha[max(0, y) : max(0, y + h), max(0, x) : max(0, x + w)]
        return np.any(area > ALPHA_THRESHOLD)

    def update(self, char_box, alpha=None):
        """Kiểm tra vùng alpha của chính khung hình vừa ghép, trong tọa độ màn hình.

        Mỗi vật cản chỉ được ghi nhận một lần. Thiếu nhân vật thì bỏ qua tính điểm.
        """
        still = []
        for ob in self.obstacles:
            ob["y"] += self.speed
            rect = (int(ob["x"]), int(ob["y"]), self.size, self.size)
            if not ob["hit"] and self._touches(rect, char_box, alpha):
                ob["hit"] = True
                self.hits += 1
            if char_box and not ob["hit"] and rect[1] >= char_box[1] + char_box[3]:
                self.score += 1
            elif ob["y"] < self.h:
                still.append(ob)
        self.obstacles = still

    def advance(self, frame_no, char_box, alpha):
        """Thả vật đầu tiên ở khung 1, sau đó mỗi 50 khung."""
        if frame_no % 50 == 1:
            self.spawn()
        self.update(char_box, alpha)
