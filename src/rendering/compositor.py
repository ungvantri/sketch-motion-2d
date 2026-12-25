"""Ghép các ảnh con đã biến đổi thành một khung hình."""

import cv2
import numpy as np

from src.rendering.affine import part_matrix, warp_part_roi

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


def _contact_shifts(parts, skeleton, deltas):
    """Bù chênh lệch giữa hai phép xoay tại mép chung, truyền xuống các xương con."""
    shifts = {}
    for bone in skeleton.bones:
        name, parent = bone["name"], bone["parent"]
        if name not in parts:
            continue
        offset = parts[name].contact
        if offset is not None and parent in parts:
            # Tại tư thế gốc hoặc khi hai lớp xoay cùng góc, hiệu hai ma trận bằng 0.
            a, b = np.radians([deltas[parent], deltas[name]])
            s, c = np.sin(a) - np.sin(b), np.cos(a) - np.cos(b)
            shifts[name] = np.array([[c, -s], [s, c]]) @ offset + shifts.get(parent, 0)
        elif parent in shifts:
            shifts[name] = shifts[parent]
    return shifts


def render_character(parts, skeleton, joints, deltas, background, *, forearms=None):
    """Biến dạng từng ảnh con theo tư thế mới rồi ghép lên nền.

    Trả về khung BGR và alpha toàn thân. Khi chơi đập chuột, giữ cả vùng alpha
    cẳng tay và góc trên trái từng vùng trong cùng hệ tọa độ sân khấu.
    """
    h, w = background.shape[:2]
    frame = background.copy()
    union = np.zeros((h, w), np.uint8)
    bone = {b["name"]: b for b in skeleton.bones}
    shifts = _contact_shifts(parts, skeleton, deltas)

    for name in DRAW_ORDER:
        if name not in parts:
            continue
        part, b = parts[name], bone[name]
        texture, anchor = part.premultiplied, part.anchor
        if part.shoulder is not None:
            texture, anchor = part.shoulder.deform(
                texture, anchor, deltas[name], deltas["torso"]
            )
        M = part_matrix(anchor, joints[b["start"]], deltas[name])
        if name in shifts:
            M[:, 2] += shifts[name]
        warped = warp_part_roi(texture, M, w, h, premultiplied=True)
        if warped is None:
            continue
        layer, x0, y0 = warped
        ys, xs = slice(y0, y0 + layer.shape[0]), slice(x0, x0 + layer.shape[1])
        opacity = cv2.extractChannel(layer, 3)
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
