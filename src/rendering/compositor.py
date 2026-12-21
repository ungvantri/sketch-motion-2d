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


def render_character(parts, skeleton, joints, deltas, background, *, forearms=None):
    """Biến dạng từng ảnh con theo tư thế mới rồi ghép lên nền.

    Trả về khung BGR và alpha toàn thân. Khi chơi đập chuột, giữ cả vùng alpha
    cẳng tay và góc trên trái từng vùng trong cùng hệ tọa độ sân khấu.
    """
    h, w = background.shape[:2]
    frame = background.copy()
    union = np.zeros((h, w), np.uint8)
    bone = {b["name"]: b for b in skeleton.bones}

    for name in DRAW_ORDER:
        if name not in parts:
            continue
        part, b = parts[name], bone[name]
        M = part_matrix(part.anchor, joints[b["start"]], deltas[name])
        warped = warp_part_roi(part.image, M, w, h)  # chỉ xử lý vùng ảnh con chiếm
        if warped is None:
            continue
        layer, x0, y0 = warped
        ys, xs = slice(y0, y0 + layer.shape[0]), slice(x0, x0 + layer.shape[1])
        frame[ys, xs] = alpha_over(frame[ys, xs], layer)
        # Alpha tổng hợp theo đúng thứ tự ghép màu. Hai lớp mờ cộng dồn độ phủ.
        region = union[ys, xs]
        opacity = layer[..., 3]
        if forearms is not None and name.startswith("forearm_"):
            forearms[name[-1]] = (opacity, x0, y0)
        region[:] = opacity + cv2.multiply(region, 255 - opacity, scale=1 / 255)
    return frame, union


def character_bbox(alpha, threshold=ALPHA_THRESHOLD):
    """Hộp bao (x, y, rộng, cao) của vùng nhân vật; None nếu không có gì."""
    box = cv2.boundingRect(cv2.compare(alpha, threshold, cv2.CMP_GT))
    return box if box[2] else None
