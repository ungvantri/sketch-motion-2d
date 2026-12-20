"""Tài nguyên OpenCV của sân khấu, dùng chung với chế độ không cửa sổ."""

from functools import lru_cache

import cv2

from src.compositing.layers import alpha_over
from src.paths import ASSETS, BACKGROUNDS
from src.preprocessing.image_input import load_image

SCENES = ("valley", "sunset", "galaxy")
DEFAULT_SCENE = SCENES[0]


@lru_cache(maxsize=6)
def backdrop(name, width, height):
    image = load_image(BACKGROUNDS / f"{name}.png")[..., :3].copy()
    return cv2.resize(image, (width, height), interpolation=cv2.INTER_AREA)


@lru_cache(maxsize=8)
def _sprite(name, size):
    image = load_image(ASSETS / "ui" / f"{name}.png")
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
