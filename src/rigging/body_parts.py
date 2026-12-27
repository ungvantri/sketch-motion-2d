"""Cắt RGBA thành các ảnh con BGRA cho OpenCV, giữ cả nét nằm ngoài vùng xương."""

import cv2
import numpy as np

from src.rendering.elbow import Elbow
from src.rendering.shoulder import PlainSleeve, Shoulder, SpreadShoulder
from src.rigging.arm_parsing import hand_near_hip
from src.rigging.part_masks import (
    arm_layout,
    body_regions,
    cover_joints,
    joint_overlap,
    level_arm,
)
from src.rigging.skeleton import BONE_TABLE

# Mã lưu trong tệp nhân vật. 0 để tự động, 1..10 theo thứ tự xương.
PART_NAMES = tuple(row[0] for row in BONE_TABLE)


class Part:
    """Ảnh BGRA, góc trên trái trên ảnh làm việc và điểm neo cục bộ."""

    def __init__(self, image, origin, anchor):
        self.image = image
        # Nhân cả ba kênh màu với alpha một lần. Thứ tự BGR được giữ nguyên.
        self.premultiplied = cv2.cvtColor(image, cv2.COLOR_RGBA2mRGBA)
        self.origin = origin
        self.anchor = anchor
        self.contact = None
        self.shoulder = None
        self.elbow = None
        self.bent = None
        self.fist = None


def _nearest(bones, rest, x, y):
    """Tìm đoạn xương gần nhất, giới hạn phép chiếu giữa hai đầu khớp."""
    best = np.full(len(x), np.inf)
    index = np.zeros(len(x), np.uint8)
    for i, bone in bones:
        a, b = rest[bone["start"]], rest[bone["end"]]
        dx, dy = x - a[0], y - a[1]
        vx, vy = b - a
        t = np.clip((dx * vx + dy * vy) / max(vx * vx + vy * vy, 1e-9), 0, 1)
        distance = np.hypot(dx - t * vx, dy - t * vy)
        closer = distance < best
        index[closer] = i
        np.minimum(best, distance, out=best)
    return index, best


def _join_fragments(owner, alpha):
    """Trả mảnh rời về lớp tiếp giáp dài nhất, giữ nguyên nét đứng riêng."""
    for i in range(len(PART_NAMES)):
        mask = ((owner == i) & (alpha > 0)).astype(np.uint8)
        count, labels, stats, _ = cv2.connectedComponentsWithStats(mask)
        if count <= 2:
            continue
        largest = stats[1:, cv2.CC_STAT_AREA].max()
        for label in np.flatnonzero(stats[1:, cv2.CC_STAT_AREA] < largest / 4) + 1:
            x, y, w, h = stats[label, :4]
            area = np.s_[max(0, y - 1) : y + h + 1, max(0, x - 1) : x + w + 1]
            piece = labels[area] == label
            ring = cv2.dilate(piece.astype(np.uint8), None) > 0
            adjacent = owner[area][ring & ~piece & (alpha[area] > 0)]
            if adjacent.size:
                owner[area][piece] = np.bincount(adjacent).argmax()


