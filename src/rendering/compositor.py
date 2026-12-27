"""Ghép các ảnh con đã biến đổi thành một khung hình."""

import cv2
import numpy as np

from src.rendering.affine import part_matrix, warp_part_roi
from src.rendering.elbow import curve_joint
from src.rendering.extremities import close_hand, plant_foot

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


def _contact_shifts(parts, skeleton, deltas):
    """Bù chênh lệch giữa hai phép xoay tại mép chung, truyền xuống các xương con."""
    shifts = {}
    for bone in skeleton.bones:
        name, parent = bone["name"], bone["parent"]
        if name not in parts:
            continue
        offset = parts[name].contact
        if offset is not None and parent in parts:
            # Tại tư thế gốc hoặc khi hai lớp xoay cùng góc, hiệu hai ma trận bằng 0.
            a, b = np.radians([deltas[parent], deltas[name]])
            s, c = np.sin(a) - np.sin(b), np.cos(a) - np.cos(b)
            shifts[name] = np.array([[c, -s], [s, c]]) @ offset + shifts.get(parent, 0)
        elif parent in shifts:
            shifts[name] = shifts[parent]
    return shifts


def _crossing(joints, side):
    """Độ vươn vào trong theo trục hai vai, kể cả khi thân nghiêng."""
    if not all(
        k in joints
        for k in ("shoulder_l", "shoulder_r", f"wrist_{side}", f"elbow_{side}")
    ):
        return 0.0
    a = np.asarray(joints[f"shoulder_{side}"])
    b = joints["shoulder_l" if side == "r" else "shoulder_r"]
    across = b - a
    length2 = max(1.0, float(across @ across))
    return max(
        float((joints[f"{joint}_{side}"] - a) @ across) / length2
        for joint in ("wrist", "elbow")
    )


def layer_order(facing, joints=None):
    if not facing:
        return DRAW_ORDER
    near, far = ("l", "r") if facing > 0 else ("r", "l")
    order = [f"shin_{far}", f"thigh_{far}", f"shin_{near}", f"thigh_{near}"]
    # Tay xa đưa qua ngực phải đi cùng cả ống tay. Đưa riêng cổ tay
    # ra trước khiến lòng bàn tay lộ ra từ sau thân mà không có cẳng tay.
    crossed = joints is not None and _crossing(joints, far) > 0.25
    if not crossed:
        order.extend((f"upper_arm_{far}", f"forearm_{far}"))
    order.extend(("torso", f"upper_arm_{near}"))
    if crossed:
        order.append(f"upper_arm_{far}")
    order.extend(("head", f"forearm_{near}"))
    if crossed:
        order.append(f"forearm_{far}")
    return order


def _contact_shadow(view, under, opacity, strength):
    """Bóng tiếp xúc phía dưới tay, giới hạn trong lớp nhân vật đã vẽ."""
    blurred = cv2.GaussianBlur(opacity, (9, 9), 2.1)
    # Không đổ bóng lên nền, không thay mặt nạ dùng cho va chạm.
    shadow = cv2.multiply(blurred[:-2], under[2:], scale=strength / 255)
    factor = cv2.cvtColor(cv2.bitwise_not(shadow), cv2.COLOR_GRAY2BGR)
    cv2.multiply(view[2:], factor, dst=view[2:], scale=1 / 255)


