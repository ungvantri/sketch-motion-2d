"""Tách các vùng trên hình người chính diện, gốc tọa độ ở góc trên trái."""

import cv2
import numpy as np


def _seam(image, start, end, center, radius, *, waist=False):
    """Tìm đường dọc gần center, ưu tiên ranh giới màu liên tục giữa hai cột.

    Với gấu áo, truyền ảnh chuyển vị để cùng phép tính chạy theo chiều ngang.
    Trả chỉ số cột đầu tiên của vùng bên phải cho từng hàng.
    """
    h, w = image.shape[:2]
    y0, y1 = max(0, round(start)), min(h, round(end))
    left, right = max(1, round(center - radius)), min(w, round(center + radius) + 1)
    cut = np.full(h, round(center), np.int32)
    if left >= right or y0 >= y1:
        return cut
    band = image[y0:y1, left - 1 : right]
    contrast = cv2.absdiff(band[:, :-1], band[:, 1:])[..., :3].max(axis=2)
    # Không chạy theo viền ngoài hoặc nhiễu giấy. Nếu thiếu nét, giữ đường hình học.
    inside = np.minimum(band[:, :-1, 3], band[:, 1:, 3]) > 100
    edge = np.clip((contrast.astype(float) - 25) / 90, 0, 1) * inside
    # Chia đôi nét viền đậm giữa hai mảng màu để mỗi lớp giữ một mép mực.
    if band.shape[1] >= 7:
        intensity = band[..., :3].max(axis=2).astype(float)
        dip = np.minimum(intensity[:, :-6], intensity[:, 6:]) - intensity[:, 3:-3]
        ink = (
            np.clip((dip - 18) / 40, 0, 1)
            * (band[:, :-6, 3] > 100)
            * (band[:, 6:, 3] > 100)
        )
        if waist:
            # Bỏ qua sọc trang trí trên áo nếu hai phía của nét cùng màu.
            jump = cv2.absdiff(band[:, :-6], band[:, 6:])[..., :3].max(axis=2)
            ink *= np.clip(jump / 90, 0, 1)
        edge[:, 2:-3] = np.maximum(edge[:, 2:-3], 1.65 * ink)
    cost = np.abs(np.arange(left, right) - center) / max(radius, 1) - 1.4 * edge
    # Quy hoạch động. Đường cắt đi thẳng hoặc chéo một pixel ở mỗi bước.
    prev = np.zeros_like(cost, np.int8)
    for i in range(1, len(cost)):
        above = cost[i - 1]
        choices = np.stack(
            (np.r_[np.inf, above[:-1]] + 0.15, above, np.r_[above[1:], np.inf] + 0.15)
        )
        prev[i] = choices.argmin(0) - 1
        cost[i] += choices.min(0)
    j = cost[-1].argmin()
    for i in reversed(range(len(cost))):
        cut[y0 + i] = left + j
        j += prev[i, j]
    cut[:y0], cut[y1:] = cut[y0], cut[y1 - 1]
    return cut


def _torso_edges(alpha, rest):
    """Bề ngang thân từ các hàng giữa nách và hông. Bỏ qua tay ở hai bên."""
    h, w = alpha.shape
    sh = (rest["shoulder_l"] + rest["shoulder_r"]) / 2
    hip = rest["hip"]
    rows = np.linspace(sh, hip, 21)[9:16].round().astype(int)
    sides = []
    span = max(1, rest["shoulder_r"][0] - rest["shoulder_l"][0])
    for x, y in rows:
        if not (0 <= x < w and 0 <= y < h and alpha[y, x]):
            continue
        row = alpha[y] > 0
        a = x - np.logical_and.accumulate(row[:x][::-1]).sum()
        b = x + np.logical_and.accumulate(row[x:]).sum()
        if 0.45 * span < b - a < 1.6 * span:
            sides.append((a + sh[0] - x, b + sh[0] - x))
    a, b = rest["shoulder_l"][0], rest["shoulder_r"][0]
    if sides:
        # Khi hai tay buông sát hông, bề ngang đo được có thể gồm cả hai tay.
        left, right = np.median(sides, axis=0)
        a, b = max(left, a - span * 0.1), min(right, b + span * 0.1)
    return a, b


