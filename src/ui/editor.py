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

    def stroke(self, p0, p1, thickness=4):
        cv2.line(self.img, p0, p1, (20, 20, 20), thickness, cv2.LINE_AA)

    def clear(self):
        self.img[:] = 255


class MaskEditor:
    """Ảnh xem trước thường khác kích thước ảnh làm việc, nên phải đổi tọa độ chuột."""

    def __init__(self, mask, scale, dx, dy):
        self.mask = mask
        self.scale, self.dx, self.dy = scale, dx, dy    # cùng phép đổi ở resize_keep_ratio

    def screen_to_image(self, sx, sy):
        """Tọa độ trên màn hình -> tọa độ ảnh làm việc: ((x - dx) / s, (y - dy) / s)."""
        return (sx - self.dx) / self.scale, (sy - self.dy) / self.scale

    def paint(self, sx, sy, radius=5, add=True):
        """Tô (add=True) hoặc xóa (add=False) một chấm tròn. Ngoài ảnh thì bỏ qua."""
        x, y = self.screen_to_image(sx, sy)
        h, w = self.mask.shape
        if not (0 <= x < w and 0 <= y < h):             # chuột nằm ở phần lề
            return False
        cv2.circle(self.mask, (int(x), int(y)), radius, 255 if add else 0, -1)
        return True


class JointEditor:
    """Kéo thả các khớp: bấm gần một khớp thì chọn nó, kéo chuột thì khớp đi theo."""

    def __init__(self, joints, view=None, pick_radius=14):
        self.joints = {k: [float(v[0]), float(v[1])] for k, v in joints.items()}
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
            self.joints[self.selected] = list(self.view.to_image(sx, sy))

    def release(self):
        self.selected = None

    def result(self):
        return {k: (v[0], v[1]) for k, v in self.joints.items()}
