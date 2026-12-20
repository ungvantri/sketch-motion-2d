"""Trò chơi vượt chướng ngại vật: vật cản rơi từ trên xuống, nhân vật dịch sang bên để né."""

import random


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
        self.obstacles = []            # mỗi vật cản: dict(x, y, hit)

    def spawn(self, x=None):
        x = self.rng.randint(0, self.w - self.size) if x is None else x
        self.obstacles.append({"x": x, "y": -self.size, "hit": False})

    def update(self, char_box):
        """char_box = hộp bao (x, y, w, h) của nhân vật SAU khi biến đổi, hoặc None.

        Dùng đúng vùng nhân vật đang hiển thị nên né sang bên thì vùng va chạm
        cũng dời theo (KT08).
        """
        for ob in self.obstacles:
            ob["y"] += self.speed
            rect = (ob["x"], ob["y"], self.size, self.size)
            if char_box and not ob["hit"] and rects_overlap(rect, char_box):
                ob["hit"] = True       # mỗi vật cản chỉ tính va chạm 1 lần
                self.hits += 1

        # Vật cản đã rơi qua đáy nhân vật mà không va chạm -> né thành công
        still = []
        for ob in self.obstacles:
            passed = char_box and ob["y"] > char_box[1] + char_box[3]
            if passed and not ob["hit"]:
                self.score += 1
            elif ob["y"] < self.h:
                still.append(ob)
        self.obstacles = still