def render_character(parts, skeleton, joints, deltas, background, *, forearms=None, facing=0, body=None, pose=None):
    """Biến dạng từng ảnh con theo tư thế mới rồi ghép lên nền.

    Trả về khung BGR và alpha toàn thân. Khi chơi đập chuột, giữ cả vùng alpha
    cẳng tay và góc trên trái từng vùng trong cùng hệ tọa độ sân khấu.
    """
    h, w = background.shape[:2]
    frame = background.copy()
    union = np.zeros((h, w), np.uint8)
    bone = {b["name"]: b for b in skeleton.bones}
    shifts = _contact_shifts(parts, skeleton, deltas)
    if body is not None and any(deltas.values()) and body.ready():
        body.begin(joints, (h, w), deltas)
    else:
        body = None

    crossing = {s: _crossing(joints, s) for s in "lr"}
    order = layer_order(facing, joints)
    if not facing and any(deltas.get(f"upper_arm_{s}", 0) for s in "lr"):
        # Tay áo dừng ở cổ. Cẳng tay và bàn tay có thể đi trước mặt.
        order = [n for n in order if n != "head"]
        order.insert(order.index("forearm_l"), "head")
    for name in order:
        if name not in parts:
            continue
        part, b = parts[name], bone[name]
        texture, anchor = part.premultiplied, part.anchor
        if part.bent is not None:
            turn = abs((deltas[name] - deltas[b["parent"]] + 180) % 360 - 180)
            mix = min(1, turn / 45)
            texture = cv2.addWeighted(texture, 1 - mix, part.bent, mix, 0)
        if part.elbow is not None:
            texture = part.elbow.deform(texture, deltas[name], deltas[b["parent"]])
        if part.shoulder is not None:
            texture, anchor = part.shoulder.deform(
                texture, anchor, deltas[name], deltas["torso"]
            )
        if name.startswith("shin_") and getattr(pose, "plant", 0):
            texture, anchor = plant_foot(texture, anchor, b, deltas[name] * pose.plant)
        if name.startswith("forearm_") and getattr(pose, "fist", 0):
            texture, anchor = close_hand(part, b, pose.fist)
        M = part_matrix(anchor, joints[b["start"]], deltas[name])
        if name in shifts:
            M[:, 2] += shifts[name]
        warped = warp_part_roi(texture, M, w, h, premultiplied=True)
        if warped is None:
            continue
        layer, x0, y0 = warped
        # Trò chơi chỉ làm mượt màu, giữ nguyên alpha và vùng va chạm.
        if body is not None and pose is not None and "arm_" in name:
            curve_joint(layer, (x0, y0), joints, name[-1])
        if name.startswith("forearm_") and deltas[name] != deltas[b["parent"]]:
            upper = parts.get(b["parent"])
            outline = upper.shoulder if upper else None
            if getattr(outline, "outlined", False):
                # Nối phần trắng giữa hai đoạn trên hình nét đen. Không
                # chạm tới đường bao ngoài hoặc những vùng đã được tô tay.
                center = np.rint(np.subtract(joints[b["start"]], (x0, y0))).astype(int)
                core = np.zeros(layer.shape[:2], np.uint8)
                cv2.circle(core, tuple(center), outline.line_radius, 255, -1)
                layer[(core > 0) & (layer[..., 3] == 255), :3] = outline.inner
        ys, xs = slice(y0, y0 + layer.shape[0]), slice(x0, x0 + layer.shape[1])
        opacity = cv2.extractChannel(layer, 3)
        if body is not None:
            body.layer(b, anchor, M, opacity, ys, xs)
        inverse = cv2.bitwise_not(opacity)
        # Màu lớp đã nhân alpha trước nội suy. Chỉ cần làm mờ nền và cộng lớp.
        view = frame[ys, xs]
        if "arm_" in name and opacity.shape[0] > 3:
            strength = np.clip((crossing[name[-1]] - 0.04) * 2.8, 0, 1)
            strength *= min(1, abs(deltas[name] - deltas["torso"]) / 30)
            if strength > 0:
                _contact_shadow(view, union[ys, xs], opacity, 0.38 * strength)
        cv2.multiply(view, cv2.cvtColor(inverse, cv2.COLOR_GRAY2BGR), dst=view, scale=1 / 255)
        cv2.add(view, cv2.cvtColor(layer, cv2.COLOR_BGRA2BGR), dst=view)
        region = union[ys, xs]
        cv2.multiply(region, inverse, dst=region, scale=1 / 255)
        cv2.add(region, opacity, dst=region)
        if forearms is not None and name.startswith("forearm_"):
            forearms[name[-1]] = (opacity, x0, y0)
    if body is not None:
        body.apply(frame, union, joints)
    return frame, union


def character_bbox(alpha, threshold=ALPHA_THRESHOLD):
    """Hộp bao (x, y, rộng, cao) của vùng nhân vật; None nếu không có gì."""
    box = cv2.boundingRect(cv2.compare(alpha, threshold, cv2.CMP_GT))
    return box if box[2] else None