def _anchor_parts(owner, alpha, skeleton):
    """Giữ mảnh tay chân liền với trục xương khi xoay, kể cả trên hình vẽ."""
    h, w = alpha.shape
    solid = alpha >= 128
    core = np.full_like(owner, 255)
    axes = []
    for i, bone in enumerate(skeleton.bones):
        start, end = (skeleton.rest[bone[k]] for k in ("start", "end"))
        xy = start + np.linspace(0.12, 0.88, 11)[:, None] * (end - start)
        xx, yy = np.rint(xy).astype(int).clip([0, 0], [w - 1, h - 1]).T
        axes.append((yy, xx))
        # Chỉ điều chỉnh những chi thực sự bị gán nhầm dọc trục xương.
        valid = solid[yy, xx]
        if i != 1 and valid.sum() >= 8 and (owner[yy[valid], xx[valid]] == i).mean() < 0.7:
            thickness = max(2, min(round(bone["length"] * 0.18), 13))
            cv2.line(core, tuple(np.int32(start)), tuple(np.int32(end)), i, thickness)
    # Cổ tay có thể nằm ngay trước cạp quần. Không vẽ trục đùi hay
    # trục thân xuyên qua bàn tay đã tách được ở lớp phía trước.
    arm_ids = [i for i, name in enumerate(PART_NAMES) if "arm" in name]
    paint = solid & (core != 255) & (~np.isin(owner, arm_ids) | np.isin(core, arm_ids))
    owner[paint] = core[paint]
    # Gieo từ mảng chính của từng lớp. Mảnh thừa chỉ được nhập vào
    # vùng liền kề, không lan qua khoảng trống giữa hai chân.
    labels = np.zeros_like(owner)
    for i in range(len(PART_NAMES)):
        region = np.uint8(solid & (owner == i))
        count, ids, stats, _ = cv2.connectedComponentsWithStats(region)
        if count > 1:
            # Ưu tiên phần bám dọc xương nếu tay gập trước bụng.
            hits = np.bincount(ids[axes[i]], minlength=count)[1:]
            scores = stats[1:, cv2.CC_STAT_AREA] * (1 + hits)
            labels[ids == 1 + scores.argmax()] = i + 1
    loose = solid & (labels == 0)
    if not loose.any():
        return
    # Giữ các chi tiết nằm trên nền trong suốt, không bỏ điểm ảnh nào.
    while loose.any():
        adjacent = cv2.dilate(labels, None)
        grow = loose & (adjacent > 0)
        if not grow.any():
            break
        labels[grow] = adjacent[grow]
        loose[grow] = False
    fix = (labels > 0) & (labels != owner + 1)
    owner[fix] = labels[fix] - 1
    # Viền alpha mờ dịch chuyển theo vùng ngay bên trong.
    fringe = (alpha > 0) & ~solid
    around = cv2.dilate(labels, None)
    change = fringe & (around > 0) & (cv2.dilate(np.uint8(fix), None) != 0)
    owner[change] = around[change] - 1


def _trim_padding(layer, primary):
    """Giữ nét gốc, bỏ miếng đệm nếu nó không tiếp xúc với phần cần đệm."""
    count, labels = cv2.connectedComponents(np.uint8(layer >= 128))
    if count <= 2:
        return
    attached = np.zeros(count, dtype=bool)
    attached[labels[primary]] = True
    attached[0] = True
    layer[~attached[labels]] = 0


def _bind_contacts(parts, skeleton, layers):
    """Tìm điểm tiếp xúc gần khớp khi tâm khớp chỉ nằm trên một trong hai lớp."""
    indices = {name: i for i, name in enumerate(PART_NAMES)}
    for bone in skeleton.bones:
        name, parent = bone["name"], bone["parent"]
        if name not in parts or parent not in parts:
            continue
        joint = skeleton.rest[bone["start"]]
        x, y = np.rint(joint).astype(int)
        radius = round(np.clip(bone["length"] * 0.55, 6, 32))
        x0, y0 = max(0, x - radius), max(0, y - radius)
        area = np.s_[y0 : y + radius + 1, x0 : x + radius + 1]
        a = np.uint8(layers[indices[name]][area] >= 128)
        b = np.uint8(layers[indices[parent]][area] >= 128)
        if not a.size or not a.any() or not b.any():
            continue
        if (
            0 <= y - y0 < len(a) and 0 <= x - x0 < a.shape[1]
            and a[y - y0, x - x0] and b[y - y0, x - x0]
        ):
            continue
        # Một cặp mép kề nhau có thể không có pixel chung ở tư thế gốc.
        yy, xx = np.nonzero(cv2.dilate(a, None) & cv2.dilate(b, None))
        if not len(xx):
            continue
        dist = np.hypot(xx + x0 - x, yy + y0 - y)
        near = dist <= dist.min() + 2
        offset = np.array([xx[near].mean() + x0, yy[near].mean() + y0]) - joint
        if 1.5 < np.linalg.norm(offset) <= radius:
            parts[name].contact = offset


