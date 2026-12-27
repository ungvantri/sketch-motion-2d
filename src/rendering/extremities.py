"""Biến dạng cục bộ trên lớp đã nhân alpha, chỉ dùng cho động tác mẫu."""

import math

import cv2
import numpy as np


def plant_foot(texture, anchor, bone, turn):
    """Xoay bù quanh mắt cá. Phần cổ tất chuyển dần sang góc cẳng chân."""
    if abs(turn) < 0.01 or bone["length"] < 12:
        return texture, anchor
    axis = math.radians(bone["rest_angle"])
    ankle = np.add(
        anchor, np.multiply(bone["length"], (math.cos(axis), math.sin(axis)))
    )
    # Chừa chỗ cho mũi giày khi quay ngược lại trong hệ tọa độ lớp.
    pad = round(0.45 * bone["length"]) + 3
    h, w = texture.shape[:2]
    y, x = np.indices((h + 2 * pad, w + 2 * pad), np.float32)
    x -= float(ankle[0] + pad)
    y -= float(ankle[1] + pad)
    weight = np.clip(1 + y / (0.44 * bone["length"]), 0, 1)
    a = math.radians(turn) * weight**2 * (3 - 2 * weight)
    c, s = np.cos(a), np.sin(a)
    mx = c * x - s * y + float(ankle[0])
    my = s * x + c * y + float(ankle[1])
    return cv2.remap(texture, mx, my, cv2.INTER_LINEAR), np.add(anchor, pad)


def _glove(part, bone):
    """Vẽ găng cho bài đấm, theo đúng trục và bề rộng cổ tay của nhân vật."""
    texture = part.premultiplied
    yy, xx = np.nonzero(texture[..., 3] >= 128)
    if not len(xx) or bone["length"] < 10:
        return texture, part.anchor, texture
    a = math.radians(bone["rest_angle"])
    along = np.array([math.cos(a), math.sin(a)])
    normal = np.array([-along[1], along[0]])
    wrist = np.add(part.anchor, bone["length"] * along)
    points = np.column_stack((xx, yy)) - wrist
    u, v = points @ along, points @ normal
    base = (u > -0.22 * bone["length"]) & (u < 0)
    if base.sum() < 5:
        return texture, part.anchor, texture
    radius = np.clip(np.ptp(v[base]) * 0.83, 6, bone["length"] * 0.39)
    pad = round(3 * radius)
    raw = cv2.copyMakeBorder(texture, pad, pad, pad, pad, cv2.BORDER_CONSTANT)
    y, x = np.indices(raw.shape[:2], np.float32)
    dx, dy = x - float(wrist[0] + pad), y - float(wrist[1] + pad)
    t = (dx * float(along[0]) + dy * float(along[1])) / radius
    r = (
        dx * float(normal[0]) + dy * float(normal[1]) - float(np.median(v[base]))
    ) / radius
    if bone["name"].endswith("_l"):
        r = -r
    out = raw.copy()
    out[t > -0.12] = 0

    def paint(distance, color, light=1.0):
        alpha = np.clip(0.5 - distance * radius, 0, 1)[..., None]
        layer = np.full_like(out, 255, dtype=np.float32)
        layer[..., :3] = np.minimum(
            255, np.asarray(color) * np.asarray(light)[..., None]
        )
        out[:] = np.rint(out * (1 - alpha) + layer * alpha)

    ink = (26, 26, 50)
    red = (50, 53, 213)
    # Mặt găng, ngón cái gập, quai cổ tay. Phủ cả các ngón dang trên ảnh gốc.
    face = np.hypot(
        np.maximum(abs(t - 0.93) - 0.37, 0), np.maximum(abs(r + 0.09) - 0.33, 0)
    )
    paint(face - 0.84, ink)
    light = 0.70 + 0.55 * np.exp(-((t - 1.3) ** 2 + (r + 0.52) ** 2))
    paint(face - 0.69, red, light)
    thumb = np.hypot((t - 0.68) * 0.78, r - 0.56)
    paint(thumb - 0.55, ink)
    paint(thumb - 0.42, red, light)
    band = np.maximum(abs(t + 0.15) - 0.40, abs(r) - 0.86)
    paint(band, ink)
    paint(band + 0.13, (40, 43, 157))
    paint(np.maximum(abs(t + 0.18) - 0.10, abs(r) - 0.70), (220, 233, 250))
    return out, np.add(part.anchor, pad), raw


def close_hand(part, bone, amount):
    if part.fist is None:
        part.fist = _glove(part, bone)
    glove, anchor, raw = part.fist
    if amount >= 1:
        return glove, anchor
    return cv2.addWeighted(raw, 1 - amount, glove, amount, 0), anchor
