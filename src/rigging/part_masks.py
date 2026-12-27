"""Tách các vùng trên hình người chính diện, gốc tọa độ ở góc trên trái."""

import cv2
import numpy as np

from src.rigging.arm_parsing import separate_arms
from src.rigging.mask_pose import face_outline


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
    if not waist and band.shape[1] >= 7:
        intensity = band[..., :3].max(axis=2).astype(float)
        dip = np.minimum(intensity[:, :-6], intensity[:, 6:]) - intensity[:, 3:-3]
        ink = (
            np.clip((dip - 18) / 40, 0, 1)
            * (band[:, :-6, 3] > 100)
            * (band[:, 6:, 3] > 100)
        )
        edge[:, 2:-3] = np.maximum(edge[:, 2:-3], 1.65 * ink)
    if waist:
        # Đo hai mảng màu cách nét mực vài pixel. Sọc nằm lọt trong áo
        # có cùng màu ở hai phía. Giữ cả nét viền dưới trên lớp áo.
        cols = np.arange(left, right)
        above = image[y0:y1, (cols - 6).clip(0)]
        below = image[y0:y1, (cols + 3).clip(max=w - 1)]
        change = cv2.absdiff(above, below)[..., :3].max(axis=2)
        valid = (above[..., 3] > 100) & (below[..., 3] > 100)
        match = cv2.absdiff(band[:, 1:], below)[..., :3].max(axis=2)
        support = np.clip((change.astype(float) - 18) / 80, 0, 1) * valid * inside
        # Với quần sẫm màu, biên mạnh nhất có thể ở phía trên nét mực.
        value = band[..., :3].max(axis=2).astype(float)
        rise = np.clip(np.diff(value, axis=1) / 28, 0, 1)
        edge = 0.15 * edge + support * (
            0.4 + 0.45 * edge + rise + np.clip(1 - match / 42, 0, 1)
        )
        # Áo và quần thể thao thường cùng màu. Đường may vẫn tạo một
        # vệt tối hẹp và liên tục, ưu tiên mép dưới của vệt này.
        neighbors = np.minimum(above[..., :3].max(axis=2), below[..., :3].max(axis=2))
        shadow = np.clip((neighbors - value[:, :-1] - 15) / 35, 0, 1)
        edge = np.maximum(edge, 1.6 * shadow * rise * valid * inside)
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


def _hem(cross, hip_x, hip_y, width, height):
    """Tìm gấu áo qua giữa thân trước, tránh nhầm cổ tay với cạp quần."""
    center = _seam(
        cross,
        hip_x - width * 0.24,
        hip_x + width * 0.24,
        hip_y - 0.05 * height,
        0.26 * height,
        waist=True,
    )
    # Khóa dải thứ hai quanh vị trí điển hình, cho phép gấu áo cong ở hai bên.
    around_hip = center[max(0, round(hip_x - width * 0.2)) : round(hip_x + width * 0.2)]
    if not around_hip.size:
        return center
    mid = np.median(around_hip)
    if mid == round(hip_y - 0.05 * height):
        mid = hip_y
    return _seam(
        cross,
        hip_x - width * 0.55,
        hip_x + width * 0.55,
        mid,
        0.13 * height,
        waist=True,
    )


