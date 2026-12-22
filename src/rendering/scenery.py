"""Tài nguyên OpenCV của sân khấu, dùng chung với chế độ không cửa sổ."""

import math
from dataclasses import dataclass
from functools import lru_cache

import cv2
import numpy as np

from src.character.image_io import load_image
from src.paths import BACKGROUNDS, GAME_SPRITES
from src.rendering.compositor import alpha_over

SCENES = ("valley", "sunset", "galaxy")
DEFAULT_SCENE = SCENES[0]
STAGE_SIZE = (800, 600)


@dataclass(eq=False, frozen=True)
class CustomBackground:
    """Chỉ giữ phần ảnh vừa sân khấu, không cần đường dẫn khi mở lại."""

    bgr: np.ndarray

    def __post_init__(self):
        if self.bgr.shape != (*STAGE_SIZE[::-1], 3) or self.bgr.dtype != np.uint8:
            raise ValueError("Phông nền phải là ảnh BGR 800 × 600 px.")


def load_background(path):
    """Cắt giữa trước khi đổi cỡ để ảnh dọc hoặc toàn cảnh không bị kéo méo."""
    source = load_image(path)
    h, w = source.shape[:2]
    width, height = STAGE_SIZE
    crop_w = min(w, max(1, round(h * width / height)))
    crop_h = min(h, max(1, round(w * height / width)))
    x, y = (w - crop_w) // 2, (h - crop_h) // 2
    crop = source[y : y + crop_h, x : x + crop_w]
    if crop.shape[2] == 4:
        if not crop[..., 3].any():
            raise ValueError("Phần ảnh dùng làm nền trong suốt hoàn toàn.")
        # Ghép lên trắng trước nội suy để màu ẩn ở pixel trong suốt không lem ra biên.
        alpha = crop[..., 3]
        channels = cv2.split(crop[..., :3])
        crop = cv2.merge([255 - cv2.multiply(255 - c, alpha, scale=1 / 255) for c in channels])
    method = cv2.INTER_AREA if crop_w > width else cv2.INTER_LINEAR
    return CustomBackground(cv2.resize(crop, STAGE_SIZE, interpolation=method))


def backdrop(scene, width, height):
    if isinstance(scene, CustomBackground):
        if (width, height) == STAGE_SIZE:
            return scene.bgr
        return cv2.resize(scene.bgr, (width, height), interpolation=cv2.INTER_AREA)
    if scene not in SCENES:
        raise ValueError("Phông nền không hợp lệ.")
    return _builtin_backdrop(scene, width, height)


@lru_cache(maxsize=6)
def _builtin_backdrop(name, width, height):
    image = load_image(BACKGROUNDS / f"{name}.png")[..., :3].copy()
    return cv2.resize(image, (width, height), interpolation=cv2.INTER_AREA)


@lru_cache(maxsize=8)
def _sprite(name, size):
    image = load_image(GAME_SPRITES[name])
    return cv2.resize(image, (size, size), interpolation=cv2.INTER_AREA)


def sprite(frame, name, x, y, size):
    """Cắt tại biên màn hình, kể cả khi vật đang rơi từ y âm."""
    h, w = frame.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(w, x + size), min(h, y + size)
    if x0 >= x1 or y0 >= y1:
        return
    layer = _sprite(name, size)[y0 - y : y1 - y, x0 - x : x1 - x]
    view = frame[y0:y1, x0:x1]
    view[:] = alpha_over(view, layer)


def draw_mole(frame, game):
    x, y = game.target
    remaining = 1 - game.age / game.lifetime
    ink, white = (34, 41, 33), (235, 250, 255)
    color = (40, 211, 255) if game.golden else (156, 211, 56) if remaining > 0.3 else (55, 80, 255)
    cv2.circle(frame, (x, y), 41, ink, -1, cv2.LINE_AA)
    cv2.ellipse(frame, (x, y), (38, 38), -90, 0, 360 * remaining, color, 5, cv2.LINE_AA)
    cv2.circle(frame, (x, y), 34, (121, 236, 255) if game.golden else white, -1, cv2.LINE_AA)
    sprite(frame, "mole", x - 34, y - 34, 68)
    if game.golden:
        cv2.circle(frame, (x + 32, y - 28), 16, ink, -1, cv2.LINE_AA)
        cv2.putText(frame, "x3", (x + 22, y - 23), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2, cv2.LINE_AA)
    if game.feedback:
        (px, py), points, ttl = game.feedback
        for i in range(8):
            angle = i * math.pi / 4
            radius = 60 - ttl * 2
            center = (px + round(radius * math.cos(angle)), py + round(radius * math.sin(angle)))
            cv2.circle(frame, center, ttl // 4 + 1, (36, 208, 255) if points else white, -1, cv2.LINE_AA)


def draw_obstacles(frame, game):
    size = game.size
    if game.warning:
        x, shield = game.warning
        color = (146, 148, 9) if shield else (33, 72, 211)
        lane = frame[:, x : x + size]
        cv2.addWeighted(lane, 0.84, np.full_like(lane, color), 0.16, 0, dst=lane)
        for y in (76, 91):
            pts = np.int32([(x + 13, y), (x + size // 2, y + 10), (x + size - 13, y)])
            cv2.polylines(frame, [pts], False, (240, 250, 255), 9, cv2.LINE_AA)
            cv2.polylines(frame, [pts], False, color, 5, cv2.LINE_AA)
    for item in game.obstacles:
        x, y = int(item["x"]), int(item["y"])
        if item.get("shield"):
            center = (x + 30, y + 30)
            cv2.circle(frame, center, 29, (238, 250, 255), -1, cv2.LINE_AA)
            cv2.circle(frame, center, 26, (142, 131, 5), -1, cv2.LINE_AA)
            polygon = np.int32([(0, -17), (15, -11), (12, 7), (0, 17), (-12, 7), (-15, -11)])
            cv2.fillConvexPoly(frame, polygon + np.int32(center), (225, 253, 228), cv2.LINE_AA)
            cv2.line(frame, (x + 30, y + 20), (x + 30, y + 39), (174, 186, 45), 4, cv2.LINE_AA)
        else:
            sprite(frame, "hit" if item["hit"] else "box", x, y, size)
