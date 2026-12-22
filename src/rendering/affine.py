"""Biến đổi affine: xoay ảnh con quanh điểm neo rồi đặt vào khớp đích."""

import cv2
import numpy as np


def part_matrix(anchor, joint_dst, delta_deg, scale=1.0):
    """Ma trận affine 2x3 đưa ảnh con từ tư thế gốc sang tư thế mới.

    Công thức (mục 3.2.5):  p' = A + R(delta) * S * (p - a)
        a = điểm neo trong ảnh con      A = vị trí khớp đích trên màn hình
    Gộp lại dạng p' = M*p + b, với M = R*S và b = A - M*a.
    """
    t = np.deg2rad(delta_deg)
    c, s = np.cos(t), np.sin(t)
    M = scale * np.array([[c, -s], [s, c]])
    a = np.asarray(anchor, float)
    A = np.asarray(joint_dst, float)
    b = A - M @ a
    return np.hstack([M, b.reshape(2, 1)])  # ma trận 2x3 cho OpenCV


def apply_to_point(matrix, point):
    """Biến đổi một điểm (x, y) bằng ma trận 2x3."""
    x, y = point
    return matrix @ np.array([x, y, 1.0])


def warp_part(part_bgra, matrix, out_w, out_h):
    """Nội suy màu đã nhân alpha để nền trong suốt không lem vào nét vẽ."""
    src = part_bgra.astype(np.float32)
    src[..., :3] *= src[..., 3:] / 255
    out = cv2.warpAffine(
        src,
        matrix,
        (out_w, out_h),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(0, 0, 0, 0),
    )
    out[..., :3] *= 255 / np.maximum(out[..., 3:], 1e-6)
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


def warp_part_roi(part_bgra, matrix, out_w, out_h, *, premultiplied=False):
    """Chỉ nội suy trong hộp bao, giữ nguyên kiểu alpha của ảnh đầu vào.

    Ảnh con thường chỉ chiếm một vùng nhỏ của khung hình; xử lý cả khung cho từng ảnh con
    rất lãng phí. Trả về (ảnh vùng, x0, y0) với (x0, y0) là góc trên-trái của vùng trên khung,
    hoặc None nếu ảnh con nằm hoàn toàn ngoài khung.
    """
    h, w = part_bgra.shape[:2]
    corners = np.array([[-1, -1], [w, -1], [w, h], [-1, h]], float)
    perspective = matrix.shape == (3, 3)
    if perspective:
        moved = cv2.perspectiveTransform(corners[None], matrix)[0]
    else:
        moved = corners @ matrix[:, :2].T + matrix[:, 2]
    x0 = max(int(np.floor(moved[:, 0].min())), 0)
    y0 = max(int(np.floor(moved[:, 1].min())), 0)
    x1 = min(int(np.ceil(moved[:, 0].max())) + 1, out_w)
    y1 = min(int(np.ceil(moved[:, 1].max())) + 1, out_h)
    if x1 <= x0 or y1 <= y0:
        return None
    shifted = matrix.copy()
    if perspective:
        if not premultiplied:
            raise ValueError("Chiếu phối cảnh cần ảnh con đã nhân alpha.")
        shifted[:2] -= np.array([[x0], [y0]]) * shifted[2]
        roi = cv2.warpPerspective(part_bgra, shifted, (x1 - x0, y1 - y0))
    else:
        shifted[:, 2] -= (x0, y0)
        if premultiplied:
            roi = cv2.warpAffine(part_bgra, shifted, (x1 - x0, y1 - y0))
        else:
            roi = warp_part(part_bgra, shifted, x1 - x0, y1 - y0)
    return roi, x0, y0
