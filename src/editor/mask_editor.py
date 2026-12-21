"""Tô, xóa và đối chiếu mặt nạ với ảnh gốc hoặc ảnh đã lọc."""

import cv2
import numpy as np
import pygame as pg

from src.editor.canvas import MaskEditor
from src.editor.controls import (
    BACK,
    ENTER,
    History,
    ToHome,
    board,
    brush_controls,
    brush_size,
    cursor,
    history_buttons,
    preview,
)
from src.ui.studio import (
    BG,
    INK,
    LINE,
    STAGE,
    Studio,
    box,
    label,
)


def run_mask_screen(screen, drawing, mask, bounds=None, cleaned=None):
    ui, clock = Studio(screen), pg.time.Clock()
    alpha = drawing[..., 3] if drawing.shape[2] == 4 else None
    views = ["Tách nền", "Ảnh gốc"] + (["Sau lọc"] if cleaned is not None else [])
    zooms = (0.5, 1.0, 1.14)
    zoom, radius, mode, bg = 2, 6, 0, 0
    erase, held, prev = False, None, None
    history = History(mask)
    sprite = None
    hints = [
        ("Chuột trái", "Dùng công cụ đã chọn"),
        ("Chuột phải", "Xóa nhanh một vùng"),
        ("Lăn chuột", "Đổi cỡ cọ"),
        ("Tab", "So sánh với ảnh gốc"),
        ("− / +", "Thu nhỏ hoặc phóng to"),
        ("Z / Y", "Hoàn tác hoặc làm lại"),
        BACK,
        ("Enter", "Nhận diện khung xương"),
    ]
    while True:
        ui.start(1, True)
        s = ui.surface
        if sprite is None:
            source = cleaned if mode == 2 else drawing
            sprite = preview(source, mask if mode == 0 else np.full_like(mask, 255), bg)
        scale = zooms[zoom]
        rect = board(ui, sprite, scale)
        editor = MaskEditor(mask, scale, rect.x, rect.y, bounds, alpha)
        if rect.collidepoint(ui.pointer) and mode == 0:
            cursor(ui, max(2, round(radius * scale)))
        ui.status("Tab để đối chiếu với ảnh gốc.", "400 × 500 px", "keys")
        box(s, (31, 108, 145, 42), BG, 6, LINE)
        ui.button("zoomout", (32, 109, 39, 40), symbol="minus")
        label(s, f"{scale:.0%}", 104, 129, 15, INK, 750, "center")
        ui.button("zoomin", (136, 109, 39, 40), symbol="plus")
        ui.sidebar("Tách nền", "Tô phần cần giữ, xóa phần thừa.")
        ui.options(list(range(len(views))), views, 240, mode)
        label(s, "Công cụ chỉnh sửa", 892, 319, 16, INK, 750)
        ui.button("pen", (892, 341, 127, 46), "Tô thêm", "pen", "outline", not erase)
        ui.button("erase", (1029, 341, 127, 46), "Xóa bớt", "erase", "outline", erase)
        brush_controls(ui, 420, radius, 40)
        label(s, "Nền xem trước", 892, 495, 16, INK, 750)
        ui.options(
            ["grid", "dark", "white"], ["Ô lưới", "Tối", "Sáng"], 515, ("grid", "dark", "white")[bg], 37
        )
        history_buttons(ui, 564)
        ui.next("Tự nhận khớp")
        ui.finish(hints)
        for e, pos, action, key in ui.events():
            if action == "home":
                raise ToHome
            if key in ENTER or action == "next":
                if min(cv2.boundingRect(mask)[2:]) >= 2:
                    return mask
                ui.notify("Hãy tô đủ vùng nhân vật để dựng xương.")
            elif key == pg.K_BACKSPACE or action == "back":
                return None
            elif history.handle(action, key):
                mode, held, sprite = 0, None, None
            elif action in ("pen", "erase"):
                erase, mode, sprite = action == "erase", 0, None
            elif isinstance(action, int) or key == pg.K_TAB:
                mode = (mode + 1) % len(views) if key == pg.K_TAB else action
                sprite, held = None, None
            elif action in ("grid", "dark", "white"):
                bg = ("grid", "dark", "white").index(action)
                sprite = None
            elif key in (pg.K_MINUS, pg.K_KP_MINUS, pg.K_EQUALS, pg.K_PLUS, pg.K_KP_PLUS) or action in (
                "zoomin",
                "zoomout",
            ):
                delta = -1 if key in (pg.K_MINUS, pg.K_KP_MINUS) or action == "zoomout" else 1
                zoom = min(len(zooms) - 1, max(0, zoom + delta))
                held = None
                # Các sự kiện trong cùng lượt đã dùng ngay phép đổi mới.
                scale = zooms[zoom]
                rect.size = tuple(round(v * scale) for v in drawing.shape[1::-1])
                rect.center = STAGE.center
                editor = MaskEditor(mask, scale, rect.x, rect.y, bounds, alpha)
            elif e.type == pg.MOUSEWHEEL:
                radius = max(1, min(40, radius + e.y))
            elif e.type == pg.MOUSEBUTTONDOWN:
                if action == "brush":
                    held, radius = "size", brush_size(pos, 40)
                elif e.button in (1, 3) and rect.collidepoint(pos):
                    history.mark()
                    mode, sprite = 0, None
                    held, prev = ("erase" if e.button == 3 or erase else "paint"), None
                    if editor.paint(*pos, radius=radius, add=held == "paint"):
                        prev = pos
            elif e.type == pg.MOUSEMOTION and held:
                if held == "size":
                    radius = brush_size(pos, 40)
                else:
                    painted = editor.paint(*pos, radius=radius, add=held == "paint", previous=prev)
                    prev, sprite = pos if painted else None, None
            elif e.type == pg.MOUSEBUTTONUP:
                held, prev = None, None
        clock.tick(45)
