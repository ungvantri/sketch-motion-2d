"""Nhân vật mẫu vẽ bằng code (không cần ảnh thật) dùng cho thử nghiệm và chế độ --sample."""

import cv2
import numpy as np

from src.paths import ASSETS
from src.preprocessing.image_input import load_image


def mochi():
    """Nhân vật của giao diện. Mẫu áo trắng bên dưới vẫn dành cho thực nghiệm."""
    return load_image(ASSETS / "ui" / "mochi.png")


def mochi_parts(skeleton):
    """Tách mười lớp gốc của minh họa, giữ phần bị che ở tư thế dang tay."""
    from src.compositing.layers import DRAW_ORDER
    from src.rigging.parts import Part

    layers = load_image(ASSETS / "ui" / "mochi_layers.png")
    starts = {bone["name"]: skeleton.rest[bone["start"]] for bone in skeleton.bones}
    parts = {}
    for name, layer in zip(DRAW_ORDER, np.hsplit(layers, len(DRAW_ORDER))):
        x, y, w, h = cv2.boundingRect(layer[..., 3])
        crop = layer[y:y+h, x:x+w].copy()
        parts[name] = Part(crop, (x, y), tuple(starts[name] - (x, y)))
    return parts


MOCHI_JOINTS = {
    "hip": (200, 314), "neck": (200, 221), "head_top": (200, 86),
    "shoulder_l": (151, 236), "elbow_l": (105, 236), "wrist_l": (54, 236),
    "shoulder_r": (249, 236), "elbow_r": (295, 236), "wrist_r": (346, 236),
    "hip_l": (176, 314), "knee_l": (176, 369), "ankle_l": (176, 425),
    "hip_r": (224, 314), "knee_r": (224, 369), "ankle_r": (224, 425),
}

# Vị trí khớp của nhân vật dang tay (_l/_r theo ẢNH)
REST_JOINTS = {
    "hip": (200, 300), "neck": (200, 168), "head_top": (200, 95),
    "shoulder_l": (168, 186), "elbow_l": (108, 186), "wrist_l": (45, 186),
    "shoulder_r": (232, 186), "elbow_r": (292, 186), "wrist_r": (355, 186),
    "hip_l": (176, 300), "knee_l": (176, 378), "ankle_l": (176, 452),
    "hip_r": (224, 300), "knee_r": (224, 378), "ankle_r": (224, 452),
}

SKIN, PANTS, WHITE, INK = (170, 200, 245), (160, 90, 40), (255, 255, 255), (20, 20, 20)

# (hình, tham số) của từng phần thân, từ SAU ra TRƯỚC. Dùng chung cho hình vẽ và mặt nạ chuẩn.
_SHAPES = [("box", (158, 300), (194, 455), "pants"), ("box", (206, 300), (242, 455), "pants"),
           ("box", (168, 165), (232, 305), "shirt"), ("box", (45, 172), (168, 200), "skin"),
           ("box", (232, 172), (355, 200), "skin"), ("circle", (200, 130), 36, "skin")]


def draw_character(shirt=WHITE, size=(500, 400), ink=INK):
    """Vẽ nhân vật trên giấy trắng. Áo màu TRẮNG (giống màu giấy) để thử tách nền."""
    h, w = size
    img = np.full((h, w, 3), 255, np.uint8)
    colors = {"pants": PANTS, "shirt": shirt, "skin": SKIN}
    for shape in _SHAPES:
        if shape[0] == "box":
            cv2.rectangle(img, shape[1], shape[2], colors[shape[3]], -1)
            cv2.rectangle(img, shape[1], shape[2], ink, 3)
        else:
            cv2.circle(img, shape[1], shape[2], colors[shape[3]], -1)
            cv2.circle(img, shape[1], shape[2], ink, 3)
    cv2.circle(img, (188, 124), 3, ink, -1)             # mắt
    cv2.circle(img, (212, 124), 3, ink, -1)
    return img


def character_ground_truth(size=(500, 400)):
    """Mặt nạ CHUẨN (đáp án đúng) để chấm điểm: tô đặc đúng các hình đã vẽ."""
    h, w = size
    gt = np.zeros((h, w), np.uint8)
    for shape in _SHAPES:
        if shape[0] == "box":
            cv2.rectangle(gt, shape[1], shape[2], 255, -1)
            cv2.rectangle(gt, shape[1], shape[2], 255, 3)
        else:
            cv2.circle(gt, shape[1], shape[2], 255, -1)
            cv2.circle(gt, shape[1], shape[2], 255, 3)
    return gt


def make_paper_photo(img, seed=0, shadow=0.65, noise=8):
    """Giả lập ảnh chụp giấy: bóng đổ chéo (tối dần sang trái) + nhiễu."""
    rng = np.random.default_rng(seed)
    h, w = img.shape[:2]
    shade = np.linspace(shadow, 1.0, w)[None, :, None] * np.ones((h, 1, 1))
    noisy = img * shade + rng.normal(0, noise, img.shape)
    return np.clip(noisy, 0, 255).astype(np.uint8)


def make_background(w, h):
    """Nền ảo: gradient xanh tối và một vạch mặt đất."""
    t = np.linspace(0, 1, h)[:, None, None]
    top, bottom = np.array([70, 40, 30]), np.array([40, 30, 20])
    bg = (top * (1 - t) + bottom * t) * np.ones((1, w, 1))
    bg = bg.astype(np.uint8)
    cv2.line(bg, (0, h - 12), (w, h - 12), (90, 120, 90), 3)
    return bg
