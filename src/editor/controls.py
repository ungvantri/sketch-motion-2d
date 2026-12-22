"""Vùng xem trước, cọ và lịch sử thao tác dùng chung giữa các màn hình."""

import numpy as np
import pygame as pg

from src.character.background_removal import make_bgra
from src.rendering.compositor import alpha_over
from src.ui.display import bgr_to_surface
from src.ui.studio import (
    ACCENT,
    INK,
    LINE,
    STAGE,
    WHITE,
    box,
    disk,
    label,
)

ENTER = (pg.K_RETURN, pg.K_KP_ENTER)
BACK = ("Backspace", "Quay lại bước trước")


def sheet(s, r):
    box(s, r.inflate(2, 2), WHITE, 1, "#CDCCC2", shadow=True)
    for x, dx in [(r.left - 6, -9), (r.right + 6, 9)]:
        for y, dy in [(r.top - 6, -9), (r.bottom + 6, 9)]:
            pg.draw.line(s, "#A8AA9D", (x, y), (x + dx, y))
            pg.draw.line(s, "#A8AA9D", (x, y), (x, y + dy))


def brush_controls(ui, y, width, limit, title="Cỡ cọ", unit=" px"):
    s = ui.surface
    label(s, title, 892, y, 16, INK, 750)
    label(s, f"{width}{unit}", 1156, y, 16, ACCENT, 750, "midright")
    ui.zone("brush", (892, y + 14, 264, 34))
    x = 902 + round(244 * (width - 1) / (limit - 1))
    box(s, (902, y + 28, 244, 6), LINE, 3)
    if x > 902:
        box(s, (902, y + 28, x - 902, 6), ACCENT, 3)
    disk(s, x, y + 31, 10, ACCENT)
    disk(s, x, y + 31, 5, WHITE)


def brush_size(pos, limit):
    return 1 + round((limit - 1) * max(0, min(1, (pos[0] - 902) / 244)))


def history_buttons(ui, y):
    for i, (key, name) in enumerate([("undo", "Hoàn tác"), ("redo", "Làm lại")]):
        ui.button(key, (892 + i * 136, y, 128, 44), name, key, "outline", size=15)


class History:
    """Giữ tối đa 24 trạng thái của ảnh hoặc bảng tọa độ khớp."""

    def __init__(self, array):
        self.array = array
        self.past, self.future = [], []

    def mark(self):
        self.past = self.past[-23:] + [self.array.copy()]
        self.future.clear()

    def handle(self, action, key):
        if key in (pg.K_z, pg.K_y):
            action = "undo" if key == pg.K_z else "redo"
        if action not in ("undo", "redo"):
            return False
        src, dest = (self.past, self.future) if action == "undo" else (self.future, self.past)
        if src:
            dest.append(self.array.copy())
            if isinstance(self.array, dict):
                self.array.update(src.pop())
            else:
                self.array[:] = src.pop()
        return True


def cursor(ui, radius):
    if STAGE.collidepoint(ui.pointer) and not ui.help:
        ui.cursor = pg.SYSTEM_CURSOR_CROSSHAIR
        pg.draw.circle(ui.surface, INK, ui.pointer, radius + 1, 2)
        pg.draw.circle(ui.surface, WHITE, ui.pointer, radius, 1)


class ToHome(Exception):
    """Điều hướng về màn hình chọn hình vẽ."""


def preview(drawing, mask, bg):
    h, w = drawing.shape[:2]
    if bg == 0:
        grid = (np.arange(w)[None, :] // 18 + np.arange(h)[:, None] // 18) % 2
        background = np.array([[250, 251, 251], [227, 229, 229]], np.uint8)[grid]
    else:
        background = np.full((h, w, 3), (46, 46, 43) if bg == 1 else (255, 255, 255), np.uint8)
    return bgr_to_surface(alpha_over(background, make_bgra(drawing, mask)))


def board(ui, sprite, scale):
    size = tuple(round(v * scale) for v in sprite.get_size())
    rect = pg.Rect((0, 0), size)
    rect.center = STAGE.center
    sheet(ui.surface, rect)
    ui.surface.blit(pg.transform.smoothscale(sprite, size), rect)
    return rect
