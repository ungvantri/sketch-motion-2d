"""Tách nền hình vẽ và kết hợp mặt nạ đã sửa với alpha nguồn."""

import cv2
import numpy as np


def white_canvas(image):
    """Nền trắng đều của hình màu xuất từ máy, kể cả khi JPEG có nhiễu mép."""
    if image.shape[2] != 3 or min(image.shape[:2]) < 80:
        return False
    border = np.vstack((image[0], image[-1], image[:, 0], image[:, -1]))
    if np.mean(border.min(axis=1) >= 248) < 0.98:
        return False
    sample = image[::3, ::3]
    return np.mean(sample.min(axis=2) >= 248) > 0.48 and np.mean(np.ptp(sample, axis=2) > 45) > 0.035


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


def _side_bars(color):
    """Nhận hai dải đệm đen đồng đều hai bên ảnh dọc đặt trên khung vuông."""
    h, w = color.shape[:2]
    if min(h, w) < 64:
        return None
    active = np.flatnonzero(color.max(axis=(0, 2)) > 18)
    if not len(active):
        return None
    left, right = int(active[0]), int(active[-1]) + 1
    if left < 0.03 * w or abs(left - (w - right)) > 0.02 * w or right - left < 0.32 * w:
        return None
    # Không cắt ảnh tối. Cả hai cạnh bên trong phải là nền sáng.
    if min(np.median(color[:, left]), np.median(color[:, right - 1])) < 155:
        return None
    return left, right


def _central_figure(mask):
    """Loại nét ở mép giấy nằm tách biệt khi đã thấy một hình lớn ở giữa."""
    h, w = mask.shape
    # Nối tạm những nét cách nhau ít để nhận cùng một nhân vật.
    # Khi lọc chỉ chọn lại pixel gốc, không tô đặc các khe nhỏ.
    margin = max(2, round(min(w, h) * 0.012))
    joined = cv2.dilate(mask, None, iterations=margin)
    _, labels, stats, _ = cv2.connectedComponentsWithStats(joined)
    center = np.s_[h // 4 : 3 * h // 4, w // 3 : 2 * w // 3]
    sizes = np.bincount(labels[center].ravel(), minlength=len(stats))
    if len(sizes) < 3 or not sizes[1:].any():
        return mask
    main = 1 + np.argmax(sizes[1:])
    x, y, dx, dy, area = stats[main]
    if dx < w * 0.32 or dy < h * 0.43 or area < mask.size * 0.045:
        return mask
    # Giữ cả phụ kiện, mắt và các nét gần đường bao.
    border = 0.09 * min(h, w)
    a, b, u, v, _ = stats.T
    far = (a + u < x - margin) | (a > x + dx + margin)
    far |= (b + v < y - margin) | (b >= y + dy + margin)
    rim = (a < border) | (b < border) | (a + u > w - border) | (b + v > h - border)
    drop = far | (rim & (sizes == 0))
    drop[main] = False
    return np.where(drop[labels], 0, mask).astype(np.uint8)


def paper_figure(image):
    """Tách nét màu trên giấy sau khi đã cân bằng sáng."""
    # Sau hiệu chỉnh, nền giấy sáng ở cả ba kênh. Giữ màu nhạt chỉ
    # tương phản ở một kênh, ví dụ chì xanh hoặc áo kẻ ô.
    base = _central_figure(character_mask(image))
    low = image[..., :3].min(axis=2)
    if min(low.shape) < 80 or np.median(low) < 225:
        return base
    # Bóng nhăn trên giấy tạo một dải rộng gần màu nền.
    noisy = np.mean((low >= 235) & (low < 240)) > 0.02
    stroke = cv2.compare(low, 230 if noisy else 240, cv2.CMP_LT)
    # Chỉ tăng chiều dọc để không nối ngang qua khe giữa hai chân.
    size = 9 if noisy else 5
    walls = cv2.morphologyEx(
        stroke, cv2.MORPH_CLOSE, np.ones((size, 5), np.uint8), borderValue=0
    )
    candidate = _central_figure(_fill_paper(walls))
    # Không để nền có vân nuốt cả tờ giấy hoặc mất nét đã có.
    old = cv2.countNonZero(base)
    new = cv2.countNonZero(candidate)
    if new > min(4 * old, 0.65 * base.size):
        return base
    if cv2.countNonZero(base & candidate) < old * 0.95:
        return base
    _, _, stats, _ = cv2.connectedComponentsWithStats(candidate)
    if new == 0 or stats[1:, cv2.CC_STAT_AREA].max() < 0.89 * new:
        return base
    return _paper_interior(candidate)


def _paper_interior(mask):
    """Khép thử nét đứt để tìm lòng mặt, áo trắng. Không giữ cầu nối qua nách."""
    size = 2 * round(min(mask.shape) * 0.028) + 1
    kernel = np.ones((size, size), np.uint8)
    walls = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, borderValue=0)
    holes = _fill_paper(walls) & ~walls
    # Không tô vùng giữa chân hoặc khe bên ngoài thân.
    x, y, w, h = cv2.boundingRect(mask)
    _, labels, stats, centers = cv2.connectedComponentsWithStats(holes)
    keep = (
        (stats[:, cv2.CC_STAT_AREA] > 0.008 * w * h)
        & (abs(centers[:, 0] - x - w / 2) < 0.40 * w)
        & (centers[:, 1] < y + 0.68 * h)
        & (stats[:, 1] + stats[:, 3] < y + 0.85 * h)
    )
    keep[0] = False
    return mask | (keep[labels].astype(np.uint8) * 255)


def character_mask(bgr):
    """Mặt nạ nhị phân uint8, 255 là nhân vật. PNG đã tách nền dùng miền alpha > 0."""
    if bgr.shape[2] == 4 and np.any(bgr[..., 3] < 255):
        return np.where(bgr[..., 3] > 0, 255, 0).astype(np.uint8)

    color = bgr[..., :3]
    bars = _side_bars(color)
    if bars:
        left, right = bars
        result = np.zeros(color.shape[:2], np.uint8)
        result[:, left:right] = character_mask(color[:, left:right])
        return result
    walls, paper = _outline(color)
    if not paper:
        return walls
    return _fill_paper(walls)


def _fill_paper(walls):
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
