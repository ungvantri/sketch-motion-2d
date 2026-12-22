"""Tách nền hình vẽ và kết hợp mặt nạ đã sửa với alpha nguồn."""

import cv2
import numpy as np


def stroke_mask(bgr):
    """Otsu trên ảnh xám. Điểm tối hơn ngưỡng là nét vẽ."""
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    return cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]


def _outline(color):
    """Ước lượng màu nền từ bốn cạnh. Bỏ qua thiểu số nét vẽ chạm mép."""
    border = np.concatenate((color[0], color[-1], color[:, 0], color[:, -1]))
    base = np.median(border, axis=0)
    spread = np.percentile(np.abs(border - base).max(axis=1), 85)
    if spread > 38:
        # Nền không đều. Giữ cách phân ngưỡng mức xám và đóng khe nhỏ trên ảnh giấy.
        walls = cv2.morphologyEx(stroke_mask(color), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        return walls, True
    b, g, r = cv2.split(cv2.absdiff(color, tuple(base)))
    distance = cv2.max(cv2.max(b, g), r)
    threshold = min(40, round(spread * 1.8 + 5))
    strokes = cv2.threshold(distance, threshold, 255, cv2.THRESH_BINARY)[1]
    if spread == 0:
        # Bỏ viền pha màu nền ngay mép ngoài. Nét nhạt đứng riêng vẫn có độ tương phản cục bộ.
        edge = cv2.dilate(distance, None)
        strokes[
            (cv2.erode(strokes, None) == 0)
            & (distance < cv2.convertScaleAbs(edge, alpha=0.45))
        ] = 0
    else:
        _, regions, stats, _ = cv2.connectedComponentsWithStats(strokes)
        keep = stats[:, cv2.CC_STAT_AREA] >= 6
        keep[0] = False
        strokes = np.where(keep[regions], 255, 0).astype(np.uint8)
    # Trên nền màu, vùng kín cùng màu nền có thể là khoảng trống giữa tay và thân.
    if base.min() <= 215:
        return strokes, False
    return _bridge_gaps(strokes, noisy=spread > 15), True


def _bridge_gaps(strokes, noisy):
    """Khép nét đứt ngắn, bỏ các cầu nối kéo dài dọc khe giữa hai chân."""
    walls = strokes.copy()
    line = np.ones((1, 9), np.uint8)
    short = np.ones((1, 3), np.uint8)
    bridge = line[:, :5] if noisy else line
    for direction, run, gap in ((line, short, bridge), (line.T, short.T, bridge.T)):
        thick = cv2.morphologyEx(strokes, cv2.MORPH_OPEN, direction.T)
        thin = cv2.morphologyEx(
            strokes & ~cv2.dilate(thick, run.T), cv2.MORPH_OPEN, run
        )
        walls |= cv2.morphologyEx(thin, cv2.MORPH_CLOSE, gap, borderValue=0)
    return walls


def character_mask(bgr):
    """Mặt nạ nhị phân uint8, 255 là nhân vật. PNG đã tách nền dùng miền alpha > 0."""
    if bgr.shape[2] == 4 and np.any(bgr[..., 3] < 255):
        return np.where(bgr[..., 3] > 0, 255, 0).astype(np.uint8)

    walls, paper = _outline(bgr[..., :3])
    if not paper:
        return walls
    # Viền phụ nối cả bốn biên với điểm gieo, kể cả khi góc ảnh có nét vẽ.
    flood = cv2.copyMakeBorder(walls, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0)
    cv2.floodFill(flood, None, (0, 0), 128, flags=4)
    return cv2.compare(flood[1:-1, 1:-1], 128, cv2.CMP_NE)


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
