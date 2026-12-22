"""Sân khấu 2.5D. Mỗi ảnh con là một mặt phẳng nghiêng nối hai khớp trong không gian."""

import math
from dataclasses import dataclass

import cv2
import numpy as np

MAX_YAW = 42
PAN_PX = 96


@dataclass
class StageView:
    enabled: bool = False
    yaw: float | None = None  # độ, None để máy quay tự di chuyển

    def angle(self, seconds):
        if self.yaw is not None:
            return self.yaw
        return 34 * math.sin(math.tau * seconds / 8)

    def turn(self, degrees, seconds):
        self.enabled = True
        self.yaw = max(-MAX_YAW, min(MAX_YAW, round(self.angle(seconds)) + degrees))


def joint_depths(skeleton):
    """Độ nổi giả định theo chiều dài xương, đơn vị px. Hông và hai vai cùng mặt thân."""
    lengths = {bone["name"]: bone["length"] for bone in skeleton.bones}
    z = dict.fromkeys(skeleton.rest, 0.0)
    z["head_top"] = 0.22 * lengths["head"]
    for side in "lr":
        z[f"elbow_{side}"] = 0.22 * lengths[f"upper_arm_{side}"]
        z[f"wrist_{side}"] = z[f"elbow_{side}"] + 0.30 * lengths[f"forearm_{side}"]
        z[f"knee_{side}"] = 0.10 * min(
            lengths[f"thigh_{side}"], lengths[f"shin_{side}"]
        )
    return z


class Perspective:
    """Máy quay xoay quanh hông, z dương về phía người xem. X, Y tính từ hông."""

    def __init__(self, root, degrees, depths, width):
        self.root = np.asarray(root, float)
        self.z = depths
        self.s = math.sin(math.radians(degrees))
        self.c = math.cos(math.radians(degrees))
        self.f = max(1100, 1.5 * width)

    def project(self, joints):
        result = {}
        for name, point in joints.items():
            x, y = point - self.root
            z = self.z[name]
            w = 1 + (self.s * x - self.c * z) / self.f
            result[name] = tuple(self.root + ((self.c * x + self.s * z) / w, y / w))
        return result

    def unproject(self, target, name):
        """Đưa đích chuột trên màn hình về mặt phẳng chứa cổ tay cho bài toán IK."""
        u, v = target - self.root
        z = self.z[name]
        x = (u * (1 - self.c * z / self.f) - self.s * z) / (
            self.c - u * self.s / self.f
        )
        y = v * (1 + (self.s * x - self.c * z) / self.f)
        return tuple(self.root + (x, y))

    def plane(self, bone, joints):
        """Độ sâu biến thiên dọc xương. Hai ảnh kề nhau cùng chiếu khớp chung tới một điểm."""
        a, b = bone["start"], bone["end"]
        start, end = joints[a] - self.root, joints[b] - self.root
        axis = end - start
        slope = (self.z[b] - self.z[a]) * axis / max(float(axis @ axis), 1e-9)
        z = np.array([*slope, self.z[a] - slope @ start])
        # Tọa độ đồng nhất (cX + sZ, Y, 1 + (sX - cZ)/f) rồi dời về tâm hông.
        h = np.array([[self.c, 0, 0], [0, 1, 0], [self.s / self.f, 0, 1]])
        h[0] += self.s * z
        h[2] -= self.c / self.f * z
        h[:2] += self.root[:, None] * h[2]
        h[:, 2] -= h[:, :2] @ self.root
        depth = (self.c * (self.z[a] + self.z[b]) - self.s * (start[0] + end[0])) / 2
        return h, depth


def stage_background(backdrop, camera, ground_y, radius):
    """Dịch phông xa ngược hướng nhân vật, thêm bóng mềm riêng dưới chân."""
    w = backdrop.shape[1]
    left = PAN_PX * (0.5 + 0.68 * camera.s)
    start = int(left)
    shift = left - start
    end = start + w - PAN_PX
    frame = cv2.addWeighted(
        backdrop[:, start:end], 1 - shift, backdrop[:, start + 1 : end + 1], shift, 0
    )
    x, y = round(camera.root[0]), round(ground_y)
    rx, ry = radius, max(6, round(radius * 0.14))
    x0, x1 = max(0, x - rx), min(frame.shape[1], x + rx)
    y0, y1 = max(0, y - ry), min(frame.shape[0], y + ry)
    if x1 > x0 and y1 > y0:
        dy, dx = np.ogrid[y0:y1, x0:x1]
        falloff = np.maximum(0, 1 - ((dx - x) / rx) ** 2 - ((dy - y) / ry) ** 2)
        view = frame[y0:y1, x0:x1]
        view[:] = view * (1 - 0.32 * falloff[..., None] ** 2)
    return frame


def enlarge_background(background):
    """Chuẩn bị một lần khi đổi cảnh, chừa lề cho máy quay."""
    h, w = background.shape[:2]
    pad = round(h * PAN_PX / (2 * w))
    wide = cv2.resize(
        background, (w + PAN_PX, h + 2 * pad), interpolation=cv2.INTER_LINEAR
    )
    return wide[pad : pad + h]
