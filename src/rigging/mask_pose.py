"""Gợi ý vị trí khớp từ hình học của mặt nạ (bán tự động: người dùng kéo thả để sửa).

Giả định (đúng với phạm vi đề tài): nhân vật nhìn chính diện, đối xứng, dang hai tay
ngang vai. Quy ước: _l là bên trái của ẢNH, _r là bên phải của ẢNH.
"""

import cv2
import numpy as np

# Vị trí khớp của nhân vật dang tay (_l/_r theo ẢNH)
REST_JOINTS = {
    "hip": (200, 300),
    "neck": (200, 168),
    "head_top": (200, 95),
    "shoulder_l": (168, 186),
    "elbow_l": (108, 186),
    "wrist_l": (45, 186),
    "shoulder_r": (232, 186),
    "elbow_r": (292, 186),
    "wrist_r": (355, 186),
    "hip_l": (176, 300),
    "knee_l": (176, 378),
    "ankle_l": (176, 452),
    "hip_r": (224, 300),
    "knee_r": (224, 378),
    "ankle_r": (224, 452),
}


def _runs(row_bool):
    """Các đoạn liên tiếp của True trong một hàng pixel -> [(đầu, cuối), ...]."""
    padded = np.concatenate([[0], row_bool.astype(np.int8), [0]])
    edges = np.diff(padded)
    return list(zip(np.nonzero(edges == 1)[0], np.nonzero(edges == -1)[0] - 1))