def _connect_hand(mask, keep, radius):
    """Giữ đường liền qua cổ tay khi vải và bàn tay có cùng màu."""
    count, labels, areas, _ = cv2.connectedComponentsWithStats(keep)
    if count <= 2:
        return
    # Chỉ bổ sung trong lớp tay ban đầu. Dò khoảng cách theo đường
    # ngắn nhất bên trong lớp này, không đi qua nền hoặc qua thân áo.
    main = 1 + areas[1:, cv2.CC_STAT_AREA].argmax()
    reached = np.uint8(labels == main)
    distance = np.where(reached, 0, 32767).astype(np.int32)
    pending = (keep > 0) & (reached == 0)
    step = 0
    while pending.any():
        expanded = cv2.dilate(reached, None) & mask
        front = expanded > reached
        if not front.any():
            break
        step += 1
        distance[front] = step
        pending[front] = False
        reached = expanded
    path = np.zeros_like(mask)
    for k in range(1, count):
        if k == main:
            continue
        yy, xx = np.nonzero(labels == k)
        point = np.argmin(distance[yy, xx])
        y, x = yy[point], xx[point]
        while 0 < distance[y, x] < 32767:
            path[y, x] = 1
            y0, x0 = max(0, y - 1), max(0, x - 1)
            near = distance[y0 : y + 2, x0 : x + 2]
            dy, dx = np.unravel_index(near.argmin(), near.shape)
            y, x = y0 + dy, x0 + dx
    keep |= cv2.dilate(path, None, iterations=radius) & mask


def _return_clothing(owner, alpha, y, x, index, rest, span):
    """Chỉ trả vải tiếp giáp thân hoặc đùi, không tạo mảnh rời."""
    solid = alpha >= 128
    remove = np.zeros_like(alpha)
    remove[y, x] = solid[y, x]
    # Giữ đầu khớp có sẵn. Với bàn tay trong túi, cổ tay dự đoán có
    # thể nằm hẳn trên quần. Không làm đứt cẳng tay ngay tại điểm neo.
    for side in "lr":
        for joint in ("elbow", "wrist"):
            center = tuple(np.rint(rest[f"{joint}_{side}"]).astype(int))
            cv2.circle(remove, center, max(3, round(0.045 * span)), 0, -1)
    for name, i in index.items():
        if "arm" not in name or not (owner[y, x] == i).any():
            continue
        original = np.uint8((owner == i) & solid)
        left, top, w, h = cv2.boundingRect(original)
        if not w or not h:
            continue
        roi = np.s_[top:top + h, left:left + w]
        mask = original[roi]
        keep = mask & (1 - remove[roi])
        _connect_hand(mask, keep, max(1, round(span * 0.022)))
        remove[roi][keep > 0] = 0
    body = np.isin(owner, [index["torso"], index["thigh_l"], index["thigh_r"]])
    labels = np.where(body & solid, owner + 1, 0).astype(np.uint8)
    while remove.any():
        spread = cv2.dilate(labels, None)
        active = (remove > 0) & (spread > 0)
        if not active.any():
            break
        owner[active] = spread[active] - 1
        labels[active] = spread[active]
        remove[active] = 0


def _flat_drawing(rgba, rest):
    """Viền khử răng cưa của hình vẽ cũng có alpha lẻ như ảnh chụp."""
    alpha = rgba[..., 3]
    _, top, _, height = cv2.boundingRect(alpha)
    if rest["neck"][1] - max(top, rest["head_top"][1]) < 0.235 * height:
        return False
    inside = cv2.erode(alpha, None) == 255
    if not inside.any():
        return False
    detail = cv2.absdiff(rgba, cv2.blur(rgba, (3, 3)))
    return np.mean(detail[inside, :3].max(axis=1) <= 1) > 0.52


