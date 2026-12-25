"""Điều khiển tự động cho các lượt chạy kiểm thử không có người chơi."""

from src.motion.mouse import ARMS_DOWN, reach_angles


class BotSource:
    """Người chơi tự động: dùng để kiểm thử cả ứng dụng khi không có người hay webcam."""

    name = "người chơi tự động"

    def __init__(self, app, step=14, hand_speed=22):
        self.x, self.step, self.hand_speed = app.root0[0], step, hand_speed
        self.hand = None  # vị trí cổ tay hiện tại; tay di chuyển có tốc độ hữu hạn

    def get(self, app, t, mouse, keys):
        angles, valid = {}, set()
        if app.mode == "whack":
            target = app.game.target
            side = "l" if target[0] < self.x else "r"
            if self.hand is None:
                self.hand = app.shoulder(side, (self.x, app.root0[1]))
            dx, dy = target[0] - self.hand[0], target[1] - self.hand[1]
            dist = (dx * dx + dy * dy) ** 0.5
            k = min(1.0, self.hand_speed / dist) if dist else 0.0  # đi tối đa hand_speed px/khung
            self.hand = (self.hand[0] + dx * k, self.hand[1] + dy * k)
            angles.update(reach_angles(app, side, self.hand, (self.x, app.root0[1])))
            valid = {side}
        elif app.mode == "obstacle":
            angles = ARMS_DOWN.copy()
            self.x += max(-self.step, min(self.step, self._free_x(app) - self.x))
        return angles, (self.x, app.root0[1]), valid

    def _free_x(self, app):
        """Vị trí gần nhất không nằm dưới đường rơi của vật cản sắp tới."""
        box = app.last_box or (0, 0, 120, 400)
        half, size = box[2] / 2 + 10, app.game.size
        bottom = box[1] + box[3]
        zones = [
            (o["x"] - half, o["x"] + size + half)
            for o in app.game.obstacles
            if o["y"] < bottom and not o.get("shield") and not o["hit"]
        ]
        if app.game.warning and not app.game.warning[1]:
            x = app.game.warning[0]
            zones.append((x - half, x + size + half))
        lo, hi = half, app.W - half
        cands = [self.x, lo, hi] + [z[0] - 1 for z in zones] + [z[1] + 1 for z in zones]
        ok = [c for c in cands if lo <= c <= hi and all(not (a < c < b) for a, b in zones)]
        return min(ok, key=lambda c: abs(c - self.x)) if ok else self.x
