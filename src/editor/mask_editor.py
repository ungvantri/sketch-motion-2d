"""Tô, xóa và đối chiếu mặt nạ với ảnh gốc hoặc ảnh đã lọc."""

import cv2
import numpy as np
import pygame as pg

from src.character.background_removal import character_mask
from src.character.subject_mask import SubjectError, subject_mask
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


def run_mask_screen(screen, drawing, mask, bounds=None, cleaned=None, *, mask_note=""):
    ui, clock = Studio(screen), pg.time.Clock()
    alpha = drawing[..., 3] if drawing.shape[2] == 4 else None
    views = ["Tách nền", "Ảnh gốc"] + (["Sau lọc"] if cleaned is not None else [])
    zooms = (0.5, 1.0, 1.14)
    zoom, mode, bg = 2, 0, 0
    tool = "freehand"
    sizes = {"freehand": 6, "color": 18}
    limits = {"freehand": 40, "color": 100}
    erase, held, prev = False, None, None
    history = History(mask)
    sprite = None
    left, top, width, height = bounds or (0, 0, mask.shape[1], mask.shape[0])
    area = np.s_[top : top + height, left : left + width]
    has_alpha = alpha is not None and np.any(alpha[area] < 255)
    note_until = pg.time.get_ticks() + 4500
    hints = [
        ("Chuột trái", "Dùng công cụ đã chọn"),
        ("Chuột phải", "Xóa nhanh một vùng"),
        ("Lăn chuột", "Đổi cỡ cọ hoặc độ lệch màu"),
        ("C", "Đổi giữa cọ và chọn theo màu"),
        ("T / N", "Tách chủ thể hoặc lấy lại nét gốc"),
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
        by_color = tool == "color"
        if rect.collidepoint(ui.pointer) and mode == 0:
            cursor(ui, 4 if by_color else max(2, round(sizes[tool] * scale)))
        hint = (
            "Bấm vào vùng cùng màu. Dùng Tab để tìm phần bị mất."
            if by_color
            else "Tab để đối chiếu với ảnh gốc."
        )
        if mask_note and pg.time.get_ticks() < note_until:
            hint = mask_note
        ui.status(hint, "400 × 500 px", "keys")
        box(s, (31, 108, 145, 42), BG, 6, LINE)
        ui.button("zoomout", (32, 109, 39, 40), symbol="minus")
        label(s, f"{scale:.0%}", 104, 129, 15, INK, 750, "center")
        ui.button("zoomin", (136, 109, 39, 40), symbol="plus")
        ui.button(
            "subject", (31, 166, 145, 42), "Tách chủ thể", "photo", "outline", size=14
        )
        ui.button(
            "lines",
            (31, 216, 145, 42),
            "Alpha gốc" if has_alpha else "Tách nét vẽ",
            "restart",
            "outline",
            size=14,
        )
        ui.sidebar("Tách nền", "Tô phần cần giữ, xóa phần thừa.")
        ui.options(list(range(len(views))), views, 224, mode)
        ui.options(["freehand", "color"], ["Cọ vẽ", "Theo màu"], 282, tool)
        ui.button("pen", (892, 341, 127, 46), "Tô thêm", "pen", "outline", not erase)
        ui.button("erase", (1029, 341, 127, 46), "Xóa bớt", "erase", "outline", erase)
        if by_color:
            brush_controls(ui, 420, sizes[tool], limits[tool], "Độ lệch màu", "")
        else:
            brush_controls(ui, 420, sizes[tool], limits[tool])
        label(s, "Nền xem trước", 892, 495, 16, INK, 750)
        ui.options(
            ["grid", "dark", "white"],
            ["Ô lưới", "Tối", "Sáng"],
            515,
            ("grid", "dark", "white")[bg],
            37,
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
            elif action in ("subject", "lines") or key in (pg.K_t, pg.K_n):
                held, prev = None, None
                mask_note = ""
                if action == "subject" or key == pg.K_t:
                    try:
                        result = subject_mask(drawing[area])
                    except SubjectError as exc:
                        ui.notify(str(exc))
                        continue
                else:
                    source = drawing if cleaned is None else cleaned
                    result = character_mask(source[area])
                if not np.array_equal(mask[area], result):
                    history.mark()
                    mask[area] = result
                    ui.notify("Đã tách lại. Nhấn Z để hoàn tác.")
                else:
                    ui.notify("Mặt nạ đang dùng đã trùng với kết quả này.")
                mode, sprite = 0, None
            elif action in sizes or key == pg.K_c:
                tool = action or ("color" if tool == "freehand" else "freehand")
                held, prev = None, None
            elif action in ("pen", "erase"):
                erase, held = action == "erase", None
            elif isinstance(action, int) or key == pg.K_TAB:
                mode = (mode + 1) % len(views) if key == pg.K_TAB else action
                sprite, held = None, None
            elif action in ("grid", "dark", "white"):
                bg = ("grid", "dark", "white").index(action)
                sprite = None
            elif key in (
                pg.K_MINUS,
                pg.K_KP_MINUS,
                pg.K_EQUALS,
                pg.K_PLUS,
                pg.K_KP_PLUS,
            ) or action in (
                "zoomin",
                "zoomout",
            ):
                delta = (
                    -1
                    if key in (pg.K_MINUS, pg.K_KP_MINUS) or action == "zoomout"
                    else 1
                )
                zoom = min(len(zooms) - 1, max(0, zoom + delta))
                held = None
                # Các sự kiện trong cùng lượt đã dùng ngay phép đổi mới.
                scale = zooms[zoom]
                rect.size = tuple(round(v * scale) for v in drawing.shape[1::-1])
                rect.center = STAGE.center
                editor = MaskEditor(mask, scale, rect.x, rect.y, bounds, alpha)
            elif e.type == pg.MOUSEWHEEL:
                sizes[tool] = max(1, min(limits[tool], sizes[tool] + e.y))
            elif e.type == pg.MOUSEBUTTONDOWN:
                if action == "brush":
                    held, sizes[tool] = "size", brush_size(pos, limits[tool])
                elif e.button in (1, 3) and rect.collidepoint(pos):
                    if tool == "color":
                        add = e.button == 1 and not erase
                        source = cleaned if cleaned is not None else drawing
                        region = editor.color_region(source, *pos, sizes[tool], add)
                        if region is not None:
                            history.mark()
                            mask[region] = 255 if add else 0
                            mode, held, sprite = 0, None, None
                        else:
                            ui.notify(
                                "Chọn vùng bị mất để tô, hoặc vùng còn thừa để xóa."
                            )
                        continue
                    history.mark()
                    mode, sprite = 0, None
                    held, prev = ("erase" if e.button == 3 or erase else "paint"), None
                    if editor.paint(*pos, radius=sizes[tool], add=held == "paint"):
                        prev = pos
            elif e.type == pg.MOUSEMOTION and held:
                if not (e.buttons[0] or e.buttons[2]):
                    held, prev = None, None
                elif held == "size":
                    sizes[tool] = brush_size(pos, limits[tool])
                else:
                    painted = editor.paint(
                        *pos, radius=sizes[tool], add=held == "paint", previous=prev
                    )
                    prev, sprite = pos if painted else None, None
            elif e.type in (pg.MOUSEBUTTONUP, pg.WINDOWFOCUSLOST):
                held, prev = None, None
        clock.tick(45)