def part_owners(rgba, skeleton, *, drawing=None):
    """Trả về chỉ số lớp chính mỗi pixel (uint8) và hai mép thân trước khi đệm."""
    rest, bones = skeleton.rest, skeleton.bones
    alpha = rgba[..., 3]
    y, x = np.nonzero(alpha)
    index = {bone["name"]: i for i, bone in enumerate(bones)}
    arm_bones = [(i, b) for i, b in enumerate(bones) if "arm" in b["name"]]
    leg_bones = [
        (i, b) for i, b in enumerate(bones) if b["name"].startswith(("thigh", "shin"))
    ]
    arm, arm_distance = _nearest(arm_bones, rest, x, y)
    leg, leg_distance = _nearest(leg_bones, rest, x, y)
    if drawing is None:
        drawing = _flat_drawing(rgba, rest)
    head, arms, legs, edges, garment = body_regions(
        rgba, rest, x, y, arm_distance, leg_distance, drawing=drawing
    )
    owner = np.full_like(alpha, index["torso"])
    owner[y[head], x[head]] = index["head"]
    owner[y[arms], x[arms]] = arm[arms]
    owner[y[legs], x[legs]] = leg[legs]
    _join_fragments(owner, alpha)
    soft = np.any((alpha > 0) & (alpha < 255))
    if not soft or not drawing:
        _anchor_parts(owner, alpha, skeleton)
    if garment is not None:
        garment, fabric = garment
        # Khi hai tay gặp nhau trước bụng, mảng áo bên dưới bị chia đôi.
        # Chỉ trả về phần vải trong thân, cách hẳn trục xương tay.
        span = rest["shoulder_r"][0] - rest["shoulder_l"][0]
        mid = np.interp(y, [rest["neck"][1], rest["hip"][1]],
                        [rest["neck"][0], rest["hip"][0]])
        cloth = garment & ~head & ~arms & (arm_distance > 0.15 * span)
        cloth &= (np.abs(x - mid) < 0.48 * span) & (y < rest["hip"][1] + span * 0.68)
        keep = cloth & np.isin(owner[y, x], [i for i, _ in arm_bones])
        if keep.sum() > 0.04 * span**2:
            restored = owner.copy()
            restored[y[keep], x[keep]] = np.where(legs[keep], leg[keep], index["torso"])
            # Tránh cắt rời một cẳng tay hoặc tạo một mảnh vải nổi.
            solid = alpha >= 128
            changed = np.unique(np.r_[owner[y[keep], x[keep]], restored[y[keep], x[keep]]])
            if all(
                cv2.connectedComponents(np.uint8(solid & (restored == i)))[0]
                <= cv2.connectedComponents(np.uint8(solid & (owner == i)))[0]
                for i in changed
            ):
                owner = restored
        take = fabric & np.isin(owner[y, x], [i for i, _ in arm_bones])
        if take.any():
            _return_clothing(owner, alpha, y[take], x[take], index, rest, span)
    return owner, edges