def face_outline(image, mask):
    """Tìm mảng mặt phẳng màu, có viền kín trong nửa trên của hình vẽ."""
    _, top, _, height = cv2.boundingRect(mask)
    if height < 80:
        return None
    rgb = image[..., :3]
    # Không phụ thuộc màu da. Dừng ở đường mực hoặc nơi màu thay đổi mạnh.
    variation = cv2.dilate(rgb, None) - cv2.erode(rgb, None)
    flat = (variation.max(axis=2) < 39) & (mask >= 128)
    _, labels, stats, _ = cv2.connectedComponentsWithStats(np.uint8(flat))
    for i in np.argsort(-stats[1:, 4]) + 1:
        x, y, w, h, area = stats[i]
        if area < 0.035 * height**2:
            break
        if not (0.23 * height <= h <= 0.43 * height and 0.68 * w < h < 1.35 * w):
            continue
        if y + h > top + 0.51 * height or area < 0.45 * w * h:
            continue
        return (x + w // 2, y + h + round(0.01 * height)), labels == i
    return None


def _trace_arm(on, sx, neck, sign, height):
    """Dò dọc nhánh đi ra khỏi thân, tách khỏi tóc, váy và chân."""
    start = sx + sign * round(0.045 * height)
    expected = neck + 0.025 * height
    path = []
    for x in range(start, on.shape[1] if sign > 0 else -1, sign):
        if x < 0 or x >= on.shape[1]:
            break
        runs = [(l, r) for l, r in _runs(on[:, x]) if r - l < 0.22 * height]
        if not runs:
            break
        a, b = min(runs, key=lambda pair: abs(sum(pair) / 2 - expected))
        if abs((a + b) / 2 - expected) > (0.155 if not path else 0.045) * height:
            break
        expected = (a + b) / 2
        path.append((x, expected))
    if len(path) < 0.08 * height:
        return None
    # Không lấy đầu ngón tay làm cổ tay.
    offset = abs(start - sx)
    reach = abs(path[-1][0] - sx)
    wrist_at = max(1, round(min(0.76 * reach, 0.115 * height)) - offset)
    wrist = path[min(len(path) - 1, wrist_at)]
    elbow = path[max(0, round((wrist_at - offset) / 2))]
    sy = np.clip(2 * elbow[1] - wrist[1], neck + 0.015 * height, neck + 0.09 * height)
    if wrist[1] > neck + 0.12 * height:
        sy = max(sy, neck + 0.065 * height)
    if wrist[1] > sy and abs(elbow[1] - (sy + wrist[1]) / 2) > 0.02 * height:
        elbow = (elbow[0], (sy + wrist[1]) / 2)
    return (sx, sy), elbow, wrist


def _large_drawing(on, y0, y1):
    """Nhân vật đầu lớn, hai tay chéo và hai chân nhìn thấy rõ."""
    height = y1 - y0 + 1
    if height < 80:
        return None
    middle = on[y0 + round(0.55 * height) : y0 + round(0.68 * height)]
    xx = np.nonzero(middle)[1]
    if not len(xx):
        return None
    cx = round(np.median(xx))
    left = cx - np.logical_and.accumulate(on[:, :cx][:, ::-1], axis=1).sum(1)
    right = cx + np.logical_and.accumulate(on[:, cx:], axis=1).sum(1)
    width = np.where(on[:, cx], right - left, 0)
    if np.median(width[y0 + height // 4 : y0 + height // 3]) < 0.27 * height:
        return None
    lo, hi = y0 + round(0.35 * height), y0 + round(0.47 * height)
    neck = lo + int(np.argmin(width[lo:hi]))
    waist = slice(y0 + round(0.57 * height), y0 + round(0.67 * height))
    if not 0.1 * height < width[neck] < 1.2 * np.median(width[waist]):
        return None
    # Chỉ nhận khe kéo dài giữa hai chân, tránh nhầm với nách.
    gaps = _runs(~on[y0 + round(0.61 * height) : y1 + 1, cx])
    gaps = [a for a, b in gaps if b - a > 0.09 * height]
    if not gaps:
        return None
    crotch = y0 + round(0.61 * height) + gaps[0]
    hip = crotch - round(height * 0.04)
    if not 0.17 * height < hip - neck < 0.43 * height:
        return None
    crown = np.flatnonzero(on[:neck, cx])
    top = crown[0] if len(crown) else y0
    points = {"hip": (cx, hip), "neck": (cx, neck), "head_top": (cx, top + 2)}
    for side, sign, edge in (("l", -1, left), ("r", 1, right)):
        sx = round(np.median(edge[waist]))
        arm = _trace_arm(on, sx, neck, sign, height)
        if arm is None:
            return None
        for key, point in zip(("shoulder", "elbow", "wrist"), arm):
            points[f"{key}_{side}"] = point
        # Theo nhánh gần trục giữa nhất, dừng khi bàn chân ngoặt ra ngoài.
        leg = []
        for y in range(crotch, y1 + 1):
            runs = [(a, b) for a, b in _runs(on[y]) if ((a + b) / 2 - cx) * sign > 0]
            if not runs:
                break
            a, b = min(runs, key=lambda pair: abs(sum(pair) / 2 - cx))
            leg.append(((a + b) / 2, y))
        if len(leg) < 0.11 * height:
            return None
        points[f"hip_{side}"] = (leg[len(leg) // 10][0], hip)
        points[f"knee_{side}"] = leg[len(leg) // 3]
        ankle = round(0.82 * (len(leg) - 1))
        foot = np.abs(np.diff([p[0] for p in leg]))
        turns = np.flatnonzero((foot > height * 0.006) & (np.arange(len(foot)) > 0.5 * len(leg)))
        if len(turns):
            ankle = min(ankle, turns[0])
        points[f"ankle_{side}"] = leg[ankle]
    return points


def _spread_pose(on, x0, y0, x1, y1):
    """Tìm hai tay dang theo từng cột và hai chân theo từng hàng độc lập."""
    height, width = y1 - y0 + 1, x1 - x0 + 1
    if height < 80 or width < 0.42 * height:
        return None
    cx = (x0 + x1) / 2
    # Đoạn mảnh ở rìa ảnh phải đi vào thân qua cả cổ tay lẫn khuỷu.
    arms = {}
    for side, outer, sign in (("l", x0, 1), ("r", x1, -1)):
        path = []
        target = y0 + height * 0.4
        for fraction in (0.08, 0.15, 0.22, 0.28):
            x = outer + sign * round(width * fraction)
            runs = _runs(on[:, x])
            centers = [(a + b) / 2 for a, b in runs if b - a < 0.23 * height]
            if not centers:
                break
            y = min(centers, key=lambda v: abs(v - target))
            if not y0 + 0.1 * height < y < y0 + 0.71 * height:
                break
            if path and abs(y - target) > 0.1 * height:
                break
            path.append((x, y))
            target = y
        if len(path) < 2:
            return None
        arms[side] = path

    # Giữ cách đo chính xác đến mép trên bản vẽ tay ngang hình chữ nhật.
    heights = [y for path in arms.values() for _, y in path]
    if np.ptp(heights) < 0.01 * height and max(heights) < y0 + 0.31 * height:
        return None

    # Bám thân dưới hai nách. Khe giữa tay và áo không phải khe chân.
    arm_y = np.mean([path[-1][1] for path in arms.values()])
    waist = []
    for f in (0.08, 0.11, 0.14, 0.17):
        runs = _runs(on[round(arm_y + height * f)])
        mid = [(a, b) for a, b in runs if a <= cx <= b and b - a < 0.68 * width]
        if mid:
            waist.append(mid[0])
    if not waist:
        return None
    left, right = np.median(waist, axis=0)
    cx = (left + right) / 2
    half = np.clip((right - left) / 2, 0.065 * width, 0.18 * width)
    points = {}
    for side, sign in (("l", -1), ("r", 1)):
        path = arms[side]
        wx, wy = path[0]
        ex, ey = path[2] if len(path) >= 3 else path[1]
        sx = cx + sign * half
        px, py = path[-1]
        slope = np.clip((py - wy) / (px - wx), -0.85, 0.85)
        sy = py + slope * (sx - px)
        if not y0 + 0.15 * height < sy < y0 + 0.68 * height:
            return None
        points[f"shoulder_{side}"] = (sx, sy)
        points[f"elbow_{side}"] = (ex, ey)
        points[f"wrist_{side}"] = (wx, wy)

    sy = (points["shoulder_l"][1] + points["shoulder_r"][1]) / 2
    if abs(points["shoulder_l"][1] - points["shoulder_r"][1]) > 0.15 * height:
        return None
    # Kiểm tra khe bền vững, tránh dùng một hàng bị đứt nét làm mốc hông.
    legs = []
    start = round(max(sy + 0.13 * height, y0 + 0.49 * height))
    for y in range(start, y1 + 1, max(1, height // 80)):
        runs = _runs(on[y])
        centers = [(a + b) / 2 for a, b in runs if b - a < 0.34 * width]
        # Hai chân có thể cùng nghiêng. Dò tiếp từ khe ở hàng trước.
        axis = (legs[-1][1] + legs[-1][2]) / 2 if legs else cx
        left_leg = [x for x in centers if x < axis]
        right_leg = [x for x in centers if x > axis]
        if not left_leg or not right_leg or min(right_leg) - max(left_leg) < 0.06 * width:
            if legs and legs[-1][0] - legs[0][0] >= 0.085 * height:
                break
            legs.clear()
            continue
        legs.append((y, max(left_leg), min(right_leg)))
    if not legs or legs[-1][0] - legs[0][0] < 0.085 * height:
        return None
    if legs[-1][0] < y0 + 0.8 * height:
        return None
    hip = legs[0][0] - 0.03 * height
    if hip - sy < 0.085 * height:
        return None
    points["neck"] = (cx, sy - 0.045 * height)
    points["head_top"] = (cx, y0 + 2)
    points["hip"] = (cx, hip)
    for col, side in enumerate("lr", 1):
        points[f"hip_{side}"] = (legs[0][col], hip)
        for joint, f in (("knee", 0.37), ("ankle", 0.83)):
            row = legs[round((len(legs) - 1) * f)]
            points[f"{joint}_{side}"] = (row[col], row[0])
    return points


def suggest_joints(mask, *, chin=None):
    """Từ mặt nạ (255 = nhân vật) trả về dict 15 khớp {tên: (x, y)}."""
    on = mask > 0
    ys, xs = np.nonzero(on)
    if len(xs) == 0:
        raise ValueError("Mặt nạ trống, chưa có nhân vật.")
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    H = y1 - y0 + 1
    spread = _spread_pose(on, int(x0), int(y0), int(x1), int(y1))
    # Khi tóc và má rộng ngang cánh tay, một lát dọc có thể đi qua
    # cả hai. Chỉ ưu tiên dò từ cổ ra nếu vai nằm hẳn phía trên cằm.
    if spread and (chin is None or spread["neck"][1] >= chin - 0.12 * H):
        return spread
    drawing = _large_drawing(on, int(y0), int(y1))
    if drawing or spread:
        return drawing or spread

    # span[y] = khoảng cách từ pixel trái nhất đến phải nhất của hàng y
    span = np.zeros(mask.shape[0])
    for y in range(y0, y1 + 1):
        r = np.nonzero(on[y])[0]
        if len(r):
            span[y] = r.max() - r.min() + 1

    # 1. Dải tay: các hàng rộng bằng ~ sải tay (>= 80% độ rộng lớn nhất)
    band = np.nonzero(span >= 0.8 * span.max())[0]
    a0 = band[0]
    a1 = a0 + np.nonzero(np.diff(band) > 1)[0][0] if np.any(np.diff(band) > 1) else band[-1]
    arm_y = (a0 + a1) / 2

    # 2. Đầu nằm phía trên dải tay. Tâm dọc cx = trung bình x của các hàng đầu
    head_rows = slice(y0, max(a0, y0 + 1))
    cx = xs[(ys >= y0) & (ys < max(a0, y0 + 1))].mean()
    head_w = span[head_rows].max()
    neck_y = min(y0 + head_w, a0)  # đầu xấp xỉ hình tròn: cao ~ rộng

    # 3. Đáy thân = hàng đầu tiên phía dưới dải tay có KHE giữa hai chân (2 đoạn)
    crotch = None
    for y in range(a1 + 6, y1 + 1):
        runs = [r for r in _runs(on[y]) if r[1] - r[0] >= 3]
        if len(runs) >= 2:
            crotch = y
            break
    if crotch is None or crotch <= a1 + 5 or crotch >= y1:
        raise ValueError("Không thấy khe giữa hai chân; hãy kéo khớp bằng tay.")

    torso_w = np.median(span[a1 + 5 : max(a1 + 6, crotch - 10)])  # bề ngang thân
    hip_y = crotch - 0.02 * H
    ankle_y = y1 - 0.01 * H
    knee_y = (hip_y + ankle_y) / 2

    legs = [r for r in _runs(on[min(crotch + 10, y1)]) if r[1] - r[0] >= 3]
    if len(legs) < 2 or torso_w <= 0:
        raise ValueError("Không xác định được thân và hai chân. Hãy chỉnh lại khớp.")
    lx, rx = [(a + b) / 2 for a, b in (legs[0], legs[-1])]  # tâm hai chân

    sh_l, sh_r = cx - torso_w / 2, cx + torso_w / 2
    wr_l, wr_r = x0 + 2, x1 - 2
    return {
        "hip": (cx, hip_y),
        "neck": (cx, neck_y),
        "head_top": (cx, y0 + 2),
        "shoulder_l": (sh_l, arm_y),
        "elbow_l": ((sh_l + wr_l) / 2, arm_y),
        "wrist_l": (wr_l, arm_y),
        "shoulder_r": (sh_r, arm_y),
        "elbow_r": ((sh_r + wr_r) / 2, arm_y),
        "wrist_r": (wr_r, arm_y),
        "hip_l": (lx, hip_y),
        "knee_l": (lx, knee_y),
        "ankle_l": (lx, ankle_y),
        "hip_r": (rx, hip_y),
        "knee_r": (rx, knee_y),
        "ankle_r": (rx, ankle_y),
    }


def fit_template(box):
    """Co giãn tư thế dang tay theo hộp bao khi không xác định được khớp."""
    x, y, width, height = box
    points = np.array(list(REST_JOINTS.values()))
    left, top = points.min(axis=0)
    span_x, span_y = np.ptp(points, axis=0)
    return {
        key: (x + (px - left) * (width - 1) / span_x, y + (py - top) * (height - 1) / span_y)
        for key, (px, py) in REST_JOINTS.items()
    }
