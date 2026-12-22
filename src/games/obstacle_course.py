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
    GOAL = 25
    LIVES = 3
    WARNING = 21
    FEEDBACK_FRAMES = 23

    def __init__(self, width, height, speed=6, obstacle_size=60, seed=None):
        self.w, self.h, self.speed, self.size = width, height, speed, obstacle_size
        self.base_speed = speed
        self.rng = random.Random(seed)
        self.score, self.hits = 0, 0
        self.obstacles = []  # mỗi vật cản: dict(x, y, hit)
        self.shield = False
        self.grace = self.spawn_count = 0
        self.next_spawn = 1
        self.warning = self.feedback = None

    @property
    def lives(self):
        return self.LIVES - self.hits

    @property
    def level(self):
        return min(5, 1 + self.score // 5)

    @property
    def finished(self):
        return not self.lives or self.score >= self.GOAL

    def spawn(self, x=None, *, shield=False):
        x = self.rng.randint(0, self.w - self.size) if x is None else x
        self.obstacles.append({"x": x, "y": -self.size, "hit": False, "shield": shield})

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
        if self.finished:
            return
        self.grace = max(0, self.grace - 1)
        if self.feedback:
            message, ttl = self.feedback
            self.feedback = (message, ttl - 1) if ttl > 1 else None
        still = []
        for ob in self.obstacles:
            ob["y"] += self.speed
            rect = (int(ob["x"]), int(ob["y"]), self.size, self.size)
            if not ob["hit"] and self._touches(rect, char_box, alpha):
                if ob.get("shield"):
                    self.shield = True
                    self.feedback = ("shield", self.FEEDBACK_FRAMES)
                    continue
                if self.grace:
                    continue
                self.grace = 27
                if self.shield:
                    self.shield = False
                    self.feedback = ("blocked", self.FEEDBACK_FRAMES)
                    continue
                ob["hit"] = True
                self.hits += 1
                self.feedback = ("hit", self.FEEDBACK_FRAMES)
                if self.finished:
                    break
            if char_box and not ob["hit"] and rect[1] >= char_box[1] + char_box[3]:
                if not ob.get("shield"):
                    self.score += 1
                    if self.finished:
                        break
            elif ob["y"] < self.h:
                still.append(ob)
        self.obstacles = still

    def advance(self, frame_no, char_box, alpha):
        """Báo trước làn rơi. Mỗi năm vật có một khiên, các đợt sau rơi nhanh hơn."""
        if self.finished:
            return
        self.speed = self.base_speed + self.level - 1
        if frame_no == self.next_spawn - self.WARNING:
            shield = (self.spawn_count + 1) % 5 == 0
            if char_box and (shield or self.spawn_count % 3 == 1):
                # Nhắm vào vị trí hiện tại để người chơi không thể đứng mãi ở mép.
                x = char_box[0] + (char_box[2] - self.size) // 2
                if shield:
                    x += self.rng.choice((-120, 120))
                x = max(0, min(self.w - self.size, x))
            else:
                x = self.rng.randint(0, self.w - self.size)
            self.warning = (x, shield)
        if frame_no == self.next_spawn:
            x, shield = self.warning or (int(self.w * self.rng.choice((0.16, 0.76))), False)
            self.spawn(x, shield=shield)
            self.warning = None
            self.spawn_count += 1
            self.next_spawn += 50 - 4 * (self.level - 1)
        self.update(char_box, alpha)
