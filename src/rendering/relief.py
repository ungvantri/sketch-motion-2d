"""Bề mặt nổi từ alpha của từng ảnh con. Đơn vị chiều sâu là pixel ảnh làm việc."""

import math

import cv2
import numpy as np


class Relief:
    """Dựng một lần khi có ảnh con mới. Các khớp vẫn gắn vào mặt phẳng gốc."""

    def __init__(self, image):
        alpha = cv2.extractChannel(image, 3)
        # Thêm lề để đo được khoảng cách ở những chỗ nét vẽ chạm cạnh ảnh con.
        inside = cv2.copyMakeBorder(
            (alpha > 64).astype(np.uint8), 1, 1, 1, 1, cv2.BORDER_CONSTANT
        )
        distance = cv2.distanceTransform(inside, cv2.DIST_L2, 5)[1:-1, 1:-1]
        radius = max(1.0, float(distance.max()))
        self.thickness = min(41.0, 0.68 * radius)
        self.y, self.x = np.indices(alpha.shape, dtype=np.float32)

        # Tiết diện parabol, thấp ở viền. Làm mềm đỉnh để tránh nếp gấp trên đường giữa.
        relief = distance * (1.55 - 0.76 * distance / radius)
        relief = cv2.GaussianBlur(
            relief, (0, 0), max(1.0, radius * 0.20), borderType=cv2.BORDER_CONSTANT
        )
        dome = np.minimum(np.maximum(0, distance - 5), radius * 0.52)
        self.height = cv2.GaussianBlur(dome, (0, 0), max(1.2, radius * 0.11))
        self.height = np.minimum(self.height, distance * 0.65)
        dx = -cv2.Sobel(relief, cv2.CV_32F, 1, 0, scale=0.125)
        dy = -cv2.Sobel(relief, cv2.CV_32F, 0, 1, scale=0.125)
        norm = 1 / np.sqrt(dx * dx + dy * dy + 1)
        self.normals = cv2.merge((dx * norm, dy * norm, norm))
        # Màu vật liệu ở sườn lấy từ vùng đặc, tránh viền mực đen và màu nền.
        material = image[distance >= max(1, radius * 0.30), :3]
        self.tint = np.mean(material, axis=0) if len(material) else np.zeros(3)
        self.alpha = alpha

    def surface(self, texture, angle, camera, depth):
        """Ánh sáng từ trên bên trái màn hình. Xoay hướng sáng về hệ cục bộ của lớp."""
        a = math.radians(angle)
        c, s = math.cos(a), math.sin(a)
        # Tọa độ đọc màu dịch theo độ cao, không dịch chân đế và đường viền.
        offset = self.height * camera.s
        face = cv2.remap(
            texture, self.x - offset * c, self.y + offset * s, cv2.INTER_LINEAR
        )
        lx, ly = -0.46 * camera.c - 0.66 * camera.s, -0.60
        lz = 0.66 * camera.c - 0.46 * camera.s
        direction = np.float32([[c * lx + s * ly, c * ly - s * lx, lz]])
        diffuse = cv2.transform(self.normals, direction)
        light = np.clip(
            0.63 + 0.54 * diffuse + min(0.04, max(-0.12, depth * 0.0015)), 0.53, 1.05
        )
        # Chỉ dịch họa tiết. Mặt trước luôn giữ độ phủ gốc kể cả nét bán trong suốt.
        face = cv2.multiply(
            face, cv2.merge((light, light, light, light)), dtype=cv2.CV_8U
        )
        cv2.insertChannel(self.alpha, face, 3)
        return cv2.cvtColor(face, cv2.COLOR_RGBA2mRGBA)

    def extrude(self, layer, x, y, camera, width):
        """Quét đường bao tới mặt sau, chỉ đắp chỗ nhìn thấy cạnh bên."""
        travel = -self.thickness * camera.s
        extent = math.ceil(abs(travel))
        if not extent:
            return layer, x, y
        left = min(x, extent) if travel < 0 else 0
        right = min(width - x - layer.shape[1], extent) if travel > 0 else 0
        face = cv2.copyMakeBorder(layer, 0, 0, left, right, cv2.BORDER_CONSTANT)
        alpha = cv2.extractChannel(face, 3)

        # Độ phủ liên tục khi góc nhìn qua ranh giới hai pixel.
        def sweep(n):
            kernel = np.ones((1, n + 1), np.uint8)
            return cv2.dilate(alpha, kernel, anchor=(0 if travel < 0 else n, 0))

        amount = abs(travel) - extent + 1
        union = cv2.addWeighted(sweep(extent - 1), 1 - amount, sweep(extent), amount, 0)
        extra = cv2.subtract(union, alpha)
        # Mặt bên nhận sáng theo độ nghiêng của viền trên từng hàng.
        span = extent * 2 + 9
        rough = cv2.blur(face, (span, 13), borderType=cv2.BORDER_CONSTANT)
        slope = cv2.Sobel(
            cv2.extractChannel(rough, 3), cv2.CV_32F, 0, 1, scale=span / 2040
        )
        shade = np.clip((0.77 if travel < 0 else 0.56) + 0.125 * slope, 0.32, 0.94)
        rim = cv2.erode(
            union,
            np.ones((3, 3), np.uint8),
            borderType=cv2.BORDER_CONSTANT,
            borderValue=0,
        )
        shade *= 0.32 + 0.68 * (rim / np.float32(255))
        solid = cv2.cvtColor(rough, cv2.COLOR_mRGBA2RGBA)
        base = cv2.addWeighted(
            solid, 0.52, np.full_like(solid, (*self.tint, 255)), 0.48, 9
        )
        factor = shade * (extra / np.float32(255))
        wall = cv2.multiply(
            base, cv2.merge((factor, factor, factor, factor)), dtype=cv2.CV_8U
        )
        cv2.insertChannel(extra, wall, 3)
        return cv2.add(face, wall), x - left, y


def cast_shadow(frame, union, alpha, x, y):
    """Chiếu bóng mềm xuống các lớp đã vẽ. Bỏ qua phông và không làm đổi alpha."""
    x, y = x + 5, y + 8
    w = min(frame.shape[1] - x, alpha.shape[1])
    h = min(frame.shape[0] - y, alpha.shape[0])
    if w <= 0 or h <= 0:
        return
    area = np.s_[y : y + h, x : x + w]
    if not cv2.countNonZero(union[area]):
        return
    shadow = cv2.GaussianBlur(
        alpha[:h, :w], (11, 11), 3, borderType=cv2.BORDER_CONSTANT
    )
    occluded = cv2.multiply(shadow, union[area], scale=0.28 / 255)
    amount = cv2.cvtColor(cv2.bitwise_not(occluded), cv2.COLOR_GRAY2BGR)
    cv2.multiply(frame[area], amount, dst=frame[area], scale=1 / 255)
