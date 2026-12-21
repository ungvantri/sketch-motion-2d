"""Nhân vật Mochi với khớp và ảnh từng bộ phận đã vẽ sẵn."""

import cv2
import numpy as np

from src.character.image_io import load_image
from src.paths import MOCHI_IMAGE, MOCHI_LAYERS


def mochi():
    """Đọc ảnh Mochi cho trình chọn nhân vật."""
    return load_image(MOCHI_IMAGE)


def mochi_parts(skeleton):
    """Tách mười lớp gốc của minh họa, giữ phần bị che ở tư thế dang tay."""
    from src.rendering.compositor import DRAW_ORDER
    from src.rigging.body_parts import Part

    layers = load_image(MOCHI_LAYERS)
    starts = {bone["name"]: skeleton.rest[bone["start"]] for bone in skeleton.bones}
    parts = {}
    for name, layer in zip(DRAW_ORDER, np.hsplit(layers, len(DRAW_ORDER))):
        x, y, w, h = cv2.boundingRect(layer[..., 3])
        crop = layer[y : y + h, x : x + w].copy()
        parts[name] = Part(crop, (x, y), tuple(starts[name] - (x, y)))
    return parts


MOCHI_JOINTS = {
    "hip": (200, 314),
    "neck": (200, 221),
    "head_top": (200, 86),
    "shoulder_l": (151, 236),
    "elbow_l": (105, 236),
    "wrist_l": (54, 236),
    "shoulder_r": (249, 236),
    "elbow_r": (295, 236),
    "wrist_r": (346, 236),
    "hip_l": (176, 314),
    "knee_l": (176, 369),
    "ankle_l": (176, 425),
    "hip_r": (224, 314),
    "knee_r": (224, 369),
    "ankle_r": (224, 425),
}