def _sleeve_border(rgba, shoulder, elbow_y, edge, sign, neck_y, width, height, pit):
    """Bám khe nách thật khi tay dang chéo có cùng màu với áo."""
    sx, sy = shoulder
    center = (edge + sx) / 2 - sign * width * 0.045
    border = _seam(rgba, neck_y, sy + 0.4 * height, center, width * 0.14)
    # Một hàng có thể cắt qua cả cẳng tay lẫn sườn áo. Từ phía ngực,
    # lấy khe gần sườn nhất thay vì kéo dài đường vai xuống tới cổ tay.
    cols = np.arange(rgba.shape[1])
    band = cols[np.abs(cols - edge) <= width * 0.35][::sign]
    if not band.size:
        return border
    top = max(0, round(sy + width * 0.10))
    gaps = rgba[top:, band, 3] == 0
    # Chỉ coi là khe khi còn thấy tay bên ngoài, tránh nhầm nền trên vai.
    outer = rgba[top:, band[-1] :: sign, 3]
    has_arm = (outer > 0).any(axis=1) | (
        ~gaps & np.maximum.accumulate(gaps, axis=1)
    ).any(axis=1)
    gap_edge = band[gaps.argmax(axis=1)]
    rows = np.flatnonzero(
        gaps.any(axis=1)
        & ~gaps[:, 0]
        & has_arm
        & ((gap_edge - edge) * sign < 0.2 * width)
    )
    # Thu mép tay dần về nách để không kéo theo phần sườn áo.
    if elbow_y - sy > 0.25 * width:
        limit = np.clip((np.arange(len(border)) - sy) / width - 0.14, 0, 0.17)
        boundary = edge + sign * width * (limit - 0.08)
        border = np.where((border - boundary) * sign < 0, boundary, border)
    # Ưu tiên khe nền thật hơn đường ước lượng. Nếu ép đường cắt ra xa
    # sườn ở các hàng này, một mẩu tam giác tay áo sẽ bị bỏ lại trên thân.
    border[top + rows] = gap_edge[rows]
    # Khi có khe nách, neo đường may vào đầu khe. Không lần theo
    # vệt nhăn hoặc logo tương phản mạnh nằm sâu trong ngực áo.
    if pit is not None:
        px, py = pit
        y = np.arange(len(border))
        radius = min(width * 0.18, (py - sy) * 0.65)
        cap = np.sqrt(np.maximum(0, radius**2 - (y - sy)**2))
        t = np.clip((y - sy) / (py - sy), 0, 1)
        curve = sx + t * (px - sx) - sign * cap * 0.63
        border = np.where(y < py, np.rint(curve * 0.8 + border * 0.2), border)
    return border


def armpit(alpha, shoulder, sign, width):
    """Tìm khe nền giữa thân và cánh tay, yêu cầu liên tục qua nhiều hàng."""
    sx, sy = shoulder
    y0 = max(0, round(sy + width * 0.08))
    y1 = min(len(alpha), round(sy + width * 0.55))
    cols = np.rint(sx + sign * np.arange(-width * 0.32, width * 0.52)).astype(int)
    if y1 - y0 < 3 or not len(cols) or cols.min() < 0 or cols.max() >= alpha.shape[1]:
        return None
    solid = alpha[y0:y1, cols] >= 96
    end = (~solid).argmax(axis=1)
    valid = solid[:, 0] & (np.abs(cols[end] - sx) < width * 0.17)
    valid &= (solid & np.maximum.accumulate(~solid, axis=1)).sum(axis=1) > width * 0.07
    hits = np.flatnonzero(valid[:-2] & valid[1:-1] & valid[2:])
    if len(hits):
        first = hits[0]
        return np.median(cols[end[first : first + 3]]), y0 + first
    return None


def arm_layout(alpha, rest, side, edge, width):
    """Dùng cùng khe nách cho đường cắt, lớp đệm thân và vải trên vai."""
    sign = -1 if side == "l" else 1
    sx, sy = rest[f"shoulder_{side}"]
    ex, ey = rest[f"elbow_{side}"]
    wx, wy = rest[f"wrist_{side}"]
    pit = armpit(alpha, (sx, sy), sign, width)
    # Khi khuỷu ở gần đường chéo 45°, dịch vài pixel có thể đổi hẳn
    # cách cắt. Chỉ xét thêm cổ tay nếu tay vươn ra xa, không gập vào hông.
    reach = (wx - sx) * sign
    extended = (
        reach > 0.6 * width
        and 0.25 * width < (ex - sx) * sign < reach
        and abs(wy - sy) < 0.85 * reach
    )
    if extended and pit is None and abs(edge - sx) < 0.2 * width:
        # Khớp vai có thể nằm sâu trong áo. Tìm lại từ đường sườn.
        pit = armpit(alpha, (edge, sy), sign, width)
    spread = abs(ex - sx) > abs(ey - sy) or (extended and pit is not None)
    return spread, pit


def level_arm(shoulder, elbow, edge, sign, width, pit):
    """Vai ngang liền thân hoặc nằm ngoài sườn ở ảnh dang tay."""
    sx, sy = shoulder
    ex, ey = elbow
    return abs(ey - sy) < 0.5 * abs(ex - sx) and (
        pit is None or (sx - edge) * sign > 0.08 * width
    )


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