def _hanging_sleeve(alpha, shoulder, elbow, wrist, sign):
    """Tìm phần tay liền từ nách tới ngón. Chỉ dùng nếu có khe với thân."""
    sx, sy = shoulder
    ex, ey = elbow
    wx, wy = wrist
    h, w = alpha.shape
    if not sy < ey < wy or (ex - sx) * sign < 0:
        return None
    if not (0 <= ex < w and 0 <= wx < w and sy >= 0 and wy < h):
        return None
    # Bỏ dần các hàng còn dính vai. Nếu tay chạm hông, giữ cách cắt theo màu.
    # Tay áo rộng có thể chỉ tách khỏi thân một đoạn dưới khuỷu.
    rows = np.linspace(sy + 0.4 * (ey - sy), ey + 0.45 * (wy - ey), 11)
    solid = np.ascontiguousarray(alpha)
    for top in np.unique(rows.astype(int)):
        _, labels, stats, _ = cv2.connectedComponentsWithStats(solid[top:])
        label = labels[int(wy) - top, int(wx)]
        if not label:
            return None
        if top <= ey and label != labels[int(ey) - top, int(ex)]:
            continue
        left, start, width, height, _ = stats[label]
        # Bàn tay có thể dài hơn đoạn khuỷu – cổ tay trên hình đeo găng.
        if start or width > 1.3 * (wy - sy) or top + height > wy + 0.75 * (wy - sy):
            continue
        inner = left + width if sign == -1 else left
        if (inner - sx) * sign < -0.35 * (ey - sy):
            continue
        row = np.flatnonzero(labels[0] == label)
        boundary = row[-1] + 1 if sign == -1 else row[0]
        return top, boundary, labels == label
    return None


def body_regions(rgba, rest, x, y, arm_distance, leg_distance):
    """Phân biệt đầu, thân, tay và chân tại các điểm có alpha dương."""
    neck_x, neck_y = rest["neck"]
    hip_x, hip_y = rest["hip"]
    left, right = _torso_edges(rgba[..., 3], rest)
    width = max(2, right - left)
    height = max(2, hip_y - neck_y)
    cross = rgba.transpose(1, 0, 2)
    chin = _seam(
        cross, neck_x - 0.2 * width, neck_x + 0.2 * width, neck_y, height * 0.15
    )
    middle = chin[max(0, round(neck_x - width * 0.15)) : round(neck_x + width * 0.15)]
    if middle.size:
        neck_y = max(neck_y, np.median(middle) + 2)
    # Đường dưới áo có thể cong và nằm lệch mốc hông do quần rộng.
    waist = _seam(
        cross, hip_x - width / 2, hip_x + width / 2, hip_y, 0.22 * height, waist=True
    )
    arms = np.zeros(len(x), bool)
    for side, edge in zip("lr", (left, right)):
        sx, sy = rest[f"shoulder_{side}"]
        center = (edge + sx) / 2
        sign = -1 if side == "l" else 1
        ex, ey = rest[f"elbow_{side}"]
        if abs(ex - sx) > abs(ey - sy):
            # Tay dang chỉ lấy những hàng có cánh tay vươn khỏi áo.
            center -= sign * width * 0.045
            extent = np.bincount(
                y[(x - edge) * sign > width * 0.14], minlength=len(rgba)
            )
            border = _seam(rgba, neck_y, sy + 0.4 * height, center, width * 0.14)
            near = (extent[y] > 0) & (arm_distance < leg_distance)
        else:
            # Tay buông cạnh thân có thể che cạp quần. Bám theo đường trong
            # từ vai đến hết bàn tay để không tách đôi cổ tay ở ngang hông.
            wx, wy = rest[f"wrist_{side}"]
            center = sx - sign * width * 0.14
            border = _seam(
                rgba, neck_y, max(sy, ey, wy) + width * 0.28, center, width * 0.15
            )
            near = (arm_distance <= 0.32 * width) & (
                arm_distance < leg_distance + width * 0.09
            )
            near |= np.hypot(x - wx, y - wy) <= width * 0.37
            sleeve = _hanging_sleeve(
                rgba[..., 3], (sx, sy), (ex, ey), (wx, wy), sign
            )
            if sleeve is not None:
                top, inner, component = sleeve
                lower = y >= top
                arms[lower] |= component[y[lower] - top, x[lower]]
                near &= ~lower
                # Chỉ bo tay áo nếu phía trên vai không bị phần đầu che.
                radius = 0.24 * (ey - sy)
                if sy - neck_y > radius:
                    near &= (y >= sy) | (np.hypot(x - sx, y - sy) <= radius)
                # Nối đường cắt trên vai vào mép trong tay áo ngay sát nách.
                inner = sx + sign * min(0, (inner - sx) * sign)
                limit = inner - sign * np.maximum(0, top - np.arange(len(rgba))) * 0.25
                border = np.maximum(border, limit) if sign == 1 else np.minimum(border, limit)
        arms |= near & ((x < border[y]) if side == "l" else (x >= border[y]))
    legs = (y >= waist[x]) & ~arms

    head = _head_region(rgba, rest, x, y, arms, arm_distance, neck_y, width, height)
    return head, arms & ~head, legs & ~head, (left, right)