def _fit_shoulders(parts, bgra, owner, rest, edges, edits, *, drawing):
    """Đo vải giữa vai và khuỷu trên ảnh gốc, trước khi các lớp xoay tách ra."""
    alpha = bgra[..., 3]
    width = edges[1] - edges[0]
    h, w = alpha.shape
    for side, sign in zip("lr", (-1, 1)):
        name = f"upper_arm_{side}"
        part = parts.get(name)
        if part is None:
            continue
        shoulder = rest[f"shoulder_{side}"]
        dx, dy = rest[f"elbow_{side}"] - shoulder
        length = np.hypot(dx, dy)
        if length < 12 or sign * dx < 0.38 * length:
            continue
        edge = edges[0 if side == "l" else 1]
        _, pit = arm_layout(alpha, rest, side, edge, width)
        if (
            drawing
            and sign * dx > 0.8 * length
            and part.contact is None
            and "torso" in parts
        ):
            cx, cy = np.rint(shoulder).astype(int)
            r = round(0.85 * length)
            local = np.s_[max(0, cy - r) : cy + r + 1, max(0, cx - r) : cx + r + 1]
            if edits is None or not edits[local].any():
                sleeve = PlainSleeve.fit(part, parts["torso"], bgra, shoulder, dx, dy)
                if sleeve is not None:
                    part.shoulder = sleeve
                    continue
        if level_arm(shoulder, rest[f"elbow_{side}"], edge, sign, width, pit):
            if part.contact is not None and np.linalg.norm(part.contact) > 0.12 * length:
                continue
            cx, cy = np.rint(shoulder).astype(int)
            r = round(0.56 * length)
            area = np.s_[max(0, cy - r):cy + r, max(0, cx - r):cx + r]
            if edits is None or not edits[area].any():
                part.shoulder = SpreadShoulder(part, dx, dy)
            continue
        if part.contact is not None or pit is None:
            continue
        # Đo từ trục xương tới mép dưới tay áo. Trung vị của sáu lát cắt
        # tránh lấy nhầm chiều rộng thân nếu một lát còn đi qua nách.
        starts = shoulder + np.linspace(0.48, 0.75, 6)[:, None] * (dx, dy)
        normal = sign * np.array([-dy, dx]) / length
        samples = starts[:, None, :] + np.arange(0.62 * length)[:, None] * normal
        x, y = np.rint(samples).astype(int).transpose(2, 0, 1)
        inside = (x >= 0) & (x < w) & (y >= 0) & (y < h)
        solid = inside & (alpha[y.clip(0, h - 1), x.clip(0, w - 1)] >= 128)
        thickness = np.median(np.logical_and.accumulate(solid, axis=1).sum(axis=1)) - 0.25
        depth = pit[1] - shoulder[1]
        radius = round(min(0.74 * length, 0.46 * width, max(depth * 1.38, thickness * 2.2)))
        if thickness < 3 or radius < max(1.5 * thickness, depth):
            continue
        cx, cy = np.rint(shoulder).astype(int)
        if cx < radius or cy < radius or cx + radius > w or cy + radius > h:
            continue
        area = np.s_[cy - radius : cy + radius, cx - radius : cx + radius]
        if edits is not None and edits[area].any():
            continue
        # Không kéo theo bàn tay hoặc khuôn mặt che phía trước vai.
        crop = bgra[area].copy()
        keep = (owner[area] == PART_NAMES.index("torso")) | (owner[area] == PART_NAMES.index(name))
        crop[~keep] = 0
        if crop[radius, radius, 3] < 128:
            continue
        part.shoulder = Shoulder(
            crop, part, sign, np.arctan2(dy, sign * dx), thickness, (pit[0] - shoulder[0]) * sign, depth
        )


