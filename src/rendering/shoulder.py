"""Biến dạng phần vải nối vai với tay áo trong hệ tọa độ của bắp tay."""

import math

import cv2
import numpy as np

from src.motion.kinematics import angle_diff


def _smooth(value):
    t = np.clip(value, 0, 1) if isinstance(value, np.ndarray) else min(1.0, max(0.0, value))
    return t * t * (3 - 2 * t)


class SpreadShoulder:
    """Bo đầu bắp tay ở tư thế dang ngang, nơi ảnh gốc không có khe nách."""

    def __init__(self, part, dx, dy):
        length = np.hypot(dx, dy)
        direction = np.array([dx, dy]) / length
        normal = np.array([-direction[1], direction[0]]) * np.sign(dx)
        # Đo lát cắt phía ngoài vai, cách xa dây áo và khớp khuỷu.
        start = length * 0.38
        offsets = np.arange(-int(0.6 * length), int(0.6 * length) + 1)
        points = part.anchor + start * direction + offsets[:, None] * normal
        x, y = np.rint(points).astype(int).T
        h, w = part.image.shape[:2]
        inside = (x >= 0) & (x < w) & (y >= 0) & (y < h)
        solid = inside & (part.image[y.clip(0, h - 1), x.clip(0, w - 1), 3] > 127)
        mid = len(offsets) // 2
        lo = int(np.logical_and.accumulate(solid[:mid][::-1]).sum())
        hi = int(np.logical_and.accumulate(solid[mid:]).sum())
        self.outlined = False
        self.enabled = min(lo, hi) >= 3
        if not self.enabled:
            return
        radius = (lo + hi) / 2
        pad = round(radius + max(0, -min(part.anchor)) + 2)
        self.anchor = np.add(part.anchor, pad)
        self.base = cv2.copyMakeBorder(part.premultiplied, pad, pad, pad, pad, cv2.BORDER_CONSTANT)
        yy, xx = np.indices(self.base.shape[:2], dtype=np.float32)
        px, py = xx - self.anchor[0], yy - self.anchor[1]
        u = px * direction[0] + py * direction[1]
        v = px * normal[0] + py * normal[1]
        # Nội suy bằng màu dọc bắp tay. Chỉ thay vùng gần đường cắt,
        # phần còn lại của tay áo và khớp khuỷu giữ nguyên.
        center = (hi - lo - 1) / 2
        inset = _smooth((start - u) / start)
        across = v - center * (1 - inset)
        distance = np.hypot(across, np.minimum(0, u - start) * radius / (start + 0.76 * radius))
        alpha = np.clip(radius + 0.5 - distance, 0, 1)
        offset = np.clip(across + center, -lo + 1, hi - 2)
        sx, sy = part.anchor + start * direction
        sample = cv2.remap(
            part.premultiplied, (sx + normal[0] * offset).astype(np.float32),
            (sy + normal[1] * offset).astype(np.float32), cv2.INTER_LINEAR,
        )
        # Khi nét viền đen bao quanh tay áo trắng, khép đầu đường viền
        # theo cung vai. Lấy mẫu theo bán kính thay vì sao chép dải trắng
        # xuyên qua nét đen ở đầu khớp.
        profile = part.image[y[solid], x[solid], :3]
        band = max(1, min(lo, hi) // 3)
        edge = np.concatenate((profile[:band], profile[-band:]))
        if np.median(edge) < 90 and np.median(profile[len(profile) // 2]) > 170:
            self.outlined = True
            self.inner = np.median(
                profile[len(profile) // 2 - 1 : len(profile) // 2 + 2], axis=0
            )
            self.line_radius = max(1, round(radius * 0.34))
            rim = np.clip(center + np.copysign(distance, across), -lo + 1, hi - 2)
            sample = cv2.remap(
                part.premultiplied,
                (sx + normal[0] * rim).astype(np.float32),
                (sy + normal[1] * rim).astype(np.float32),
                cv2.INTER_LINEAR,
            )
        mask = _smooth((start - u) / max(1, 0.13 * length))[..., None]
        self.cap = np.rint(
            self.base * (1 - mask) + sample * (alpha[..., None] * mask)
        ).astype(np.uint8)

    def deform(self, texture, anchor, arm_angle, torso_angle):
        turn = abs(angle_diff(arm_angle, torso_angle))
        if not self.enabled or turn < 1e-5:
            return texture, anchor
        weight = _smooth(turn / 12)
        if weight == 1:
            return self.cap, self.anchor
        return cv2.addWeighted(self.base, 1 - weight, self.cap, weight, 0), self.anchor


class PlainSleeve(SpreadShoulder):
    """Tay áo liền màu của hình vẽ. Đo bề rộng trên ảnh trước khi chia lớp."""

    @classmethod
    def fit(cls, part, torso, bgra, shoulder, dx, dy):
        length = math.hypot(dx, dy)
        sign = 1 if dx > 0 else -1
        along = np.array([dx, dy]) / length
        normal = sign * np.array([-along[1], along[0]])
        # Lấy mẫu giữa ống tay, tránh đường cắt ở nách và da sát khuỷu.
        offsets = np.arange(-round(0.72 * length), round(0.72 * length) + 1)
        probes = shoulder + np.linspace(0.41, 0.64, 5)[:, None] * (dx, dy)
        points = probes[:, None, :] + offsets[:, None] * normal
        samples = cv2.remap(bgra, points.astype(np.float32), None, cv2.INTER_NEAREST)
        mid = len(offsets) // 2
        mask = samples[..., 3] >= 128
        above = np.logical_and.accumulate(mask[:, :mid][:, ::-1], axis=1).sum(axis=1)
        below = np.logical_and.accumulate(mask[:, mid:], axis=1).sum(axis=1)
        lo, hi = np.median(above), np.median(below)
        if min(lo, hi) < 3 or max(lo, hi) >= mid or not np.all(mask[:, mid]):
            return None
        # Mép thân sau khi đệm có thể lệch vài pixel so với eo. Đo trực
        # tiếp trên lớp đang ghép, lùi nửa điểm ảnh để không lộ nền.
        sx, sy = shoulder - torso.origin
        r = (lo + hi) / 2
        rows = (
            torso.image[max(0, round(sy + 0.88 * r)) : round(sy + 1.63 * r), :, 3]
            >= 128
        )
        rows = rows[rows.any(axis=1)]
        if len(rows) < 2:
            return None
        edge = (
            rows.argmax(axis=1)
            if sign < 0
            else rows.shape[1] - 1 - rows[:, ::-1].argmax(axis=1)
        )
        flank = np.percentile((edge - sx) * sign, 15) - 0.5
        if not -0.25 * length <= flank < 0.32 * length:
            return None
        # Không đè lên họa tiết hoặc nét viền đậm.
        band = samples[:, int(mid - lo + 1) : int(mid + hi - 1), :3]
        color = np.median(band, axis=(0, 1))
        if np.percentile(np.abs(band - color).max(axis=2), 90) > 22:
            return None
        lines = np.arange(len(samples))
        rim = samples[lines, mid - above, :3], samples[lines, mid + below - 1, :3]
        if any(np.median((color - pixels).max(axis=1)) > 64 for pixels in rim):
            return None
        x, y = np.rint(shoulder + (-sign * 0.24 * length, 0.27 * length)).astype(int)
        if not (0 <= x < bgra.shape[1] and 0 <= y < bgra.shape[0]):
            return None
        if bgra[y, x, 3] < 240 or np.max(np.abs(bgra[y, x, :3] - color)) > 22:
            return None
        return cls(part, along, normal, sign, length, flank, lo, hi, color)

    def __init__(self, part, along, normal, sign, length, flank, lo, hi, color):
        self.enabled = True
        self.outlined = False
        self.sign = sign
        self.angle = math.atan2(along[1], abs(along[0]))
        self.radius = float((hi + lo) / 2)
        self.edge = float(flank)
        self.color = np.array([*color, 255], np.float32)
        pad = math.ceil(self.radius * 1.6)
        self.anchor = np.add(part.anchor, pad)
        self.base = cv2.copyMakeBorder(
            part.premultiplied, pad, pad, pad, pad, cv2.BORDER_CONSTANT
        )
        yy, xx = np.indices(self.base.shape[:2], np.float32)
        xx -= float(self.anchor[0])
        yy -= float(self.anchor[1])
        self.u = u = xx * float(along[0]) + yy * float(along[1])
        self.v = v = xx * float(normal[0]) + yy * float(normal[1])
        # Thu nhẹ về vai, trả dần về đúng trục và bề rộng ở cửa tay áo.
        t = _smooth(u / (0.6 * length))
        center = float(hi - lo - 1) * 0.5 * t
        self.arm = np.hypot(v - center, np.minimum(u, 0)) - self.radius * (
            0.84 + 0.16 * t
        )
        self.blend = _smooth((0.63 * length - u) / (0.17 * length))
        # Nội suy vị trí đường viền thay vì trộn hai hình bán trong suốt
        # lúc tay mới nhấc khỏi dáng gốc.
        mask = np.uint8(self.base[..., 3] >= 128)
        inside = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
        outside = cv2.distanceTransform(1 - mask, cv2.DIST_L2, 5)
        self.rest = outside - inside + mask - 0.5
        soft = (self.base[..., 3] > 0) & (self.base[..., 3] < 255)
        self.rest[soft] = 0.5 - self.base[soft, 3] / 255
        # Gối mép áo dưới nách khi vừa xoay. Phần chồng nằm trong thân
        # ở dáng gốc và thu lại trước khi khuỷu đưa qua ngực.
        lap = np.maximum(np.abs(sign * xx - self.edge) - 0.36 * self.radius, -yy)
        self.rest = np.minimum(self.rest, np.maximum(lap, yy - float(hi)))

    def deform(self, texture, anchor, arm_angle, torso_angle):
        turn = self.sign * angle_diff(arm_angle, torso_angle)
        if abs(turn) < 1e-5:
            return texture, anchor
        direction = self.angle + math.radians(turn)
        c, s = math.cos(direction), math.sin(direction)
        x = c * self.u - s * self.v
        y = s * self.u + c * self.v
        # Nối hai đường biên theo khoảng cách tới sườn và bắp tay.
        # Vùng chuyển tiếp nằm ở phía dưới vai, thu dần khi cánh tay hạ.
        span = self.radius * 1.05
        side = np.maximum(x - self.edge, -y)
        radius = np.maximum(0, span - np.abs(side - self.arm))
        gap = np.minimum(self.arm, side) - radius**2 / (4 * span)
        bridge = np.maximum(
            gap, np.maximum(self.edge - 0.65 * self.radius - x, y - 1.55 * self.radius)
        )
        target = self.arm + np.minimum(0, bridge - self.arm) * _smooth(
            (-s + 0.35) / 0.65
        )
        ease = _smooth(abs(turn) / 16)
        distance = cv2.addWeighted(self.rest, 1 - ease, target, ease, 0)
        alpha = np.clip(0.5 - distance, 0, 1)[..., None]
        mix = self.blend[..., None] * _smooth(abs(turn) / 3)
        result = self.base * (1 - mix) + self.color * (alpha * mix)
        return np.rint(result).astype(np.uint8), self.anchor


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
        # Ở nách, hai lớp tách nhau ngay khi xoay lệch một điểm ảnh.
        # Đo độ dịch chuyển theo bán kính để nối vải trước khi lộ nền.
        self.seam = r * _smooth(self.y / self.width)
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
        influence = np.maximum(_smooth(abs(turn) / 0.29), _smooth(self.seam * abs(turn)))
        influence *= _smooth((math.pi - abs(turn)) / 0.44)
        weight = self.fade * influence * _smooth((u + 1.05) / 0.58)
        weight *= 1 - _smooth((-direction - 1.18) * 2.3) * _smooth(0.6 - v) * _smooth(0.45 - u)
        weight *= 1 - _smooth((direction - 0.9) * 2.5) * _smooth(v / 1.2) * _smooth((0.3 - u) / 0.6)
        out = cv2.copyMakeBorder(texture, *self.padding, cv2.BORDER_CONSTANT)
        area = out[self.area]
        alpha = (weight * self._coverage(x, y, turn))[..., None]
        area[:] = np.rint(area * (1 - weight[..., None]) + patch * alpha)
        return out, self.anchor