def _head_region(rgba, rest, x, y, arms, arm_distance, neck_y, width, height):
    """Giữ cả hai má của nhân vật đầu to, chừa phần tay giơ cao."""
    neck_x = rest["neck"][0]
    head = (y < neck_y) & ~arms
    top = min(len(rgba), round(neck_y - 0.09 * height))
    if top <= 0:
        return head
    _, labels = cv2.connectedComponents((rgba[:top, :, 3] > 0).astype(np.uint8))
    cx = int(np.clip(neck_x, 0, labels.shape[1] - 1))
    ids = labels[:, cx]
    if not np.any(ids):
        return head
    face = labels == np.bincount(ids[ids > 0]).argmax()
    above = y < top
    raised = np.zeros(len(x), bool)
    for side in "lr":
        elbow, wrist = rest[f"elbow_{side}"], rest[f"wrist_{side}"]
        if min(elbow[1], wrist[1]) < neck_y:
            sign = -1 if side == "l" else 1
            edge = _seam(
                rgba,
                wrist[1] - width * 0.42,
                neck_y,
                wrist[0] - sign * width * 0.1,
                width * 0.15,
            )
            raised |= ((x - edge[y]) * sign >= 0) & (arm_distance < width * 0.44)
    head[above] |= face[y[above], x[above]] & ~raised[above]
    # Lên sát cổ, theo bề ngang của hàng má cuối thay vì khoảng cách đến tay.
    row = np.flatnonzero(face[-1])
    if len(row):
        chin = rgba[min(len(rgba) - 1, round(neck_y)), :, 3] > 0
        span = (
            np.logical_and.accumulate(chin[cx:]).sum()
            + np.logical_and.accumulate(chin[:cx][::-1]).sum()
        )
        half = np.clip(span / 2, width * 0.15, width * 0.5)
        ratio = np.clip((y - top + 1) / max(1, neck_y - top + 1), 0, 1)
        a = row[0] + (neck_x - half - row[0]) * ratio
        b = row[-1] + (neck_x + half - row[-1]) * ratio
        bottom = (y >= top) & (y < neck_y)
        head[bottom] = ((x >= a) & (x <= b))[bottom]
    head[raised & arms] = False
    return head


