"""Ghép các ảnh con đã biến đổi thành một khung hình."""

import numpy as np

from src.warping.affine import part_matrix, warp_part_roi

# Thứ tự vẽ từ SAU ra TRƯỚC (vẽ sau thì nằm đè lên trên)
DRAW_ORDER = ["shin_l", "shin_r", "thigh_l", "thigh_r", "torso", "head",
              "upper_arm_l", "upper_arm_r", "forearm_l", "forearm_r"]


def alpha_over(background, layer_bgra):
    """Đặt lớp BGRA lên nền BGR đặc:  C = a*Cs + (1-a)*Cb  (mục 2.2.7)."""
    a = layer_bgra[:, :, 3:4].astype(np.float32) / 255.0
    src = layer_bgra[:, :, :3].astype(np.float32)
    out = a * src + (1 - a) * background.astype(np.float32)
    return out.astype(np.uint8)


def render_character(parts, skeleton, joints, deltas, background):
    """Biến dạng từng ảnh con theo tư thế mới rồi ghép lên nền.

    Trả về (khung hình, alpha_tổng): alpha_tổng là vùng nhân vật để xét va chạm.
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
        warped = warp_part_roi(part.image, M, w, h)      # chỉ xử lý vùng ảnh con chiếm
        if warped is None:
            continue
        layer, x0, y0 = warped
        ys, xs = slice(y0, y0 + layer.shape[0]), slice(x0, x0 + layer.shape[1])
        frame[ys, xs] = alpha_over(frame[ys, xs], layer)
        union[ys, xs] = np.maximum(union[ys, xs], layer[:, :, 3])
    return frame, union


def character_bbox(alpha, threshold=10):
    """Hộp bao (x, y, rộng, cao) của vùng nhân vật; None nếu không có gì."""
    ys, xs = np.nonzero(alpha > threshold)
    if len(xs) == 0:
        return None
    return (int(xs.min()), int(ys.min()),
            int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1))
