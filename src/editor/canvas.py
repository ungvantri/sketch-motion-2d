"""Các thao tác chỉnh sửa bằng chuột: vẽ nhân vật, tô/xóa mặt nạ, kéo thả khớp.

Các lớp ở đây KHÔNG phụ thuộc PyGame nên kiểm thử được mà không cần mở cửa sổ.
"""

import math

import cv2
import numpy as np


class View:
    """Phép đổi tọa độ giữa ảnh làm việc và ảnh xem trước (cùng s, dx, dy của resize_keep_ratio)."""

    def __init__(self, scale=1.0, dx=0, dy=0):
        self.scale, self.dx, self.dy = scale, dx, dy

    def to_image(self, sx, sy):
        return (sx - self.dx) / self.scale, (sy - self.dy) / self.scale

    def to_screen(self, x, y):
        return x * self.scale + self.dx, y * self.scale + self.dy


class DrawingCanvas:
    """Giấy trắng để người dùng vẽ nhân vật trực tiếp bằng chuột."""

    def __init__(self, w, h):
        self.img = np.full((h, w, 3), 255, np.uint8)

    def stroke(self, p0, p1, thickness=4, color=(20, 20, 20)):
        cv2.line(self.img, p0, p1, color, thickness, cv2.LINE_AA)

    def clear(self):
        self.img[:] = 255


class MaskEditor:
    """Ảnh xem trước thường khác kích thước ảnh làm việc, nên phải đổi tọa độ chuột."""

    def __init__(self, mask, scale, dx, dy, bounds=None, alpha=None):
        self.mask = mask
        self.scale, self.dx, self.dy = scale, dx, dy  # cùng phép đổi ở resize_keep_ratio
        self.bounds = bounds or (0, 0, mask.shape[1], mask.shape[0])
        self.alpha = alpha

    def screen_to_image(self, sx, sy):
        """Tọa độ trên màn hình -> tọa độ ảnh làm việc: ((x - dx) / s, (y - dy) / s)."""
        return (sx - self.dx) / self.scale, (sy - self.dy) / self.scale

    def _point(self, sx, sy):
        x, y = self.screen_to_image(sx, sy)
        left, top, w, h = self.bounds
        if left <= x < left + w and top <= y < top + h:
            return int(x) - left, int(y) - top
        return None

    def color_region(self, source, sx, sy, tolerance, add):
        """Chọn vùng liên thông cùng màu và cùng trạng thái mặt nạ với điểm bấm."""
        seed = self._point(sx, sy)
        if seed is None:
            return None
        left, top, w, h = self.bounds
        area = np.s_[top : top + h, left : left + w]
        bounds = np.zeros((h + 2, w + 2), np.uint8)
        blocked = bounds[1:-1, 1:-1]
        blocked[:] = self.mask[area] == (255 if add else 0)
        if self.alpha is not None:
            blocked[self.alpha[area] == 0] = 1
        if blocked[seed[1], seed[0]]:
            return None
        # So màu với điểm gốc để vùng chọn không tràn qua dải chuyển màu.
        flags = 4 | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE | (255 << 8)
        delta = (tolerance,) * 3
        color = np.ascontiguousarray(source[area][..., :3])
        cv2.floodFill(color, bounds, seed, 0, delta, delta, flags)
        region = np.zeros_like(self.mask, dtype=bool)
        region[area] = blocked == 255
        return region

    def paint(self, sx, sy, radius=5, add=True, previous=None):
        """Nối các điểm chuột liên tiếp. Chặn cả tâm và mép cọ ở lề ảnh nguồn."""
        end = self._point(sx, sy)
        if end is None:
            return False
        start = self._point(*previous) if previous is not None else None
        left, top, w, h = self.bounds
        roi = self.mask[top : top + h, left : left + w]
        cv2.line(roi, start or end, end, 255 if add else 0, max(1, 2 * radius))
        if add and self.alpha is not None:
            self.mask[self.alpha == 0] = 0
        return True


class JointEditor:
    """Kéo thả các khớp: bấm gần một khớp thì chọn nó, kéo chuột thì khớp đi theo."""

    def __init__(self, joints, view=None, pick_radius=14):
        self.joints = {k: (float(v[0]), float(v[1])) for k, v in joints.items()}
        self.view, self.pick_radius, self.selected = view or View(), pick_radius, None

    def press(self, sx, sy):
        """Chọn khớp gần con trỏ nhất (trong bán kính chọn, tính theo pixel màn hình)."""
        best, best_d = None, self.pick_radius
        for name, (x, y) in self.joints.items():
            px, py = self.view.to_screen(x, y)
            d = math.hypot(px - sx, py - sy)
            if d <= best_d:
                best, best_d = name, d
        self.selected = best
        return best

    def drag(self, sx, sy):
        if self.selected:
            self.joints[self.selected] = self.view.to_image(sx, sy)

    def release(self):
        self.selected = None

    def result(self):
        return self.joints.copy()