def _behind_arms(bgra, cloth, owner, layers, rest, index, edits):
    """Bù phần sườn và hông bị bàn tay che, chỉ dưới điểm tay đục hoàn toàn."""
    span = rest["shoulder_r"][0] - rest["shoulder_l"][0]
    if span < 20:
        return
    hip_x, hip_y = rest["hip"]
    neck_x, neck_y = rest["neck"]
    rows = np.arange(len(owner))
    center = np.interp(rows, [neck_y, hip_y], [neck_x, hip_x])
    opaque = bgra[..., 3] == 255
    if edits is not None:
        opaque &= edits == 0
    arm = np.isin(owner, [i for name, i in index.items() if "arm" in name])
    body_ids = (index["torso"], index["thigh_l"], index["thigh_r"])
    body = np.isin(owner, body_ids) & opaque
    active = False
    for side, sign in zip("lr", (-1, 1)):
        sx, sy = rest[f"shoulder_{side}"]
        ex, ey = rest[f"elbow_{side}"]
        wx, wy = rest[f"wrist_{side}"]
        if abs(wx - sx) >= span * 0.6 or not hand_near_hip((sx, sy), (ex, ey), (wx, wy)):
            continue
        active = True
        # Gần eo hẹp hơn hông. Giới hạn độ rộng để tránh đắp lại cả tay áo.
        limit = span * np.interp(
            rows, [sy, (sy + hip_y) / 2, hip_y, hip_y + span * 0.3],
            [0.44, 0.38, 0.49, 0.54],
        )
        # Suy mép vải từ các hàng còn thấy được cạnh hông và gấu váy.
        # Không để một điểm lẻ ở túi xách làm nở toàn bộ sườn.
        edge = (owner.shape[1] - 1 - body[:, ::-1].argmax(1) if sign > 0 else body.argmax(1))
        width = np.where(body.any(axis=1), (edge - center) * sign, 0).astype(np.float32)
        width = cv2.medianBlur(width[:, None], 5).ravel()
        width = np.clip(width, 0, 1.02 * span)
        radius = round(span * 0.6)
        # Nội suy phần bị che, giới hạn độ dốc của đường viền.
        delta = np.arange(-radius, radius + 1)
        nearby = width[(rows[:, None] + delta).clip(0, len(rows) - 1)]
        inferred = np.max(nearby - 0.18 * np.abs(delta), axis=1)
        blend = np.clip((rows - hip_y + 0.67 * span) / (0.38 * span), 0, 1)
        opposite = body.argmax(1) if sign > 0 else owner.shape[1] - 1 - body[:, ::-1].argmax(1)
        mirrored = np.clip((center - opposite) * sign, 0, 0.8 * span)
        inferred = np.maximum(inferred, np.minimum(mirrored, width + 0.25 * span))
        # Không kéo vải tới mép bàn tay. Suy sườn qua các hàng mà tay
        # không che vải, giới hạn phần nở do túi hoặc vạt áo ở phía kia.
        reach = np.where(body.any(axis=1), edge + sign, -1)
        covered = arm[rows, reach.clip(0, owner.shape[1] - 1)]
        clear = (~covered) & (width >= 0.23 * span) & (rows > sy)
        if clear.any():
            outline = np.interp(rows, rows[clear], width[clear])
            inferred = np.minimum(inferred, outline + 0.035 * span)
        # Tăng bề ngang từ từ xuống hông. Một ngưỡng cứng tại eo
        # sẽ để lại một bậc ngang đúng nơi bàn tay vừa rời khỏi áo.
        limit += blend * np.clip(inferred - limit, 0, 0.12 * span)
        limit = cv2.GaussianBlur(limit[:, None], (1, 0), max(1, 0.06 * span)).ravel()
        # Chỉ lan ra từ vải liền kề cùng hàng. Dừng ngay ở khe nền đầu tiên.
        adjacent = np.roll(body, sign, axis=1)
        adjacent[:, 0 if sign > 0 else -1] = False
        y, x = np.nonzero(arm & opaque & adjacent)
        keep = (y > sy + 0.2 * span) & (y < min(hip_y + span, wy + span * 0.61))
        keep &= ((x - center[y]) * sign > -0.14 * span) & ((x - center[y]) * sign < limit[y])
        y, x = y[keep], x[keep]
        if not y.size:
            continue
        dest = owner[y, x - sign]
        samples = (x[:, None] - sign * np.arange(2, 8)).clip(0, owner.shape[1] - 1)
        same = (owner[y[:, None], samples] == dest[:, None]) & opaque[y[:, None], samples]
        samples = np.where(same, samples, (x - sign)[:, None])
        colors = np.median(bgra[y[:, None], samples], axis=1)
        cols = x[:, None] + sign * np.arange(round(0.38 * span))
        valid = (cols - center[y, None]) * sign < limit[y, None]
        valid &= (cols >= 0) & (cols < owner.shape[1])
        cols = cols.clip(0, owner.shape[1] - 1)
        valid &= (arm & opaque)[y[:, None], cols]
        line, step = np.nonzero(np.logical_and.accumulate(valid, axis=1))
        yy, xx = y[line], cols[line, step]
        # Phản chiếu một dải vải cùng lớp theo khoảng cách tới mép
        # để hoa văn không thành các vạch ngang dài dưới bàn tay.
        src = (x[line] - sign * (step + 2)).clip(0, owner.shape[1] - 1)
        good = (owner[yy, src] == dest[line]) & opaque[yy, src]
        cloth[yy, xx] = colors[line]
        cloth[yy[good], xx[good]] = bgra[yy[good], src[good]]
        for i in body_ids:
            selected = dest[line] == i
            layers[i][yy[selected], xx[selected]] = 255
    if not active:
        return
    # Khi hai bàn tay chạm nhau, giữa bụng không còn vải cùng hàng để
    # lấy mẫu. Nối từ vải liền phía trên hoặc dưới, không bắc qua nền.
    hidden = arm & opaque
    for i in body_ids:
        hidden &= layers[i] == 0
    y, x = np.nonzero(hidden)
    inside = (np.abs(x - center[y]) < span * 0.36) & (y > neck_y + span * 0.35)
    gaps = np.cumsum(~opaque, axis=1)
    mid = np.rint(center[y]).astype(int).clip(0, owner.shape[1] - 1)
    inside &= opaque[y, mid] & (gaps[y, x] == gaps[y, mid])
    y, x = y[inside], x[inside]
    if not y.size:
        return
    # Hai tay bắt chéo có thể phủ kín cả hàng. Tận dụng cả dải vải
    # đã nối ngang phía trên hoặc dưới, tuyệt đối không lấy màu tay.
    stop = ~hidden
    visible = opaque & (body | (arm & ~hidden))
    above = np.maximum.accumulate(np.where(stop, rows[:, None], -1), axis=0)[y, x]
    below = np.minimum.accumulate(np.where(stop, rows[:, None], len(rows))[::-1], axis=0)[::-1][y, x]
    above = above.clip(0, len(rows) - 1)
    below = below.clip(0, len(rows) - 1)
    top = visible[above, x] & (~visible[below, x] | (y - above < below - y))
    src = np.where(top, above, below)
    ok = visible[src, x] & (np.abs(y - src) < span * 0.82)
    y, x, src = y[ok], x[ok], src[ok]
    # Lùi vào trong vải hai pixel để tránh lấy màu lẫn tại mép ngón.
    inset = (src + 2 * np.sign(src - y)).clip(0, len(rows) - 1)
    sample = np.where(body[inset, x] & (owner[inset, x] == owner[src, x]), inset, src)
    cloth[y, x] = cloth[sample, x]
    for i in body_ids:
        selected = (owner[src, x] == i) | (arm[src, x] & (layers[i][src, x] == 255))
        layers[i][y[selected], x[selected]] = 255


