"""Chọn nguồn ảnh và vẽ nhân vật trên giấy trắng."""

import cv2
import numpy as np
import pygame as pg

from src.character.image_io import load_image
from src.character.mochi import mochi
from src.character.preparation import WORK_SIZE
from src.character.project import Project
from src.character.storage import EXTENSION, load_character
from src.editor.canvas import DrawingCanvas
from src.editor.controls import (
    BACK,
    ENTER,
    History,
    brush_controls,
    brush_size,
    cursor,
    history_buttons,
    sheet,
)
from src.ui.display import bgr_to_surface
from src.ui.file_dialog import select_path as _select_path
from src.ui.studio import (
    ACCENT,
    INK,
    LIGHT,
    MUTED,
    STAGE,
    WHITE,
    Studio,
    box,
    disk,
    icon,
    image,
    keycap,
    label,
    rule,
)

PAPER = pg.Rect((0, 0), WORK_SIZE)
PAPER.center = STAGE.center
COLORS = (
    "#212522",
    "#D94328",
    "#F18D28",
    "#F6C84B",
    "#74AA5B",
    "#188B81",
    "#1769A0",
    "#5BA7D8",
    "#EB89A0",
    "#945234",
    "#F6BF91",
    "#989D90",
)

OPEN_HINTS = [
    ("O", "Mở ảnh hoặc hình vẽ trên máy"),
    ("L", "Mở nhân vật đã lưu"),
    ("P", "Mở ảnh giấy và lọc bóng"),
    ("Kéo thả", "Thả tệp ảnh vào cửa sổ"),
    ("Esc", "Thoát SketchMotion"),
]


def _open(ui, event, saved=False):
    try:
        path = event.file if event.type == pg.DROPFILE else (_select_path(True) if saved else _select_path())
        if path:
            if saved or str(path).lower().endswith(EXTENSION):
                return load_character(path)
            drawing = load_image(path)
            if drawing.shape[2] == 4 and not drawing[..., 3].any():
                raise ValueError
            return drawing
    except ImportError:
        ui.notify("Thiếu Tk. Hãy kéo ảnh vào cửa sổ.")
    except (ValueError, OSError, cv2.error):
        ui.notify("Không đọc được tệp. Hãy chọn lại ảnh hoặc nhân vật.")
    return None


def welcome(ui):
    ui.start(None)
    s = ui.surface
    x, width = 84, 391
    label(s, "Tạo nhân vật", x - 2, 172, 48, INK, 950)
    s.blit(image("underline.png", (223, 16)), (x + 98, 205))
    icon(s, "drop", x + 12, 252, MUTED, 21)
    label(s, "Thả ảnh PNG, JPG, WebP vào cửa sổ.", x + 33, 252, 15, MUTED)
    choices = [
        ("open", "folder", "Mở ảnh hoặc hình vẽ", "O"),
        ("draw", "pen", "Vẽ trực tiếp", "Enter"),
        ("photo", "camera", "Mở ảnh chụp bản vẽ", "P"),
    ]
    for idx, (action, symbol, title, shortcut) in enumerate(choices):
        r = pg.Rect(x, 289 + idx * 78, width, 65)
        hot = ui.zone(action, r)
        if idx == 0:
            box(s, r, "#B63618" if hot else ACCENT, 7)
        elif hot:
            box(s, r, LIGHT, 6)
        if idx:
            rule(s, r.bottom + 6, x, x + width)
        fg = WHITE if not idx else INK
        icon(s, symbol, x + 32, r.centery, fg, 24)
        label(s, title, x + 61, r.centery, 19, fg, 750)
        keycap(s, shortcut, r.right - (40 if shortcut == "Enter" else 32), r.centery, not idx)
    ui.button("load_saved", (84, 537, 275, 45), "Mở nhân vật đã lưu  (L)", "folder", "outline", size=15)
    frame = pg.Rect(578, 65, 534, 471)
    r = pg.Rect(719, 535, 252, 48)
    art_hover = ui.zone("cover", frame.inflate(-68, -60))
    hot = ui.zone("sample", r) or art_hover
    s.blit(image("cover.png", frame.size), frame.move(0, -3 if hot else 0))
    if hot:
        box(s, r, LIGHT, 6)
    icon(s, "play", r.x + 23, r.centery, ACCENT, 21)
    label(s, "Dùng mẫu Mochi", r.x + 46, r.centery, 17, INK, 750)
    keycap(s, "M", r.right - 27, r.centery)
    rule(s, 639, 84, 1116)
    label(s, "Ảnh phù hợp", 84, 682, 17, INK, 750)
    label(s, "Một người, thấy trọn bàn tay và bàn chân. Để tay cách thân và hai chân cách nhau.", 255, 682, 16, MUTED)
    ui.finish(OPEN_HINTS + [("Enter", "Bắt đầu vẽ"), ("M", "Dùng mẫu Mochi")])