def cover_joints(bgra, torso, rest, edges, x, y, head, arms, legs):
    """Đệm ở phía thân, không chép màu áo lên tay hay đùi.

    Vai được phủ bằng mép áo kéo ngang dưới phần tay đục. Cổ và hông
    giữ một phần ảnh gốc ở chỗ tiếp giáp. Không tô vào nền.
    """
    left, right = edges
    width = max(2, right - left)
    hip_x, hip_y = rest["hip"]
    opaque = bgra[y, x, 3] == 255
    # Giữ dải cổ sau cằm. Chỉ đệm các cột có thân liền bên dưới.
    neck_x, neck_y = rest["neck"]
    collar = (np.abs(x - neck_x) < width * 0.35) & (np.abs(y - neck_y) < width * 0.12)
    below = np.minimum(y + round(width * 0.12), len(torso) - 1)
    neck = head & opaque & collar & (torso[below, x] > 0)
    torso[y[neck], x[neck]] = 255
    # Khép phần giữa hai đùi khi bước rộng. Thu tròn về đáy quần.
    thigh = min(np.linalg.norm(rest[f"knee_{s}"] - rest[f"hip_{s}"]) for s in "lr")
    depth = max(1, min(width * 0.36, thigh * 0.34))
    cap = ((x - hip_x) / (width * 0.56)) ** 2 + (np.maximum(0, y - hip_y) / depth) ** 2
    belt = opaque & legs & (cap < 1)
    torso[y[belt], x[belt]] = 255

    shirt = bgra.copy()
    top = y >= rest["neck"][1]
    for side, edge in zip("lr", edges):
        sx, sy = rest[f"shoulder_{side}"]
        sign = 1 if side == "l" else -1
        ex, ey = rest[f"elbow_{side}"]
        if abs(ex - sx) <= abs(ey - sy):
            # Vai có bề rộng lớn hơn eo. Thu dần tới mép trong tay áo.
            if abs(ex - sx) < 0.15 * abs(ey - sy):
                edge = sx + sign * width * 0.12
            else:
                edge = sx - sign * width * 0.09 + sign * np.maximum(0, y - sy) * 0.24
        boundary = edge + sign * np.maximum(0, sy - y) * 0.15
        inside = ((x - boundary) * sign >= 0) & ((x - sx) * sign < width * 0.22)
        patch = arms & opaque & top & inside & (y < hip_y)
        rows, cols = y[patch], x[patch]
        if not len(cols):
            continue
        visible = torso > 0
        first = (
            visible.argmax(axis=1)
            if sign == 1
            else torso.shape[1] - 1 - visible[:, ::-1].argmax(axis=1)
        )
        inset = np.abs(cols - boundary[patch]).astype(int)
        sample = (y > sy + width * 0.25) & (y < hip_y) & (torso[y, x] == 255)
        sample &= np.abs(x - hip_x) < width * 0.28
        if np.any(sample):
            fill = np.median(bgra[y[sample], x[sample]], axis=0)
            ink = bgra[rows, first[rows]]
            shirt[rows, cols] = np.where(
                ((inset < 2) & (ink[:, 3] == 255))[:, None], ink, fill
            )
            torso[rows, cols] = 255
    return shirt


def joint_overlap(alpha, center, radius, feather):
    """Mở rộng lớp tới khớp liền kề, chỉ sao chép điểm hoàn toàn đục."""
    disk = np.zeros_like(alpha)
    cx, cy = center
    x0, y0 = max(0, int(cx - radius)), max(0, int(cy - radius))
    x1 = min(alpha.shape[1], int(cx + radius) + 1)
    y1 = min(alpha.shape[0], int(cy + radius) + 1)
    if x1 <= x0 or y1 <= y0:
        return disk
    y, x = np.ogrid[y0:y1, x0:x1]
    inset = radius - np.hypot(x - cx, y - cy)
    weight = np.clip(inset / feather, 0, 1) if feather else inset >= 0
    disk[y0:y1, x0:x1] = np.where(alpha[y0:y1, x0:x1] == 255, weight * 255, 0)
    return disk
