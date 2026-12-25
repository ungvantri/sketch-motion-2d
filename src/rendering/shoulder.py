"""Biến dạng phần vải nối vai với tay áo trong hệ tọa độ của bắp tay."""

import math

import cv2
import numpy as np

from src.motion.kinematics import angle_diff


def _smooth(value):
    t = np.clip(value, 0, 1) if isinstance(value, np.ndarray) else min(1.0, max(0.0, value))
    return t * t * (3 - 2 * t)


class Shoulder:
    """Ảnh BGRA vuông quanh khớp, trục x cục bộ hướng ra ngoài ở cả hai bên."""

    def __init__(self, crop, part, sign, angle, thickness, pit_x, pit_y):
        self.texture = cv2.cvtColor(crop, cv2.COLOR_RGBA2mRGBA)
        self.sign, self.angle = sign, float(angle)
        self.width = float(thickness)
        self.edge = float(pit_x + 0.10 * pit_y)
        size = len(crop)
        radius = size // 2
        # Nới khung chứa tay áo cho trường hợp phần vai mở rộng khỏi hộp cắt.
        h, w = part.image.shape[:2]
        x, y = np.rint(part.anchor).astype(int) - radius
        left, top = max(0, -x), max(0, -y)
        self.padding = top, max(0, y + size - h), left, max(0, x + size - w)
        self.anchor = np.add(part.anchor, (left, top))
        self.area = np.s_[y + top : y + top + size, x + left : x + left + size]
        self.cx, self.cy = map(float, np.subtract(part.anchor, (x, y)))
        yy, xx = np.indices((size, size), dtype=np.float32)
        self.x, self.y = (xx - self.cx) * sign, yy - self.cy
        r = np.hypot(self.x, self.y)
        self.fade = _smooth((radius - r) / (0.23 * radius))
        # Gần khuỷu, cả bề rộng tay áo phải xoay cứng cùng xương.
        self.spread = np.arcsin(np.minimum(0.95, 0.9 * self.width / np.maximum(r, 1)))
        self.spread *= _smooth(r / (0.72 * radius))
        self.chest = math.radians(116) - 0.5 * _smooth(r / (0.8 * radius))
        c, s = math.cos(angle), math.sin(angle)
        along, across = self.x * c + self.y * s, self.y * c - self.x * s
        self.arm = np.hypot(across, np.minimum(along, 0)) - self.width

    def _sample(self, source, x, y, turn, direction):
        # Ánh xạ ngược theo góc. Vải sát ngực đi theo thân, dọc bắp tay
        # đi theo xương. Miền giữa hai hướng co giãn liên tục quanh vai.
        phi = np.arctan2(y, x)
        back = math.radians(135)
        lower = _smooth((self.chest - phi) / np.maximum(0.1, self.chest - direction - self.spread))
        upper = _smooth((phi + back) / np.maximum(0.1, direction + back - self.spread))
        rotation = turn * np.where(phi > direction, lower, upper)
        c, s = np.cos(rotation), np.sin(rotation)
        # Nâng nhẹ đường vai sát cổ áo khi dang tay, dừng trước băng tay.
        width = self.width
        lift = 0.18 * width * _smooth(-turn / 1.05) * _smooth((direction + 1.45) / 0.6)
        lift = lift * _smooth(-y / (width * 0.78)) * _smooth(1 - (x / width + 0.18) ** 2 / 1.1)
        sx = self.cx + (x * c + (y + lift) * s) * self.sign
        sy = self.cy + (y + lift) * c - x * s
        return cv2.remap(source, sx, sy, cv2.INTER_LINEAR)

    def _coverage(self, x, y, turn):
        # Hợp mềm hai khoảng cách có dấu tới bắp tay và sườn áo. Chỉ
        # giới hạn mép vải đang căng, không lấp khe nền bằng màu phẳng.
        side = np.maximum(x - self.edge + 0.10 * y, -y - 1.16 * self.width + 0.42 * x)
        band = 0.8 * self.width
        distance = np.minimum(self.arm, side) - np.maximum(0, band - np.abs(self.arm - side)) ** 2 / (4 * band)
        return 1 - _smooth((distance + 1) * 0.5) * _smooth(-turn / 0.45)

    def deform(self, texture, anchor, arm_angle, torso_angle):
        """Trả lớp BGRA đã nhân alpha và điểm neo mới. Không sửa lớp nguồn."""
        turn = math.radians(angle_diff(arm_angle, torso_angle)) * self.sign
        if abs(turn) < 1e-5:
            return texture, anchor
        c, s = math.cos(turn), math.sin(turn)
        x, y = self.x * c - self.y * s, self.y * c + self.x * s
        direction = self.angle + turn
        patch = self._sample(self.texture, x, y, turn, direction)
        # Giữ lớp tay ở phía trước khi tay bắt chéo ngực hoặc giơ sát đầu.
        u, v = x / self.width, y / self.width
        # Hai cách xoay tới góc đối diện phải cho cùng kết quả tại ±180°.
        influence = _smooth(abs(turn) / 0.29) * _smooth((math.pi - abs(turn)) / 0.44)
        weight = self.fade * influence * _smooth((u + 1.05) / 0.58)
        weight *= 1 - _smooth((-direction - 1.18) * 2.3) * _smooth(0.6 - v) * _smooth(0.45 - u)
        weight *= 1 - _smooth((direction - 0.9) * 2.5) * _smooth(v / 1.2) * _smooth((0.3 - u) / 0.6)
        out = cv2.copyMakeBorder(texture, *self.padding, cv2.BORDER_CONSTANT)
        area = out[self.area]
        alpha = (weight * self._coverage(x, y, turn))[..., None]
        area[:] = np.rint(area * (1 - weight[..., None]) + patch * alpha)
        return out, self.anchor