def _hanging_sleeve(alpha, shoulder, elbow, wrist, sign, *, drawing=False):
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
        reach = (wy - sy) * (1.3 if drawing else 1.0)
        if start or width > 1.3 * reach or top + height > wy + 0.75 * reach:
            continue
        inner = left + width if sign == -1 else left
        if (inner - sx) * sign < -0.35 * (ey - sy):
            continue
        row = np.flatnonzero(labels[0] == label)
        boundary = row[-1] + 1 if sign == -1 else row[0]
        return top, boundary, labels == label
    return None


def body_regions(rgba, rest, x, y, arm_distance, leg_distance, *, drawing=False):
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
    waist = _hem(cross, hip_x, hip_y, width, height)
    arms = np.zeros(len(x), bool)
    for side, edge in zip("lr", (left, right)):
        sx, sy = rest[f"shoulder_{side}"]
        sign = -1 if side == "l" else 1
        ex, ey = rest[f"elbow_{side}"]
        spread, pit = arm_layout(rgba[..., 3], rest, side, edge, width)
        if spread:
            # Tay dang chỉ lấy những hàng có cánh tay vươn khỏi áo.
            extent = np.bincount(
                y[(x - edge) * sign > width * 0.14], minlength=len(rgba)
            )
            border = _sleeve_border(
                rgba, (sx, sy), ey, edge, sign, neck_y, width, height, pit
            )
            cap = np.hypot(x - sx, y - sy) <= 0.18 * width
            near = ((extent[y] > 0) | cap) & (arm_distance < leg_distance)
            if level_arm((sx, sy), (ex, ey), edge, sign, width, pit):
                # Khi tay gần ngang, lần theo cả đoạn tay áo thu hẹp cuối
                # cùng. Dừng ở đường sườn, không cắt tiếp xuống thân áo.
                offset = (edge - sx) * sign
                if offset > 1 and (
                    drawing or np.any((rgba[..., 3] > 0) & (rgba[..., 3] < 255))
                ):
                    rows = np.arange(len(rgba))
                    t = np.clip((rows - sy) / (0.25 * width), 0, 1)
                    seam = sx + t * (edge - sx - sign * width * 0.035)
                    band = (rows >= sy) & (rows <= sy + 0.4 * width)
                    if drawing:
                        # Không kéo một dải sườn áo đi cùng tay. Dừng ở hàng
                        # cuối mà ống tay còn vươn hẳn ra khỏi thân.
                        # Giữ cả dải khử răng cưa sát mép tay. Nếu chỉ xét
                        # lõi đục, dải mỏng này sẽ nhô ra khỏi sườn khi xoay.
                        outside = ((x - edge) * sign > 1) & (rgba[y, x, 3] >= 32)
                        extended = np.bincount(y[outside], minlength=len(rows)) > 0
                        # Tính cả hàng cuối ở góc nách đã làm tròn về mép sườn.
                        extended[1:] |= extended[:-1].copy()
                        near &= ~band[y] | extended[y]
                        band &= extended
                    border = np.where(band, np.rint(seam), border)
                    near |= band[y] & (arm_distance < leg_distance)
                elif offset < -1:
                    # Vai rộng hơn sườn. Không cuốn dây áo ở trong vai
                    # vào vùng da của cánh tay.
                    limit = sx - sign * width * 0.07
                    border = np.where((border - limit) * sign < 0, limit, border)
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
                rgba[..., 3], (sx, sy), (ex, ey), (wx, wy), sign, drawing=drawing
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
                border = (
                    np.maximum(border, limit)
                    if sign == 1
                    else np.minimum(border, limit)
                )
        arms |= near & ((x < border[y]) if side == "l" else (x >= border[y]))
    garment = None
    if not drawing and np.any((rgba[..., 3] > 0) & (rgba[..., 3] < 255)):
        garment = separate_arms(rgba, rest, x, y, arm_distance, arms)
    legs = (y >= waist[x]) & ~arms

    head = _head_region(rgba, rest, x, y, arms, arm_distance, neck_y, width, height)
    if drawing and min(rest["wrist_l"][1], rest["wrist_r"][1]) < neck_y:
        _raised_drawing(rgba, rest, x, y, head, arms, arm_distance)
    if garment is not None:
        head &= ~garment[2]
        garment = garment[:2]
    return head, arms & ~head, legs & ~head, (left, right), garment


