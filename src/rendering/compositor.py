"""Ghép các ảnh con đã biến đổi thành một khung hình."""

import cv2
import numpy as np

from src.rendering.affine import part_matrix, warp_part_roi
from src.rendering.relief import cast_shadow

ALPHA_THRESHOLD = 10

# Thứ tự vẽ từ SAU ra TRƯỚC (vẽ sau thì nằm đè lên trên)
DRAW_ORDER = [
    "shin_l",
    "shin_r",
    "thigh_l",
    "thigh_r",
    "torso",
    "head",
    "upper_arm_l",
    "upper_arm_r",
    "forearm_l",
    "forearm_r",
]


def alpha_over(background, layer_bgra):
    """Đặt lớp BGRA lên nền BGR đặc:  C = a*Cs + (1-a)*Cb  (mục 2.2.7)."""
    a = layer_bgra[:, :, 3:4].astype(np.float32) / 255.0
    src = layer_bgra[:, :, :3].astype(np.float32)
    out = a * src + (1 - a) * background.astype(np.float32)
    return out.astype(np.uint8)


def render_character(parts, skeleton, joints, deltas, background, *, forearms=None, camera=None):
    """Biến dạng từng ảnh con theo tư thế mới rồi ghép lên nền.

    Trả về khung BGR và alpha toàn thân. Khi chơi đập chuột, giữ cả vùng alpha
    cẳng tay và góc trên trái từng vùng trong cùng hệ tọa độ sân khấu.
    """
    h, w = background.shape[:2]
    frame = background.copy()
    union = np.zeros((h, w), np.uint8)
    bone = {b["name"]: b for b in skeleton.bones}

    order = DRAW_ORDER
    if camera is not None:
        planes = {name: camera.plane(b, joints) for name, b in bone.items()}
        # Chân ở sau quần và tay ở trước áo. Trong mỗi nhóm, vẽ lớp xa trước.
        def depth(name):
            return planes[name][1]

        order = sorted(order[:4], key=depth) + order[4:6] + sorted(order[6:], key=depth)
    for name in order:
        if name not in parts:
            continue
        part, b = parts[name], bone[name]
        M = part_matrix(part.anchor, joints[b["start"]], deltas[name])
        texture = part.premultiplied
        if camera is not None:
            plane, z = planes[name]
            M = plane @ np.vstack((M, (0, 0, 1)))
            texture = part.relief.surface(part.image, deltas[name], camera, z)
        warped = warp_part_roi(texture, M, w, h, premultiplied=True)
        if warped is None:
            continue
        layer, x0, y0 = warped
        if camera is not None:
            layer, x0, y0 = part.relief.extrude(layer, x0, y0, camera, w)
        ys, xs = slice(y0, y0 + layer.shape[0]), slice(x0, x0 + layer.shape[1])
        opacity = cv2.extractChannel(layer, 3)
        if camera is not None and (name in ("head", "torso") or "arm" in name):
            cast_shadow(frame, union, opacity, x0, y0)
        inverse = cv2.bitwise_not(opacity)
        # Màu lớp đã nhân alpha trước nội suy. Chỉ cần làm mờ nền và cộng lớp.
        view = frame[ys, xs]
        cv2.multiply(view, cv2.cvtColor(inverse, cv2.COLOR_GRAY2BGR), dst=view, scale=1 / 255)
        cv2.add(view, cv2.cvtColor(layer, cv2.COLOR_BGRA2BGR), dst=view)
        region = union[ys, xs]
        cv2.multiply(region, inverse, dst=region, scale=1 / 255)
        cv2.add(region, opacity, dst=region)
        if forearms is not None and name.startswith("forearm_"):
            forearms[name[-1]] = (opacity, x0, y0)
    return frame, union


def character_bbox(alpha, threshold=ALPHA_THRESHOLD):
    """Hộp bao (x, y, rộng, cao) của vùng nhân vật; None nếu không có gì."""
    box = cv2.boundingRect(cv2.compare(alpha, threshold, cv2.CMP_GT))
    return box if box[2] else None