def draw_canvas(ui, canvas, color, size, erase):
    ui.start(0, True)
    s = ui.surface
    sheet(s, PAPER)
    s.blit(bgr_to_surface(canvas.img), PAPER)
    ui.status("Chuột phải để tẩy nhanh, lăn chuột để đổi cỡ cọ.", "400 × 500 px")
    if PAPER.collidepoint(ui.pointer):
        cursor(ui, max(2, size // 2))
    ui.sidebar("Vẽ nhân vật", "Vẽ cả người, hai tay dang rộng.")
    ui.button("pen", (892, 243, 127, 48), "Bút vẽ", "pen", "outline", not erase)
    ui.button("erase", (1029, 243, 127, 48), "Tẩy", "erase", "outline", erase)
    brush_controls(ui, 330, size, 36)
    label(s, "Màu vẽ", 892, 403, 16, INK, 750)
    for i, fill in enumerate(COLORS):
        x, y = 909 + (i % 6) * 46, 442 + (i // 6) * 45
        hot = ui.zone(f"color{i}", (x - 19, y - 19, 38, 38))
        if i == color and not erase or hot:
            disk(s, x, y, 20, fill)
            disk(s, x, y, 18, WHITE)
        disk(s, x, y, 15, fill)
        if i == color and not erase:
            icon(s, "check", x, y, WHITE, 16)
    history_buttons(ui, 526)
    ui.button("clear", (892, 579, 264, 37), "Xóa bản vẽ", "trash", size=15)
    ui.next("Tách nền")
    ui.finish(
        [
            ("Chuột trái", "Vẽ một nét"),
            ("Chuột phải", "Tẩy nhanh"),
            ("Lăn chuột", "Thay đổi cỡ cọ"),
            ("Z / Y", "Hoàn tác hoặc làm lại"),
            ("C", "Xóa bản vẽ"),
            BACK,
            ("Enter", "Xác nhận bản vẽ"),
        ]
    )


def choose_character(screen, photo=False, start=True, previous=None):
    """Vẽ, thả tệp hoặc chọn ảnh. Hủy hộp thoại vẫn giữ nguyên bản vẽ."""
    ui = Studio(screen)
    canvas = DrawingCanvas(*WORK_SIZE)
    if previous is not None:
        canvas.img[:] = previous
    history = History(canvas.img)
    clock = pg.time.Clock()
    color, size, erase, tool, last = 0, 6, False, None, None
    while True:
        if start:
            welcome(ui)
        else:
            draw_canvas(ui, canvas, color, size, erase)
        for e, pos, action, key in ui.events():
            saved = start and (key == pg.K_l or action == "load_saved")
            if saved or e.type == pg.DROPFILE or key in (pg.K_o, pg.K_p) or action in ("open", "photo"):
                tool = None
                selected = _open(ui, e, True) if saved else _open(ui, e)
                if isinstance(selected, Project):
                    return selected, False, "saved"
                if selected is not None:
                    return selected, photo or key == pg.K_p or action == "photo", "file"
            elif start:
                if action in ("sample", "cover") or key == pg.K_m:
                    return mochi(), False, "sample"
                if action == "draw" or key in ENTER:
                    start = False
            elif action in ("back", "home") or key == pg.K_BACKSPACE:
                start, tool = True, None
            elif key in ENTER or action == "next":
                if np.any(canvas.img < 255):
                    return canvas.img.copy(), photo, "draw"
                ui.notify("Hãy vẽ một nhân vật trước khi tiếp tục.")
            elif history.handle(action, key):
                tool = None
            elif action == "clear" or key == pg.K_c:
                history.mark()
                canvas.clear()
                tool = None
            elif action in ("pen", "erase"):
                erase = action == "erase"
            elif action and action.startswith("color"):
                color, erase = int(action[5:]), False
            elif e.type == pg.MOUSEWHEEL:
                size = max(1, min(36, size + e.y))
            elif e.type == pg.MOUSEBUTTONDOWN:
                if action == "brush":
                    tool, size = "size", brush_size(pos, 36)
                elif e.button in (1, 3) and PAPER.collidepoint(pos):
                    history.mark()
                    tool = WHITE if erase or e.button == 3 else COLORS[color]
                    last = (pos[0] - PAPER.x, pos[1] - PAPER.y)
                    canvas.stroke(last, last, size, pg.Color(tool)[:3][::-1])
            elif e.type == pg.MOUSEMOTION and tool:
                if not (e.buttons[0] or e.buttons[2]):
                    tool, last = None, None
                elif tool == "size":
                    size = brush_size(pos, 36)
                elif PAPER.collidepoint(pos):
                    p = (pos[0] - PAPER.x, pos[1] - PAPER.y)
                    canvas.stroke(last or p, p, size, pg.Color(tool)[:3][::-1])
                    last = p
                else:
                    last = None
            elif e.type in (pg.MOUSEBUTTONUP, pg.WINDOWFOCUSLOST):
                tool, last = None, None
        clock.tick(45)