def cut_parts(rgba, skeleton, overlap=3, feather=2, *, edits=None):
    """Áp dụng nét sửa trước khi đệm phía thân và chồng lớp tại khuỷu, gối."""
    rest, bones = skeleton.rest, skeleton.bones
    alpha = rgba[..., 3]
    index = {b["name"]: i for i, b in enumerate(bones)}
    drawing = _flat_drawing(rgba, rest)
    owner, edges = part_owners(rgba, skeleton, drawing=drawing)
    if edits is not None:
        changed = (edits > 0) & (alpha > 0)
        owner[changed] = edits[changed] - 1
    layers = [np.where(owner == i, alpha, 0) for i in range(len(bones))]
    clearance = cv2.distanceTransform(alpha, cv2.DIST_L2, 5)
    for i, bone in enumerate(bones):
        if not bone["name"].startswith(("forearm", "shin")):
            continue
        parent = index[bone["parent"]]
        center = rest[bone["start"]]
        cx, cy = np.rint(center).astype(int)
        radius = min(
            bone["thickness"] / 2 + overlap,
            0.4 * min(bone["length"], bones[parent]["length"]),
        )
        # Giới hạn phần chồng theo độ dày thật để cẳng tay mảnh không nhô
        # thành hai đầu vuông khi hai đoạn xương gập sát nhau.
        if 0 <= cy < alpha.shape[0] and 0 <= cx < alpha.shape[1]:
            radius = min(radius, clearance[cy, cx] + 0.5)
        cap = joint_overlap(alpha, center, radius, feather)
        for dst, src in ((i, parent), (parent, i)):
            cv2.copyTo(cap, ((owner == src) & (cap > 0)).astype(np.uint8), layers[dst])

    bgra = cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA)
    y, x = np.nonzero(alpha)
    labels = owner[y, x]
    head = labels == index["head"]
    arms = np.isin(labels, [i for name, i in index.items() if "arm" in name])
    legs = ~(head | arms | (labels == index["torso"]))
    shirt = cover_joints(
        bgra, layers[index["torso"]], rest, edges, x, y, head, arms, legs
    )
    photo = np.any((alpha > 0) & (alpha < 255))
    if photo and not drawing:
        _behind_arms(bgra, shirt, owner, layers, rest, index, edits)
    parts = {}
    for i, (bone, layer) in enumerate(zip(bones, layers)):
        if bone["name"] != "head":
            _trim_padding(layer, owner == i)
        x, y, width, height = cv2.boundingRect(layer)
        if not width:
            continue
        area = np.s_[y : y + height, x : x + width]
        source = shirt if bone["name"].startswith(("torso", "thigh")) else bgra
        crop = source[area].copy()
        crop[..., 3] = layer[area]
        anchor = rest[bone["start"]] - (x, y)
        parts[bone["name"]] = Part(crop, (x, y), tuple(anchor))
    _bind_contacts(parts, skeleton, layers)
    _fit_shoulders(parts, bgra, owner, rest, edges, edits, drawing=drawing)
    # Áo ngắn tay có thể kết thúc ngay sát khuỷu. Đừng xoay miếng
    # màu áo trên mép lớp cẳng tay ra ngoài khi gập tay.
    if edits is None or not edits.any():
        for side in "lr":
            arm = parts.get(f"upper_arm_{side}")
            fore = parts.get(f"forearm_{side}")
            if arm and fore and isinstance(arm.shoulder, SpreadShoulder):
                axis = rest[f"wrist_{side}"] - rest[f"elbow_{side}"]
                length = np.linalg.norm(axis)
                if length < 14:
                    continue
                y, x = np.indices(fore.image.shape[:2], np.float32)
                along = (
                    (x - fore.anchor[0]) * axis[0] + (y - fore.anchor[1]) * axis[1]
                ) / length
                solid = fore.image[..., 3] > 225
                rear = fore.image[solid & (along < -2), :3]
                front = fore.image[solid & (along > 3) & (along < 9), :3]
                if len(rear) < 6 or len(front) < 6:
                    continue
                color = np.median(front, axis=0)
                if (
                    np.linalg.norm(np.median(rear, axis=0) - color) > 85
                    and np.max(np.std(front, axis=0)) < 26
                ):
                    fore.bent = fore.premultiplied.copy()
                    cap = along < 3
                    fore.bent[cap, :3] = np.rint(color * (fore.image[cap, 3:4] / 255))
    if photo and not drawing:
        for side in "lr":
            arm = parts.get(f"forearm_{side}")
            if arm is None or arm.contact is not None:
                continue
            elbow, wrist = rest[f"elbow_{side}"], rest[f"wrist_{side}"]
            x, y = np.rint(arm.anchor).astype(int)
            h, w = arm.image.shape[:2]
            if not (0 <= x < w and 0 <= y < h):
                continue
            inside = cv2.distanceTransform(arm.image[..., 3], cv2.DIST_L2, 5)
            radius = min(inside[y, x] + 1, 0.38 * np.linalg.norm(wrist - elbow))
            if radius < 4:
                continue
            cx, cy = np.rint(elbow).astype(int)
            r = round(radius) + 1
            if edits is None or not edits[max(0, cy-r):cy+r, max(0, cx-r):cx+r].any():
                arm.elbow = Elbow(arm, elbow, wrist, float(radius))
    return parts