def _raised_drawing(rgba, rest, x, y, head, arms, distance):
    """Giữ má và tay áo đứng yên nếu phần cánh tay chỉ là một nét bút."""
    alpha = rgba[..., 3]
    outline = face_outline(rgba, alpha)
    if outline is None:
        return
    (cx, chin), face = outline
    h = cv2.boundingRect(alpha)[3]
    low = len(face) - face[::-1].argmax(axis=0)
    valid = face.any(axis=0)
    # Lấy trọn nét viền ở cằm nhưng không nối vào tay ngay dưới tai.
    bounds = np.flatnonzero(valid)
    # Vành tai có thể bị đường mực tách khỏi phần má.
    base = np.median(rgba[face, :3], axis=0)
    same = (np.abs(rgba[..., :3] - base).max(axis=2) < 24) & (alpha > 127)
    close = cv2.dilate(np.uint8(face), None, iterations=round(0.045 * h))
    ears = same & (close > 0)
    ears[:, bounds[0] : bounds[-1] + 1] = False
    low = np.maximum(low * valid, np.where(ears.any(0), len(face) - ears[::-1].argmax(0), 0))
    outline_x = np.flatnonzero(low)
    # Lấp chỗ lõm hẹp giữa tai và má để tránh một mẩu da đi theo tay.
    rim = np.interp(np.arange(len(low)), outline_x, low[outline_x]).astype(np.float32)
    rim = cv2.morphologyEx(rim[None], cv2.MORPH_CLOSE, np.ones((1, round(0.05 * h)), np.uint8))
    bottom = rim[0, x] + 0.012 * h
    cheek = (x >= outline_x[0] - 0.012 * h) & (x <= outline_x[-1] + 0.012 * h)
    ink = cv2.distanceTransform(np.uint8(alpha > 96), cv2.DIST_L2, 5)
    for side, sign in zip("lr", (-1, 1)):
        sx, sy = rest[f"shoulder_{side}"]
        ex, ey = rest[f"elbow_{side}"]
        wx, wy = rest[f"wrist_{side}"]
        if wy >= chin or (wx - sx) * sign < 0.08 * h:
            continue
        near = ((x - cx) * sign > 0) & (y <= sy + 0.09 * h)
        # Dải tay hướng lên, tránh bắt bím tóc và tai ở phía trên.
        near &= (distance < 0.13 * h) & (y > wy - 0.14 * h)
        px, py = np.rint((ex, ey)).astype(int).clip(0, np.array(alpha.shape[::-1]) - 1)
        if ink[py, px] < 0.014 * h:
            # Cắt ngang nét bút tại vai. Chỉ lấy nhánh liền từ khuỷu ra bàn tay.
            branch = np.zeros_like(alpha)
            along = (x - sx) * (ex - sx) + (y - sy) * (ey - sy)
            reach = (distance < 0.028 * h) | (np.hypot(x - wx, y - wy) < 0.08 * h)
            select = near & reach & (along > 0) & (~cheek | (y > bottom))
            branch[y[select], x[select]] = 1
            _, components = cv2.connectedComponents(branch)
            if not components[py, px]:
                continue
            line = components[y, x] == components[py, px]
            arms[near] = False
            head[near] = (y[near] <= bottom[near]) & cheek[near]
            arms[line] = True
            head[line] = False
        else:
            arm = ((y > bottom) | ~cheek) & ((x - sx) * sign > 0)
            inside = near & cheek & (y <= bottom)
            head[near] = inside[near]
            arms[near] = arm[near]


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
                wrist[1] - width * 0.65,
                neck_y,
                wrist[0] - sign * width * 0.1,
                width * 0.2,
            )
            # Thu hẹp về đầu ngón để giữ đường viền má trên lớp đầu.
            reach = np.maximum(0, wrist[1] - y - width * 0.40)
            raised |= ((x - edge[y]) * sign >= reach) & (arm_distance < width * 0.63)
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
        if row[-1] - row[0] < width * 0.8:
            half = min(half, width * 0.24)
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
    # Khi quần còn liền giữa hai đùi, giữ đáy quần trên lớp hông.
    # Dừng ngay tại khe đầu tiên để hai ống quần vẫn chuyển động riêng.
    cy, cx = np.rint([hip_y, hip_x]).astype(int)
    if 0 <= cy < len(torso) and 0 <= cx < torso.shape[1]:
        length = np.logical_and.accumulate(bgra[cy:, cx, 3] > 127).sum()
        rise = min(length, 0.52 * thigh, width * 0.62)
        if rise > depth:
            center = ((x - hip_x) / (width * 0.29)) ** 2
            cap = np.minimum(cap, center + (np.maximum(0, y - hip_y) / rise) ** 2)
    belt = opaque & legs & (cap < 1)
    torso[y[belt], x[belt]] = 255

    shirt = bgra.copy()
    top = y >= rest["neck"][1]
    gaps = np.cumsum(bgra[..., 3] < 255, axis=1)
    for side, edge in zip("lr", edges):
        sx, sy = rest[f"shoulder_{side}"]
        sign = 1 if side == "l" else -1
        ex, ey = rest[f"elbow_{side}"]
        extended, pit = arm_layout(bgra[..., 3], rest, side, edge, width)
        if not extended:
            # Vai có bề rộng lớn hơn eo. Thu dần tới mép trong tay áo.
            if abs(ex - sx) < 0.15 * abs(ey - sy):
                edge = sx + sign * width * 0.12
            else:
                edge = sx - sign * width * 0.09 + sign * np.maximum(0, y - sy) * 0.24
        boundary = edge + sign * np.maximum(0, sy - y) * 0.15
        radius = width * 0.16
        spread = False
        if extended:
            spread = level_arm((sx, sy), (ex, ey), edge, -sign, width, pit)
            if pit is not None:
                # Kéo vải từ cùng hàng dưới tay áo, kết thúc tại mép sườn.
                # Tay đi lên sẽ không để lộ một góc nền hình tam giác.
                px, py = pit
                # Giới hạn đệm theo khoảng cách từ nách tới trục bắp tay.
                cross = (ex - sx) * (py - sy) - (ey - sy) * (px - sx)
                radius = min(radius, abs(cross) / np.hypot(ex - sx, ey - sy))
                t = np.clip((y - sy) / (py - sy), 0, 1)
                side_x = sx + t * (px - sx) + sign * np.maximum(0, sy - y) * 0.35
                boundary = np.where(y < py, side_x, boundary)
        # Đệm đĩa vai ở sau tay để tay có thể nâng lên khỏi thân.
        if spread:
            reach = (sx - edge) * sign
            radius = min(radius, max(0, reach) + 0.015 * width)
            if reach < 0:
                boundary = sx + sign * np.clip(np.abs(y - sy) * 0.35, 0, -reach)
            elif reach > 1:
                boundary += sign * width * 0.035
        inside = ((x - boundary) * sign >= 0) & ((x - sx) * sign < width * 0.22)
        shoulder = np.hypot(x - sx, y - sy) < radius
        patch = arms & opaque & top & (inside | shoulder) & (y < hip_y)
        rows, cols = y[patch], x[patch]
        if not len(cols):
            continue
        visible = torso > 0
        first = (
            visible.argmax(axis=1)
            if sign == 1
            else torso.shape[1] - 1 - visible[:, ::-1].argmax(axis=1)
        )
        # Không đệm qua khe nền giữa tay và sườn, kể cả khe chỉ rộng 1 px.
        connected = (torso[rows, first[rows]] == 255) & (
            gaps[rows, cols] == gaps[rows, first[rows]]
        )
        rows, cols = rows[connected], cols[connected]
        if spread:
            # Dải chồng hẹp của vai ngang dùng màu gốc tại khớp để
            # không kéo màu dây áo lên da khi hạ tay.
            torso[rows, cols] = 255
            continue
        sample = (y > sy + width * 0.25) & (y < hip_y) & (torso[y, x] == 255)
        sample &= np.abs(x - hip_x) < width * 0.28
        if np.any(sample):
            fill = np.median(bgra[y[sample], x[sample]], axis=0)
            # Kéo màu ngay cạnh đường may sang phần bị che. Giữ sắc độ
            # theo từng hàng thay vì dán một mảng phẳng giữa áo có hoa văn.
            # Trung vị 5 × 3 ngăn một điểm sáng trên logo bị kéo thành
            # vệt ngang khi xoay tay. Chỉ lấy mẫu từ vải ở phía thân.
            yy = np.clip(rows[:, None] + np.repeat([-1, 0, 1], 5), 0, len(torso) - 1)
            xx = first[yy] + sign * np.tile(np.arange(1, 6), 3)
            xx = np.clip(xx, 0, torso.shape[1] - 1)
            samples = np.where((torso[yy, xx] == 255)[..., None], bgra[yy, xx], fill)
            shirt[rows, cols] = np.median(samples, axis=1)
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
