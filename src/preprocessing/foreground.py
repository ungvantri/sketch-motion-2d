"""Tách nền giấy và kết hợp mặt nạ đã sửa với alpha nguồn."""

import cv2
import numpy as np


def stroke_mask(bgr):
    """Otsu trên ảnh xám. Điểm tối hơn ngưỡng là nét vẽ."""
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    return cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]


def character_mask(bgr):
    """Mặt nạ nhị phân uint8, 255 là nhân vật. PNG đã tách nền dùng miền alpha > 0."""
    if bgr.shape[2] == 4 and np.any(bgr[..., 3] < 255):
        return np.where(bgr[..., 3] > 0, 255, 0).astype(np.uint8)

    strokes = stroke_mask(bgr)
    # Mực màu sáng (da, áo vàng) có thể sáng hơn ngưỡng Otsu. Trên nền
    # sáng gần đồng nhất, thêm các nét có độ bão hòa cao vào biên chắn.
    color = bgr[..., :3]
    border = np.concatenate((color[0], color[-1], color[:, 0], color[:, -1]))
    if np.mean(border.min(axis=1) > 226) > 0.96:
        chroma = np.ptp(color, axis=2)
        strokes[chroma > 42] = 255
    kernel = np.ones((3, 3), np.uint8)
    walls = cv2.morphologyEx(strokes, cv2.MORPH_CLOSE, kernel, iterations=2)
    # Viền phụ nối cả bốn biên với điểm gieo, kể cả khi góc ảnh có nét vẽ.
    flood = cv2.copyMakeBorder(walls, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0)
    cv2.floodFill(flood, None, (0, 0), 128, flags=4)
    return np.where(flood[1:-1, 1:-1] == 128, 0, 255).astype(np.uint8)


def make_bgra(bgr, mask):
    """BGRA cho OpenCV, alpha = alpha nguồn × mặt nạ / 255."""
    if mask.shape != bgr.shape[:2] or mask.dtype != np.uint8:
        raise ValueError("Mặt nạ phải là uint8, cùng chiều cao và chiều rộng với ảnh.")
    out = cv2.cvtColor(bgr, cv2.COLOR_BGR2BGRA)
    if bgr.shape[2] == 4:
        out[..., 3] = cv2.multiply(bgr[..., 3], mask, scale=1 / 255)
    else:
        out[..., 3] = mask
    return out


def make_rgba(bgr, mask):
    """Ảnh bàn giao RGBA uint8 (H, W, 4), đúng thứ tự đỏ, lục, lam, alpha."""
    return cv2.cvtColor(make_bgra(bgr, mask), cv2.COLOR_BGRA2RGBA)
