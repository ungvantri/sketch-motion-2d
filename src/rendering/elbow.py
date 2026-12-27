"""Uốn vải quanh khuỷu từ điểm ảnh của chính cánh tay trên ảnh gốc."""

import math

import cv2
import numpy as np

from src.motion.kinematics import angle_diff


def curve_joint(layer, offset, joints, side):
    """Uốn đồng thời hai lớp theo cùng trường dịch chuyển quanh khuỷu.

    Chỉ dùng trong xem thử. Trường dịch chuyển về 0 ở vai và cổ tay,
    giữ nguyên màu đã nhân alpha, kể cả trên nét trắng có viền đen.
    """
    center = np.asarray(joints["elbow_" + side])
    upper, lower = (
        np.subtract(joints[n + side], center) for n in ("shoulder_", "wrist_")
    )
    a, b = np.linalg.norm(upper), np.linalg.norm(lower)
    radius = min(26, int(0.58 * min(a, b)))
    if radius < 6:
        return
    curve = upper / a + lower / b
    strength = np.linalg.norm(curve)
    if strength < 0.025:
        return
    cx, cy = center - offset
    x, y = round(cx), round(cy)
    left, top = max(0, x - radius), max(0, y - radius)
    right, bottom = (
        min(layer.shape[1], x + radius + 1),
        min(layer.shape[0], y + radius + 1),
    )
    if left >= right or top >= bottom:
        return
    yy, xx = np.mgrid[top:bottom, left:right].astype(np.float32)
    d2 = ((xx - float(cx)) ** 2 + (yy - float(cy)) ** 2) / radius**2
    weight = np.maximum(0, 1 - d2) ** 2 * (radius * 0.117)
    mx = xx - float(curve[0]) * weight
    my = yy - float(curve[1]) * weight
    layer[top:bottom, left:right] = cv2.remap(layer, mx, my, cv2.INTER_LINEAR)


class Elbow:
    def __init__(self, forearm, elbow, wrist, radius):
        # Làm việc trong lớp cẳng tay, không đụng đến cổ tay hay bàn tay.
        self.cx, self.cy = forearm.anchor
        self.radius = radius
        h, w = forearm.image.shape[:2]
        x0, y0 = max(0, int(self.cx - radius)), max(0, int(self.cy - radius))
        x1, y1 = (
            min(w, math.ceil(self.cx + radius)),
            min(h, math.ceil(self.cy + radius)),
        )
        self.region = np.s_[y0:y1, x0:x1]
        self.y, self.x = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        self.x -= self.cx
        self.y -= self.cy
        vx, vy = wrist - elbow
        along = (vx * self.x + vy * self.y) / math.hypot(vx, vy)
        d = np.hypot(self.x, self.y)
        # Mép vải phía bắp tay theo góc bắp tay, phía cổ tay xoay cùng
        # cẳng tay. Chuyển góc liên tục trong dải giữa hai phần.
        self.weight = np.clip(0.5 - 0.6 * along / radius, 0, 1).astype(np.float32)
        self.fade = np.clip((radius - d) / (0.35 * radius), 0, 1)[..., None]

    def deform(self, texture, fore, upper):
        turn = math.radians(angle_diff(fore, upper))
        if abs(turn) < 1e-5:
            return texture
        angle = self.weight * turn
        c, s = np.cos(angle), np.sin(angle)
        mx = self.x * c - self.y * s + float(self.cx)
        my = self.x * s + self.y * c + float(self.cy)
        bent = cv2.remap(texture, mx, my, cv2.INTER_LINEAR)
        out = texture.copy()
        patch = out[self.region]
        # Không kéo nền vào đường may hoặc thay đổi mặt nạ dùng tính điểm.
        blend = self.fade * ((bent[..., 3:] == 255) & (patch[..., 3:] == 255))
        patch[:] = np.rint(patch * (1 - blend) + bent * blend)
        return out
